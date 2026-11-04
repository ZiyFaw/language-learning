from datetime import datetime, timedelta, timezone
from itertools import combinations
from packages.contracts import Preferences, Skill, SKILLS
from packages.learning import (
    Candidate,
    DiagnosticObservation,
    ExposureObservation,
    LearningState,
    UnfinishedWork,
    build_plan,
    context_coverage,
    coverage_by_band,
    diagnostic_summary,
    entry_mastered,
    new_cycle,
    sense_coverage,
    should_remind,
)

NOW = datetime(2026, 11, 4, 12, tzinfo=timezone.utc)


def candidate(id="s", rank=1, **kwargs):
    values = dict(
        lexeme_id="l" + id,
        sense_id=id,
        frequency_rank=rank,
        frequency_dataset="demo",
        frequency_version="1",
        approved_counts={s: 5 for s in SKILLS},
    )
    values.update(kwargs)
    return Candidate(**values)


def state(skill=Skill.listening, id="s", **kwargs):
    values = dict(
        learner_id="learner", sense_id=id, skill=skill, status="learning", next_due=NOW - timedelta(days=20)
    )
    values.update(kwargs)
    return LearningState(**values)


def test_all_selections_and_disabled_content_does_not_block():
    for n in range(5):
        for scope in combinations(SKILLS, n):
            prefs = Preferences(enabled_modules=list(scope))
            c = candidate(approved_counts={s: 5 for s in scope})
            plan = build_plan(prefs, NOW, [], [c])
            assert plan.enabled_modules == scope
            if not scope:
                assert plan.state == "paused" and not plan.work and plan.free_conversation_available
            else:
                assert plan.work[0].required_modules == scope
                assert plan.allocated_seconds <= plan.budget_seconds


def test_disable_reenable_preserves_history_due_and_fits_budget():
    states = [state(s, id=f"s{i}") for i, s in enumerate(SKILLS)]
    before = [s.model_dump_json() for s in states]
    only_reading = Preferences(enabled_modules=[Skill.reading], daily_minutes=3)
    plan = build_plan(only_reading, NOW, states, [candidate(f"s{i}") for i in range(4)])
    assert plan.due_seconds == 180 and plan.review_focused
    assert all(w.required_modules == (Skill.reading,) for w in plan.work)
    all_enabled = build_plan(Preferences(daily_minutes=3), NOW + timedelta(days=30), states, [candidate()])
    assert all_enabled.allocated_seconds == 180 and len(all_enabled.work) == 1
    assert [s.model_dump_json() for s in states] == before


def test_mismatched_cycle_explicit_resume_and_empty_pause():
    cycle = new_cycle("c", "s", Preferences())
    prefs = Preferences(enabled_modules=[Skill.reading], daily_minutes=5)
    plan = build_plan(prefs, NOW, [], [candidate()], [UnfinishedWork(cycle=cycle, remaining_seconds=900)])
    assert plan.mismatched_cycle_ids == ("c",) and not plan.work
    agreed = build_plan(
        prefs,
        NOW,
        [],
        [],
        [UnfinishedWork(cycle=cycle, remaining_seconds=900, explicitly_continue_original=True)],
    )
    assert agreed.work[0].required_modules == tuple(SKILLS) and agreed.allocated_seconds == 300
    empty = build_plan(
        Preferences(enabled_modules=[]), NOW, [], [], [UnfinishedWork(cycle=cycle, remaining_seconds=900)]
    )
    assert not empty.work


def test_frequency_eligibility_manual_queue_and_split_sitting():
    candidates = [
        candidate("rare", 5000, learner_requested=True),
        candidate("common", 1),
        candidate("blocked", 2, approved_counts={}),
        candidate("next", 3),
    ]
    plan = build_plan(Preferences(daily_minutes=5), NOW, [], candidates)
    assert plan.work[0].sense_id == "common"
    assert plan.work[0].estimated_seconds == 300 < plan.work[0].total_remaining_seconds
    only_requested = build_plan(
        Preferences(),
        NOW,
        [],
        [candidate("rare", 5000, learner_requested=True)],
        introduced_count=4,
        collected_introduced_count=0,
    )
    assert only_requested.work[0].sense_id == "rare"
    coverage = coverage_by_band({"lrare"}, {"lrare": 5000, "lcommon": 1}, (3000, 5000))
    assert coverage["3000"]["known"] == 0 and coverage["5000"]["known"] == 1


def test_selected_and_all_four_mastery_common_senses():
    states = [state(Skill.reading, status="mastered", next_due=None, mastered_at=NOW)]
    coverage = sense_coverage("s", states, [Skill.reading])
    assert coverage.selected_mastered and not coverage.all_four_mastered
    assert not sense_coverage("s", states, []).selected_mastered
    assert not entry_mastered(["s"], states)
    assert entry_mastered(["s"], states, enabled_modules=[Skill.reading])
    assert not entry_mastered(["s", "s2"], states, enabled_modules=[Skill.reading])
    plan = build_plan(Preferences(enabled_modules=[Skill.reading]), NOW, states, [candidate()])
    assert not plan.work
    reenabled = build_plan(Preferences(), NOW, states, [candidate()])
    assert reenabled.work


def test_exposure_served_consumed_assessed_distinct():
    served = ExposureObservation(
        id="served", learner_id="l", sense_id="s", family_id="f", kind="served", occurred_at=NOW
    )
    consumed = served.model_copy(update={"id": "exposed", "kind": "exposed"})
    first = context_coverage("s", [served])
    assert first.served_count == 1 and first.exposed_count == first.assessed_count == 0
    exposed = context_coverage("s", [served, consumed, consumed])
    assert exposed.exposed_count == 1 and exposed.assessed_count == 0


def test_diagnostic_only_estimates_enabled_objectives():
    observations = [DiagnosticObservation(sense_id="s", skill=s, correct=True) for s in SKILLS]
    summary = diagnostic_summary(observations, [Skill.reading])
    assert summary.estimated_known_objectives == ("s:reading",) and not summary.mastery_awarded
    assert not diagnostic_summary(observations, []).estimated_known_objectives
    assert not diagnostic_summary(observations, list(SKILLS), start_from_zero=True).estimated_known_objectives


def test_reminders_respect_acknowledged_preferences_disabled_skills_and_local_quiet_hours():
    prefs = Preferences(
        enabled_modules=[Skill.reading], revision=1, reminders=True, timezone="America/New_York"
    )
    reviews = [state(Skill.reading)]
    assert not should_remind(prefs, NOW, reviews, acknowledged_revision=0)
    assert not should_remind(prefs, NOW, reviews, acknowledged_revision=1)  # 07:00 local quiet hours
    assert should_remind(prefs, NOW + timedelta(hours=2), reviews, acknowledged_revision=1)
    assert not should_remind(
        prefs, NOW + timedelta(hours=2), [state(Skill.speaking)], acknowledged_revision=1
    )
    empty = prefs.model_copy(update={"enabled_modules": []})
    assert not should_remind(empty, NOW + timedelta(hours=2), reviews, acknowledged_revision=1)


def test_mixed_frequency_versions_fail_closed():
    import pytest
    from packages.learning import DomainError

    with pytest.raises(DomainError):
        build_plan(Preferences(), NOW, [], [candidate(), candidate("other", frequency_version="2")])


def test_withdrawn_review_inventory_is_deferred_without_history_changes():
    due = state()
    before = due.model_dump_json()
    plan = build_plan(Preferences(), NOW, [due], [candidate(approved_counts={})])
    assert not plan.work and "No approved review content" in plan.deferred["s:listening"]
    assert due.model_dump_json() == before


def test_due_inventory_matches_receptive_episode_requirements():
    for count in range(5):
        plan = build_plan(
            Preferences(enabled_modules=[Skill.reading]),
            NOW,
            [state(Skill.reading)],
            [candidate(approved_counts={Skill.reading: count})],
        )
        assert not plan.work
    plan = build_plan(
        Preferences(enabled_modules=[Skill.reading]),
        NOW,
        [state(Skill.reading)],
        [candidate(approved_counts={Skill.reading: 5})],
    )
    assert [work.kind for work in plan.work] == ["review"]


def test_assessed_imperfect_objective_is_not_reintroduced_as_new():
    prefs = Preferences(enabled_modules=[Skill.reading], daily_minutes=60)
    due = state(Skill.reading)
    plan = build_plan(prefs, NOW, [due], [candidate()])
    assert [work.kind for work in plan.work] == ["review"]
    future = due.model_copy(update={"next_due": NOW + timedelta(days=3)})
    assert not build_plan(prefs, NOW, [future], [candidate()]).work
    # A genuinely unassessed re-enabled skill can create a new selected scope.
    prefs = Preferences(enabled_modules=[Skill.reading, Skill.speaking], daily_minutes=60)
    plan = build_plan(prefs, NOW, [future], [candidate()])
    assert [work.kind for work in plan.work] == ["new"]
    assert future.review_count == due.review_count and future.next_due == NOW + timedelta(days=3)


def test_intervention_reduces_same_sense_work_and_marks_action():
    history = [
        state(Skill.reading, intervention_recommended=True, consecutive_lapses=3),
        state(Skill.writing),
    ]
    plan = build_plan(
        Preferences(enabled_modules=[Skill.reading, Skill.writing], daily_minutes=60),
        NOW,
        history,
        [candidate()],
    )
    assert len(plan.work) == 1 and plan.work[0].intervention
    assert "easier context" in plan.work[0].reason
    assert "Spread repeated work" in plan.deferred["s:writing"]


def test_frequency_goal_caps_new_work_but_not_due_or_requested_exceptions():
    prefs = Preferences(enabled_modules=[Skill.reading], goal_frequency=3000, daily_minutes=60)
    plan = build_plan(prefs, NOW, [], [candidate("edge", 3000), candidate("outside", 3001)])
    assert [work.sense_id for work in plan.work] == ["edge"]
    assert plan.deferred["outside"] == "Outside your selected frequency target"
    requested = build_plan(
        prefs,
        NOW,
        [],
        [candidate("rare", 5000, learner_requested=True)],
        introduced_count=4,
        collected_introduced_count=0,
    )
    assert requested.work[0].sense_id == "rare"
    due = build_plan(prefs, NOW, [state(Skill.reading, id="rare")], [candidate("rare", 5000)])
    assert due.work[0].kind == "review" and due.work[0].sense_id == "rare"
