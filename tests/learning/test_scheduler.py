from datetime import datetime, timedelta, timezone
import pytest
from hypothesis import given, strategies as st
from packages.contracts import ModuleResult, Score, Skill, Validity
from packages.learning import (
    Classification,
    DomainError,
    DuplicateConflict,
    ReplayRequired,
    ReviewObservation,
    apply_review,
    empty_state,
    replay_review_events,
    retrievability,
    score_writing,
)

NOW = datetime(2026, 11, 4, 12, tzinfo=timezone.utc)


def observation(id="e1", day=0, score=(7, 9), **kw):
    when = NOW + timedelta(days=day)
    result = ModuleResult(
        skill=Skill.reading, score=Score(numerator=score[0], denominator=score[1]), terminal=True
    )
    values = dict(
        id=id,
        episode_id=id,
        learner_id="learner",
        sense_id="sense",
        skill=Skill.reading,
        occurred_at=when,
        received_at=when,
        result=result,
    )
    values.update(kw)
    return ReviewObservation(**values)


def test_pinned_fsrs_is_deterministic_and_serializable():
    events = [observation(), observation("e2", 3), observation("e3", 10, score=(2, 9))]
    state = replay_review_events(events)
    assert state == replay_review_events(list(reversed(events)))
    assert state.scheduler_version == "6.1.1" and state.review_count == 3
    assert state.card["stability"] > 0 and state.card["difficulty"] > 0
    assert state.next_due > events[-1].occurred_at
    assert type(state).model_validate_json(state.model_dump_json()) == state
    assert 0 <= retrievability(state, NOW + timedelta(days=100)) <= 1


@pytest.mark.parametrize(
    "band,days", [(Classification.short, 1), (Classification.medium, 3), (Classification.long, 7)]
)
def test_initial_scoped_band_due(band, days):
    state = replay_review_events([observation(initial_cycle=True, cycle_classification=band)])
    assert state.next_due == NOW + timedelta(days=days)


def test_weak_skill_safeguard_and_usage_zero():
    state = replay_review_events(
        [observation(score=(1, 9), initial_cycle=True, cycle_classification=Classification.long)]
    )
    assert state.next_due <= NOW + timedelta(days=1)
    event = observation(
        skill=Skill.writing,
        result=score_writing(2, 0),
        initial_cycle=True,
        cycle_classification=Classification.long,
    )
    assert replay_review_events([event]).next_due <= NOW + timedelta(days=1)


def test_mastery_delayed_confirmation_and_lapse_preserve_milestones():
    first = observation(score=(9, 9), mastery_qualified=True, context_family_id="family1")
    mastered = replay_review_events([first])
    assert mastered.status == "mastered" and mastered.next_due is None
    assert mastered.delayed_confirmed_at is None
    same_context = observation("e2", 7, score=(9, 9), mastery_qualified=True, context_family_id="family1")
    assert replay_review_events([first, same_context]).delayed_confirmed_at is None
    new_context = observation("e3", 8, score=(9, 9), mastery_qualified=True, context_family_id="family2")
    confirmed = replay_review_events([first, same_context, new_context])
    assert confirmed.delayed_confirmed_at == NOW + timedelta(days=8)
    failed = observation("e4", 10, score=(2, 9))
    relearned = replay_review_events([first, new_context, failed])
    assert relearned.status == "relearning" and relearned.mastered_at == NOW
    assert relearned.mastery_milestones == (NOW,) and relearned.lapse_count == 1


def test_unknown_reopens_without_inventing_review_or_lapse():
    first = observation(score=(9, 9), mastery_qualified=True)
    unknown = observation("unknown", 4, kind="unknown", result=None)
    state = replay_review_events([first, unknown])
    assert state.status == "relearning" and state.next_due == NOW + timedelta(days=4)
    assert state.review_count == 1 and state.lapse_count == 0 and state.mastered_at == NOW


def test_uncertainty_assistance_and_passive_exposure_have_no_rating():
    base = empty_state("learner", "sense", Skill.reading)
    for validity in [Validity.uncertain, Validity.invalid, Validity.assisted]:
        event = observation(
            result=ModuleResult(
                skill=Skill.reading, score=Score(numerator=1, denominator=1), terminal=True, validity=validity
            )
        )
        assert apply_review(base, event) == base
    assert apply_review(base, observation(kind="exposure", result=None)) == base


def test_episode_deduplication_and_id_conflict():
    original = observation()
    duplicate = observation(
        "duplicate", score=(9, 9), episode_id="e1", received_at=NOW + timedelta(seconds=1)
    )
    state = replay_review_events([original, original, duplicate])
    assert state.review_count == 1 and state.last_score == original.result.score.model_dump()
    with pytest.raises(DuplicateConflict):
        replay_review_events([original, original.model_copy(update={"result": duplicate.result})])


def test_correction_replays_once_and_preserves_assessment_time():
    original = observation(score=(1, 9))
    correction = observation(
        "correction",
        episode_id=original.episode_id,
        score=(9, 9),
        mastery_qualified=True,
        revision=2,
        supersedes_id="e1",
        received_at=NOW + timedelta(days=2),
    )
    state = replay_review_events([original, correction])
    assert state.review_count == 1 and state.lapse_count == 0 and state.status == "mastered"
    assert state.last_assessed_at == NOW and state.applied_event_ids == ("correction",)
    invalid = correction.model_copy(update={"occurred_at": NOW + timedelta(days=1)})
    with pytest.raises(DomainError):
        replay_review_events([original, invalid])
    with pytest.raises(ReplayRequired):
        apply_review(replay_review_events([original]), correction)


def test_late_event_requires_replay_and_is_order_invariant():
    first = observation()
    later = observation("later", 8)
    late = observation("late", 3, received_at=NOW + timedelta(days=10))
    state = replay_review_events([first, later])
    with pytest.raises(ReplayRequired):
        apply_review(state, late)
    assert replay_review_events([first, later, late]) == replay_review_events([late, first, later])


def test_same_day_distinct_episodes_and_nine_answers_one_observation():
    first = observation()
    second = observation("e2", occurred_at=NOW + timedelta(hours=1), received_at=NOW + timedelta(hours=1))
    state = replay_review_events([first, second])
    assert state.review_count == 2
    assert replay_review_events([first] * 9).review_count == 1


def test_invalid_time_policy_and_identity_fail_closed():
    with pytest.raises(ValueError):
        observation(occurred_at=NOW.replace(tzinfo=None))
    with pytest.raises(ValueError):
        observation(occurred_at=NOW + timedelta(minutes=6))
    with pytest.raises(DomainError):
        replay_review_events([observation(policy_version="future")])
    with pytest.raises(DomainError):
        apply_review(empty_state("other", "sense", Skill.reading), observation())


@given(st.permutations([0, 1, 2, 3]))
def test_replay_permutation_property(order):
    events = [observation(f"e{i}", i * 3, score=(i + 1, 9)) for i in range(4)]
    assert replay_review_events([events[i] for i in order]) == replay_review_events(events)


def test_consecutive_again_intervention_reduces_pressure_and_resets():
    failures = [observation(f"failure{i}", i, score=(0, 9)) for i in range(3)]
    state = replay_review_events(failures)
    assert state.consecutive_lapses == 3 and state.intervention_recommended
    assert state.next_due == failures[-1].occurred_at + timedelta(days=1)
    uncertain = observation(
        "uncertain", 4, result=ModuleResult(skill=Skill.reading, validity=Validity.uncertain)
    )
    passive = observation("exposure", 5, kind="exposure", result=None)
    unchanged = replay_review_events(failures + [uncertain, passive])
    assert unchanged == state
    # Disablement/missed time creates no event; a later valid Hard result resets only the streak.
    hard = observation("hard", 30, score=(6, 9))
    recovered = replay_review_events(failures + [hard])
    assert recovered.consecutive_lapses == 0 and not recovered.intervention_recommended
    assert recovered.lapse_count == 3 and recovered.review_count == 4
    assert recovered.next_due == datetime.fromisoformat(recovered.card["due"])


def test_previous_serialized_state_defaults_consecutive_lapses_for_compatibility():
    state = replay_review_events([observation(score=(0, 9))])
    old = state.model_dump(mode="json")
    del old["consecutive_lapses"]
    restored = type(state).model_validate(old)
    assert restored.consecutive_lapses == 0 and restored.lapse_count == 1
    # Full replay recovers the exact streak from retained canonical events.
    assert replay_review_events([observation(score=(0, 9))]).consecutive_lapses == 1
