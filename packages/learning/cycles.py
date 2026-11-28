"""Pure, immutable transitions used inside backend transactions."""

from datetime import datetime
from typing import Literal
import unicodedata
from pydantic import Field
from packages.contracts import Cycle, Lifecycle, ModuleResult, Outcome, Preferences, Skill, Validity
from .policy import DomainError, DomainModel, DuplicateConflict, POLICY, ordered_scope, utc
from .scoring import ComprehensionItem, score_speaking


def new_cycle(id: str, sense_id: str, preferences: Preferences) -> Cycle | None:
    scope = ordered_scope(preferences.enabled_modules)
    if not scope:
        return None
    return Cycle(id=id, sense_id=sense_id, required_modules=scope, preference_revision=preferences.revision)


def resume_cycle(
    cycle: Cycle,
    preferences: Preferences,
    decision: Literal["continue_original", "stop_incomplete"] | None = None,
) -> Cycle:
    if cycle.state in (Lifecycle.completed, Lifecycle.incomplete):
        raise DomainError("terminal cycle cannot be resumed")
    if decision == "stop_incomplete":
        return cycle.model_copy(update={"state": Lifecycle.incomplete, "revision": cycle.revision + 1})
    if (
        ordered_scope(preferences.enabled_modules) != cycle.required_modules
        and decision != "continue_original"
    ):
        raise DomainError("module scope changed; explicit resume decision required")
    return cycle.model_copy(update={"state": Lifecycle.active, "revision": cycle.revision + 1})


def next_module(cycle: Cycle, results: dict[Skill, ModuleResult]) -> Skill | None:
    if cycle.state in (Lifecycle.completed, Lifecycle.incomplete):
        return None
    for skill in cycle.required_modules:
        result = results.get(skill)
        if (
            result is None
            or not result.terminal
            or result.score is None
            or result.validity in (Validity.invalid, Validity.uncertain)
        ):
            return skill
    return None


class ReceptiveAttempt(DomainModel):
    id: str
    slot: int = Field(ge=0, le=2)
    family_id: str
    asset_version: str
    revision: int = 0
    assistance_opened: bool = False
    submitted_answers: tuple[bool | None, ...] | None = None
    submitted_unassisted: bool = False
    target_tested: bool = True
    extra_practice: bool = False
    replacement_required: bool = False

    def as_item(self) -> ComprehensionItem:
        return ComprehensionItem(
            id=self.id,
            slot=self.slot,
            family_id=self.family_id,
            submitted=self.submitted_answers is not None,
            answers=self.submitted_answers or (),
            validity=Validity.unassisted if self.submitted_unassisted else Validity.assisted,
            target_tested=self.target_tested,
            extra_practice=self.extra_practice,
        )


def reveal_assistance(attempt: ReceptiveAttempt, *, confirmed: bool) -> ReceptiveAttempt:
    if not confirmed or attempt.assistance_opened:
        return attempt
    # Once opened this transition cannot be reversed, including no selections.
    # submitted_unassisted snapshots the original evidence and is not rewritten.
    return attempt.model_copy(
        update={"assistance_opened": True, "replacement_required": True, "revision": attempt.revision + 1}
    )


def submit_receptive(attempt: ReceptiveAttempt, answers: tuple[bool | None, ...]) -> ReceptiveAttempt:
    if len(answers) != POLICY.questions_per_item or any(
        a is not None and type(a) is not bool for a in answers
    ):
        raise DomainError("three boolean answer outcomes required")
    if attempt.submitted_answers is not None:
        if attempt.submitted_answers != answers:
            raise DuplicateConflict("first submitted answers are immutable")
        return attempt
    return attempt.model_copy(
        update={
            "submitted_answers": answers,
            "submitted_unassisted": not attempt.assistance_opened,
            "revision": attempt.revision + 1,
        }
    )


def replacement_attempt(
    old: ReceptiveAttempt,
    *,
    id: str,
    family_id: str,
    asset_version: str,
    replacements_used: int,
    seen_families: set[str],
) -> ReceptiveAttempt:
    if not old.replacement_required:
        raise DomainError("replacement requires a confirmed assistance transition")
    if replacements_used >= POLICY.replacement_limit:
        raise DomainError("replacement limit reached; defer or request easier material")
    if family_id == old.family_id or family_id in seen_families:
        raise DomainError("revealed or seen family cannot establish fresh assessment evidence")
    return ReceptiveAttempt(
        id=id,
        slot=old.slot,
        family_id=family_id,
        asset_version=asset_version,
        extra_practice=old.submitted_answers is not None,
    )


class SpeakingTurn(DomainModel):
    id: str
    opportunity_id: str
    outcome: Outcome
    # Store normalized fingerprint externally if raw text retention has expired.
    utterance: str = ""
    supplied_correction: str = ""


class SpeakingSession(DomainModel):
    id: str
    started_at: datetime
    state: Literal["active", "paused", "completed", "incomplete"] = "active"
    turns: tuple[SpeakingTurn, ...] = ()
    received_turns: tuple[SpeakingTurn, ...] = ()
    terminal_reason: str | None = None
    closing_transitions: int = 0
    active_since: datetime | None = None
    active_elapsed_seconds: float = Field(default=0, ge=0)

    @property
    def successes(self) -> int:
        return sum(t.outcome == Outcome.correct for t in self.turns)

    @property
    def assessable_count(self) -> int:
        return sum(t.outcome not in (Outcome.uncertain, Outcome.invalid_prompt) for t in self.turns)

    @property
    def result(self) -> ModuleResult:
        return score_speaking(
            [t.outcome for t in self.turns], terminal=self.state in ("completed", "incomplete")
        )


def normalize_utterance(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def commit_speaking_turn(session: SpeakingSession, turn: SpeakingTurn, now: datetime) -> SpeakingSession:
    now = utc(now)
    start = utc(session.started_at)
    if now < start:
        raise DomainError("turn predates session")
    for previous in session.received_turns:
        if previous.id == turn.id:
            if previous != turn:
                raise DuplicateConflict("turn id reused with different evidence")
            return session
    for previous in session.turns:
        if previous.opportunity_id == turn.opportunity_id:
            # Uncertain recognition can be retried with a fresh recording in same opportunity.
            if previous.outcome not in (Outcome.uncertain, Outcome.invalid_prompt):
                raise DuplicateConflict("opportunity already assessed")
    if session.state != "active":
        raise DomainError("paused or terminal conversation cannot accept a new turn")
    if speaking_elapsed(session, now) >= POLICY.speaking_max_seconds:
        technical_only = session.assessable_count == 0 and (
            any(t.outcome in (Outcome.uncertain, Outcome.invalid_prompt) for t in session.turns)
            or turn.outcome in (Outcome.uncertain, Outcome.invalid_prompt)
        )
        if technical_only:
            return pause_speaking(session, now)
        return end_speaking(session, reason="time_limit")
    effective = turn
    if turn.outcome == Outcome.correct and turn.utterance:
        normalized = normalize_utterance(turn.utterance)
        prior = {normalize_utterance(t.utterance) for t in session.turns if t.utterance}
        corrections = {
            normalize_utterance(t.supplied_correction) for t in session.turns if t.supplied_correction
        }
        if normalized in prior or normalized in corrections:
            effective = turn.model_copy(update={"outcome": Outcome.assisted})
    changed = session.model_copy(
        update={"turns": session.turns + (effective,), "received_turns": session.received_turns + (turn,)}
    )
    if changed.successes >= POLICY.speaking_successes:
        return changed.model_copy(
            update={"state": "completed", "terminal_reason": "goal_achieved", "closing_transitions": 1}
        )
    if changed.assessable_count >= POLICY.speaking_max_opportunities:
        return end_speaking(changed, reason="opportunity_limit")
    return changed


def end_speaking(session: SpeakingSession, *, reason: str = "voluntary") -> SpeakingSession:
    if session.state in ("completed", "incomplete"):
        return session
    if reason not in ("voluntary", "opportunity_limit", "time_limit"):
        raise DomainError("technical interruption must pause, not terminate assessment")
    return session.model_copy(
        update={"state": "incomplete", "terminal_reason": reason, "closing_transitions": 1}
    )


def speaking_elapsed(session: SpeakingSession, now: datetime) -> float:
    now = utc(now)
    if session.state != "active":
        return session.active_elapsed_seconds
    active_since = utc(session.active_since or session.started_at)
    if now < active_since:
        raise DomainError("clock precedes current active interval")
    return session.active_elapsed_seconds + (now - active_since).total_seconds()


def pause_speaking(session: SpeakingSession, now: datetime) -> SpeakingSession:
    if session.state in ("completed", "incomplete", "paused"):
        return session
    elapsed = speaking_elapsed(session, now)
    return session.model_copy(
        update={"state": "paused", "active_elapsed_seconds": elapsed, "active_since": None}
    )


def continue_speaking(session: SpeakingSession, now: datetime) -> SpeakingSession:
    if session.state != "paused":
        raise DomainError("only paused session can continue")
    if utc(now) < utc(session.started_at):
        raise DomainError("clock precedes conversation")
    return session.model_copy(update={"state": "active", "active_since": utc(now)})
