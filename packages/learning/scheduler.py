"""Deterministic FSRS 6.1.1 adapter and auditable episode replay.

Events contain outcomes and policy references, never learner submissions. Store the
full event stream in PostgreSQL; projections may be rebuilt after late/corrected evidence.
"""

from datetime import datetime, timedelta
from fractions import Fraction
from hashlib import sha256
from typing import Literal
from fsrs import Card, Rating, Scheduler  # type: ignore[import-untyped]
from pydantic import Field, model_validator
from packages.contracts import ModuleResult, Skill, Validity
from .policy import (
    Classification,
    DomainError,
    DomainModel,
    DuplicateConflict,
    POLICY,
    ReplayRequired,
    initial_interval,
    utc,
)
from .scoring import as_fraction, rating_name

FSRS_VERSION = "6.1.1"
# Pin parameters independently from package defaults; upgrades require a policy version.
FSRS_PARAMETERS = (
    0.2172,
    1.1771,
    3.2602,
    16.1507,
    7.0114,
    0.57,
    2.0966,
    0.0069,
    1.5261,
    0.112,
    1.0178,
    1.849,
    0.1133,
    0.3127,
    2.2934,
    0.2191,
    3.0004,
    0.7536,
    0.3332,
    0.1437,
    0.2,
)


def scheduler() -> Scheduler:
    return Scheduler(
        parameters=FSRS_PARAMETERS, desired_retention=POLICY.desired_retention, enable_fuzzing=False
    )


class ReviewObservation(DomainModel):
    id: str
    episode_id: str
    learner_id: str
    sense_id: str
    skill: Skill
    occurred_at: datetime
    received_at: datetime
    kind: Literal["assessment", "unknown", "exposure"] = "assessment"
    result: ModuleResult | None = None
    cycle_classification: Classification | None = None
    initial_cycle: bool = False
    mastery_qualified: bool = False
    context_family_id: str | None = None
    policy_version: str = POLICY.version
    revision: int = Field(default=1, ge=1)
    supersedes_id: str | None = None

    @model_validator(mode="after")
    def valid_event(self):
        occurred = utc(self.occurred_at)
        received = utc(self.received_at)
        if occurred > received + timedelta(minutes=5):
            raise ValueError("client event exceeds server clock tolerance")
        if self.kind == "assessment":
            if self.result is None or self.result.skill != self.skill:
                raise ValueError("assessment requires matching module result")
        elif self.result is not None:
            raise ValueError("exposure/unknown events cannot include a fabricated assessment")
        if self.revision > 1 and self.supersedes_id is None:
            raise ValueError("corrected assessment requires superseded event id")
        return self


class LearningState(DomainModel):
    learner_id: str
    sense_id: str
    skill: Skill
    status: Literal["unassessed", "learning", "mastered", "relearning"] = "unassessed"
    card: dict = Field(default_factory=dict)
    next_due: datetime | None = None
    last_assessed_at: datetime | None = None
    last_score: dict | None = None
    review_count: int = 0
    lapse_count: int = 0
    consecutive_lapses: int = 0
    mastered_at: datetime | None = None
    mastery_milestones: tuple[datetime, ...] = ()
    mastery_family_ids: tuple[str, ...] = ()
    delayed_confirmed_at: datetime | None = None
    applied_episode_ids: tuple[str, ...] = ()
    applied_event_ids: tuple[str, ...] = ()
    intervention_recommended: bool = False
    policy_version: str = POLICY.version
    scheduler_version: str = FSRS_VERSION


def empty_state(learner_id: str, sense_id: str, skill: Skill) -> LearningState:
    return LearningState(learner_id=learner_id, sense_id=sense_id, skill=skill)


def _identity(state: LearningState, event: ReviewObservation) -> None:
    if (state.learner_id, state.sense_id, state.skill) != (event.learner_id, event.sense_id, event.skill):
        raise DomainError("event belongs to a different learner/sense/skill")
    if event.policy_version != POLICY.version or state.policy_version != POLICY.version:
        raise DomainError("unsupported learning policy; replay with the versioned policy implementation")
    if state.scheduler_version != FSRS_VERSION:
        raise DomainError("scheduler version migration requires explicit replay")


def apply_review(state: LearningState, event: ReviewObservation) -> LearningState:
    """Apply one canonical event. Full replay is mandatory for late events/corrections.

    Activation is deliberately absent: an explicitly resumed old cycle may finish
    its original scope while disabled skills still retain the committed evidence.
    Current preferences only filter allocation/reminders, never history.
    """
    _identity(state, event)
    if event.id in state.applied_event_ids:
        return state
    if event.revision > 1:
        raise ReplayRequired("assessment correction requires deterministic full replay")
    if event.episode_id in state.applied_episode_ids:
        return state  # A second device is extra practice, not a second memory event.
    when = utc(event.occurred_at)
    if state.last_assessed_at and when < utc(state.last_assessed_at):
        raise ReplayRequired("late event requires chronological full replay")
    if event.kind == "exposure":
        return state
    if event.kind == "unknown":
        return state.model_copy(
            update={
                "status": "relearning",
                "next_due": when,
                "applied_episode_ids": state.applied_episode_ids + (event.episode_id,),
                "applied_event_ids": state.applied_event_ids + (event.id,),
            }
        )
    result = event.result
    if result is None:
        raise DomainError("assessment has no result")
    rating = rating_name(result)
    if rating is None:
        return state
    assert result.score is not None
    if event.initial_cycle and event.cycle_classification is None:
        raise DomainError("initial cycle requires finalized scoped classification")
    digest = sha256(f"{state.learner_id}\0{state.sense_id}\0{state.skill}".encode()).digest()
    card = (
        Card.from_dict(state.card)
        if state.card
        else Card(card_id=int.from_bytes(digest[:7], "big"), due=when)
    )
    reviewed_card, _ = scheduler().review_card(card, Rating[rating], review_datetime=when)
    due = reviewed_card.due
    score = as_fraction(result.score)
    weak = score < Fraction(1, 2) or (event.skill == Skill.writing and result.writing_usage == 0)
    qualifies = (
        event.mastery_qualified
        and score == 1
        and result.validity == Validity.unassisted
        and result.target_tested
    )
    if event.mastery_qualified and not qualifies:
        raise DomainError("mastery qualification conflicts with evidence")
    status = "learning"
    milestones = state.mastery_milestones
    families = state.mastery_family_ids
    mastered_at = state.mastered_at
    confirmed = state.delayed_confirmed_at
    lapse_count = state.lapse_count
    consecutive_lapses = state.consecutive_lapses + 1 if rating == "Again" else 0
    intervention = consecutive_lapses >= POLICY.repeated_lapse_threshold
    if event.initial_cycle:
        assert event.cycle_classification is not None
        interval = initial_interval(event.cycle_classification)
        # A perfect aggregate without per-skill qualification cannot remove due work.
        due = when + (interval if interval is not None else timedelta(days=7))
    if weak:
        due = min(due, when + timedelta(days=1))
        lapse_count += 1
        status = "relearning" if state.mastered_at is not None else "learning"
    elif state.status == "mastered" and score < 1:
        # An attributable unsuccessful retrieval reopens the objective, preserving history.
        status = "relearning"
        lapse_count += 1
    if qualifies:
        status = "mastered"
        due = None
        if state.status != "mastered":
            milestones = milestones + (when,)
        mastered_at = mastered_at or when
        is_new_context = event.context_family_id is not None and event.context_family_id not in families
        if (
            state.mastered_at is not None
            and is_new_context
            and when - utc(state.mastered_at) >= timedelta(days=POLICY.delayed_confirmation_days)
        ):
            confirmed = confirmed or when
        if event.context_family_id and event.context_family_id not in families:
            families = families + (event.context_family_id,)
    if intervention:
        # Repeated valid failures change the intervention, not the historical score.
        # One day both reduces minute-scale repetition and respects the weak-skill bound.
        due = when + timedelta(days=1)
    return state.model_copy(
        update={
            "status": status,
            "card": reviewed_card.to_dict(),
            "next_due": due,
            "last_assessed_at": when,
            "last_score": result.score.model_dump(),
            "review_count": state.review_count + 1,
            "lapse_count": lapse_count,
            "consecutive_lapses": consecutive_lapses,
            "mastered_at": mastered_at,
            "mastery_milestones": milestones,
            "mastery_family_ids": families,
            "delayed_confirmed_at": confirmed,
            "applied_episode_ids": state.applied_episode_ids + (event.episode_id,),
            "applied_event_ids": state.applied_event_ids + (event.id,),
            "intervention_recommended": intervention,
        }
    )


def canonical_events(events: list[ReviewObservation]) -> list[ReviewObservation]:
    """Deduplicate delivery and choose first server-accepted episode plus its corrections."""
    by_id: dict[str, ReviewObservation] = {}
    for event in events:
        previous = by_id.get(event.id)
        if previous is not None and previous != event:
            raise DuplicateConflict("review event id reused for different evidence")
        by_id[event.id] = event
    roots: dict[str, list[ReviewObservation]] = {}
    for event in by_id.values():
        if event.revision == 1:
            roots.setdefault(event.episode_id, []).append(event)
    for event in by_id.values():
        if event.revision == 1:
            continue
        previous = by_id.get(event.supersedes_id or "")
        if (
            previous is None
            or previous.episode_id != event.episode_id
            or previous.revision + 1 != event.revision
            or (previous.learner_id, previous.sense_id, previous.skill, previous.occurred_at)
            != (event.learner_id, event.sense_id, event.skill, event.occurred_at)
        ):
            raise DomainError("invalid correction lineage or changed assessment time/objective")
    selected = []
    for candidates in roots.values():
        chosen = min(candidates, key=lambda e: (utc(e.received_at), e.id))
        while True:
            corrections = [e for e in by_id.values() if e.supersedes_id == chosen.id]
            if len(corrections) > 1:
                raise DuplicateConflict("concurrent corrections require revision reconciliation")
            if not corrections:
                break
            chosen = corrections[0]
        selected.append(chosen)
    return sorted(selected, key=lambda e: (utc(e.occurred_at), utc(e.received_at), e.id))


def replay_review_events(
    events: list[ReviewObservation],
    *,
    learner_id: str | None = None,
    sense_id: str | None = None,
    skill: Skill | None = None,
) -> LearningState:
    if events:
        first = events[0]
        learner_id, sense_id, skill = first.learner_id, first.sense_id, first.skill
    if learner_id is None or sense_id is None or skill is None:
        raise DomainError("empty history requires an explicit objective")
    state = empty_state(learner_id, sense_id, skill)
    for event in events:
        _identity(state, event)
    for event in canonical_events(events):
        # Corrections retain original timestamp and result; the audit chain stays in storage.
        effective = event.model_copy(update={"revision": 1, "supersedes_id": None})
        state = apply_review(state, effective)
    return state


def retrievability(state: LearningState, now: datetime) -> float:
    now = utc(now)
    if not state.card:
        return 0.0
    return scheduler().get_card_retrievability(Card.from_dict(state.card), current_datetime=now)
