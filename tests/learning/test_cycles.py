from datetime import datetime, timedelta, timezone
import pytest
from packages.contracts import Lifecycle, Outcome, Preferences, Skill
from packages.learning import (
    DomainError,
    DuplicateConflict,
    ReceptiveAttempt,
    SpeakingSession,
    SpeakingTurn,
    commit_speaking_turn,
    continue_speaking,
    end_speaking,
    new_cycle,
    pause_speaking,
    replacement_attempt,
    resume_cycle,
    reveal_assistance,
    submit_receptive,
)

NOW = datetime(2026, 11, 4, 12, tzinfo=timezone.utc)


def test_setting_changes_cannot_rewrite_cycle_even_failure():
    cycle = new_cycle("c", "s", Preferences())
    preferences = Preferences(enabled_modules=[Skill.reading], revision=1)
    with pytest.raises(DomainError):
        resume_cycle(cycle, preferences)
    resumed = resume_cycle(cycle, preferences, "continue_original")
    assert resumed.required_modules == cycle.required_modules and resumed.preference_revision == 0
    stopped = resume_cycle(cycle, preferences, "stop_incomplete")
    assert stopped.required_modules == cycle.required_modules and stopped.state == Lifecycle.incomplete
    with pytest.raises(DomainError):
        resume_cycle(stopped, preferences, "continue_original")


def test_flag_cancel_confirm_and_committed_failure_preserved():
    first = ReceptiveAttempt(id="a", slot=0, family_id="f1", asset_version="a:1")
    assert reveal_assistance(first, confirmed=False) == first
    assisted = reveal_assistance(first, confirmed=True)
    assert assisted.assistance_opened and assisted.replacement_required
    assert reveal_assistance(assisted, confirmed=False).assistance_opened
    submitted = submit_receptive(first, (False, False, None))
    flagged = reveal_assistance(submitted, confirmed=True)
    assert flagged.as_item() == submitted.as_item()
    replacement = replacement_attempt(
        flagged, id="b", family_id="f2", asset_version="b:1", replacements_used=0, seen_families={"f1"}
    )
    assert replacement.extra_practice
    with pytest.raises(DuplicateConflict):
        submit_receptive(flagged, (True, True, True))


def test_assisted_item_replacement_and_limit():
    first = reveal_assistance(
        ReceptiveAttempt(id="a", slot=0, family_id="f1", asset_version="a:1"), confirmed=True
    )
    replacement = replacement_attempt(
        first, id="b", family_id="f2", asset_version="b:1", replacements_used=1, seen_families={"f1"}
    )
    assert not replacement.extra_practice and replacement.slot == first.slot
    for count, family in [(2, "f2"), (0, "f1")]:
        with pytest.raises(DomainError):
            replacement_attempt(
                first,
                id="b",
                family_id=family,
                asset_version="b:1",
                replacements_used=count,
                seen_families={"f1"},
            )


def test_three_independent_successes_closes_once_and_retry():
    session = SpeakingSession(id="c", started_at=NOW)
    for i in range(3):
        turn = SpeakingTurn(
            id=f"t{i}", opportunity_id=f"o{i}", outcome=Outcome.correct, utterance=f"phrase {i}"
        )
        session = commit_speaking_turn(session, turn, NOW + timedelta(seconds=i))
    assert session.state == "completed" and session.closing_transitions == 1
    assert session.result.score.numerator == 3 and session.result.score.denominator == 3
    assert commit_speaking_turn(session, turn, NOW + timedelta(seconds=4)) == session
    assert end_speaking(session) == session


def test_correction_copy_keeps_failure_and_retry_is_idempotent():
    session = SpeakingSession(id="c", started_at=NOW)
    failed = SpeakingTurn(
        id="1",
        opportunity_id="1",
        outcome=Outcome.incorrect,
        utterance="bad",
        supplied_correction="Correct answer",
    )
    session = commit_speaking_turn(session, failed, NOW)
    copy = SpeakingTurn(id="2", opportunity_id="2", outcome=Outcome.correct, utterance="Correct answer")
    session = commit_speaking_turn(session, copy, NOW)
    assert session.successes == 0 and session.turns[-1].outcome == Outcome.assisted
    assert commit_speaking_turn(session, copy, NOW) == session
    with pytest.raises(DuplicateConflict):
        commit_speaking_turn(session, copy.model_copy(update={"utterance": "changed"}), NOW)
    assert end_speaking(session).result.score.numerator == 0


def test_duplicate_utterance_is_not_second_success():
    session = SpeakingSession(id="c", started_at=NOW)
    for i in range(2):
        turn = SpeakingTurn(id=str(i), opportunity_id=str(i), outcome=Outcome.correct, utterance="same")
        session = commit_speaking_turn(session, turn, NOW)
    assert session.successes == 1 and session.assessable_count == 2
    assert commit_speaking_turn(session, turn, NOW) == session


def test_technical_pause_never_scores_zero_voluntary_exit_does():
    session = SpeakingSession(id="c", started_at=NOW)
    uncertain = SpeakingTurn(id="1", opportunity_id="1", outcome=Outcome.uncertain)
    session = commit_speaking_turn(session, uncertain, NOW)
    assert pause_speaking(session, NOW).result.score is None
    assert end_speaking(session).result.score.numerator == 0
    with pytest.raises(DomainError):
        end_speaking(session, reason="network_failure")
    retried = commit_speaking_turn(
        session, SpeakingTurn(id="2", opportunity_id="1", outcome=Outcome.correct), NOW
    )
    assert retried.successes == 1 and retried.assessable_count == 1


def test_opportunity_limit_and_elapsed_limit():
    session = SpeakingSession(id="c", started_at=NOW)
    for i in range(8):
        session = commit_speaking_turn(
            session, SpeakingTurn(id=str(i), opportunity_id=str(i), outcome=Outcome.absent), NOW
        )
    assert session.state == "incomplete" and session.terminal_reason == "opportunity_limit"
    assert session.result.score.denominator == 8
    session = SpeakingSession(id="c", started_at=NOW)
    expired = commit_speaking_turn(
        session,
        SpeakingTurn(id="x", opportunity_id="x", outcome=Outcome.correct),
        NOW + timedelta(seconds=480),
    )
    assert expired.terminal_reason == "time_limit" and expired.successes == 0


def test_paused_time_does_not_expire_guided_practice():
    session = SpeakingSession(id="c", started_at=NOW)
    session = pause_speaking(session, NOW + timedelta(seconds=60))
    session = continue_speaking(session, NOW + timedelta(days=1))
    session = commit_speaking_turn(
        session,
        SpeakingTurn(id="t", opportunity_id="o", outcome=Outcome.correct),
        NOW + timedelta(days=1, seconds=30),
    )
    assert session.state == "active" and session.successes == 1
    session = pause_speaking(session, NOW + timedelta(days=1, seconds=60))
    assert session.active_elapsed_seconds == 120


def test_automatic_limit_after_only_uncertain_evidence_stays_pending():
    session = SpeakingSession(id="uncertain", started_at=NOW)
    session = commit_speaking_turn(
        session, SpeakingTurn(id="first", opportunity_id="o1", outcome=Outcome.uncertain), NOW
    )
    limited = commit_speaking_turn(
        session,
        SpeakingTurn(id="second", opportunity_id="o2", outcome=Outcome.uncertain),
        NOW + timedelta(seconds=480),
    )
    assert limited.state == "paused" and limited.result.score is None
    voluntary = end_speaking(limited, reason="voluntary")
    assert voluntary.state == "incomplete" and voluntary.result.score.numerator == 0
