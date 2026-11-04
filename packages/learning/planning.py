"""Explainable, budgeted planning. Preferences filter allocation, never evidence."""

from datetime import datetime
from fractions import Fraction
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from pydantic import Field, model_validator
from packages.contracts import Cycle, Lifecycle, Preferences, Skill
from .policy import SKILLS, DomainError, DomainModel, POLICY, ordered_scope, utc
from .scheduler import LearningState, retrievability


class Candidate(DomainModel):
    lexeme_id: str
    sense_id: str
    frequency_rank: int = Field(gt=0)
    frequency_dataset: str
    frequency_version: str
    approved_counts: dict[Skill, int]
    prerequisite_ids: tuple[str, ...] = ()
    support_sense_ids: tuple[str, ...] = ()
    suspended: bool = False
    learner_requested: bool = False
    estimated_seconds: dict[Skill, int] = Field(default_factory=dict)

    @model_validator(mode="after")
    def valid_inventory(self):
        if any(n < 0 for n in self.approved_counts.values()):
            raise ValueError("inventory count cannot be negative")
        if any(n <= 0 for n in self.estimated_seconds.values()):
            raise ValueError("content duration must be positive")
        return self


class UnfinishedWork(DomainModel):
    cycle: Cycle
    remaining_seconds: int = Field(gt=0)
    explicitly_continue_original: bool = False


class PlannedWork(DomainModel):
    kind: Literal["review", "relearning", "continuation", "new"]
    sense_id: str
    required_modules: tuple[Skill, ...]
    estimated_seconds: int
    total_remaining_seconds: int
    reason: str
    cycle_id: str | None = None
    frequency_rank: int | None = None
    maintenance_senses: tuple[str, ...] = ()
    intervention: bool = False


class StudyPlan(DomainModel):
    state: Literal["ready", "paused", "no_eligible_content"]
    enabled_modules: tuple[Skill, ...]
    preference_revision: int
    policy_version: str = POLICY.version
    budget_seconds: int
    allocated_seconds: int
    due_seconds: int
    review_focused: bool
    work: tuple[PlannedWork, ...]
    mismatched_cycle_ids: tuple[str, ...] = ()
    deferred: dict[str, str] = Field(default_factory=dict)
    free_conversation_available: bool = True


def eligible_candidate(
    candidate: Candidate, scope: tuple[Skill, ...], known_prerequisites: set[str]
) -> tuple[bool, str]:
    if candidate.suspended:
        return False, "Vocabulary is suspended"
    if not set(candidate.prerequisite_ids).issubset(known_prerequisites):
        return False, "A prerequisite needs introduction"
    for skill in scope:
        required = 5 if skill in (Skill.listening, Skill.reading) else 1
        if candidate.approved_counts.get(skill, 0) < required:
            return False, f"Approved {skill.value} content or replacement inventory is missing"
    return True, "Ready in frequency order"


def build_plan(
    preferences: Preferences,
    now: datetime,
    reviews: list[LearningState],
    candidates: list[Candidate],
    unfinished: list[UnfinishedWork] | None = None,
    *,
    known_prerequisites: set[str] | None = None,
    neglected_senses: set[str] | None = None,
    introduced_count: int = 0,
    collected_introduced_count: int = 0,
    min_slice_seconds: int = 60,
) -> StudyPlan:
    now = utc(now)
    if len({(c.frequency_dataset, c.frequency_version) for c in candidates}) > 1:
        raise DomainError("a study plan requires one pinned frequency dataset version")
    scope = ordered_scope(preferences.enabled_modules)
    budget = preferences.daily_minutes * 60
    if not scope:
        return StudyPlan(
            state="paused",
            enabled_modules=(),
            preference_revision=preferences.revision,
            budget_seconds=budget,
            allocated_seconds=0,
            due_seconds=0,
            review_focused=False,
            work=(),
        )
    if introduced_count < 0 or not 0 <= collected_introduced_count <= introduced_count:
        raise DomainError("invalid introduction accounting")
    if min_slice_seconds <= 0:
        raise DomainError("minimum work slice must be positive")
    unfinished = unfinished or []
    prerequisites = known_prerequisites or set()
    neglected = neglected_senses or set()
    objective = {(r.sense_id, r.skill): r for r in reviews}
    if len(objective) != len(reviews):
        raise DomainError("planner requires one current state per sense-skill")
    due = [
        r
        for r in reviews
        if r.skill in scope and r.status != "mastered" and r.next_due is not None and utc(r.next_due) <= now
    ]
    deferred: dict[str, str] = {}
    inventory = {c.sense_id: c for c in candidates}
    eligible_due = []
    for state in due:
        candidate = inventory.get(state.sense_id)
        if (
            candidate is None
            or candidate.suspended
            or candidate.approved_counts.get(state.skill, 0)
            < (5 if state.skill in (Skill.listening, Skill.reading) else 1)
            or not set(candidate.prerequisite_ids).issubset(prerequisites)
        ):
            deferred[f"{state.sense_id}:{state.skill}"] = "No approved review content is currently eligible"
        else:
            eligible_due.append(state)
    due = eligible_due
    due.sort(
        key=lambda r: (
            -(now - utc(r.next_due or now)).total_seconds(),
            retrievability(r, now),
            Fraction(r.last_score["numerator"], r.last_score["denominator"]) if r.last_score else Fraction(0),
            r.sense_id,
            SKILLS.index(r.skill),
        )
    )
    due_seconds = len(due) * POLICY.review_seconds
    selected: list[PlannedWork] = []
    remaining = budget
    per_sense: dict[str, int] = {}
    intervening_senses = {r.sense_id for r in due if r.intervention_recommended}
    for state in due:
        if remaining < min_slice_seconds:
            deferred[f"{state.sense_id}:{state.skill}"] = "Due work exceeds this sitting's time budget"
            continue
        if per_sense.get(state.sense_id, 0) >= (1 if state.sense_id in intervening_senses else 2):
            deferred[f"{state.sense_id}:{state.skill}"] = "Spread repeated work across sittings"
            continue
        # Repeated lapses change the recommendation rather than multiplying repetitions.
        reason = (
            "Try an easier context or prerequisite explanation"
            if state.intervention_recommended
            else (
                "Revisit a sense you marked unknown"
                if state.status == "relearning"
                else f"{state.skill.value.title()} is due again"
            )
        )
        allocated = min(POLICY.review_seconds, remaining)
        selected.append(
            PlannedWork(
                kind="relearning" if state.status == "relearning" else "review",
                sense_id=state.sense_id,
                required_modules=(state.skill,),
                estimated_seconds=allocated,
                total_remaining_seconds=POLICY.review_seconds,
                reason=reason,
                intervention=state.intervention_recommended,
            )
        )
        remaining -= allocated
        per_sense[state.sense_id] = per_sense.get(state.sense_id, 0) + 1
    reserved: set[str] = {work.sense_id for work in selected}
    mismatched = []
    for item in unfinished:
        cycle = item.cycle
        if cycle.state in (Lifecycle.completed, Lifecycle.incomplete):
            continue
        reserved.add(cycle.sense_id)
        if cycle.required_modules != scope and not item.explicitly_continue_original:
            mismatched.append(cycle.id)
            continue
        if remaining < min_slice_seconds:
            deferred[cycle.id] = "Continuation reserved for the next sitting"
            continue
        allocated = min(remaining, item.remaining_seconds)
        selected.append(
            PlannedWork(
                kind="continuation",
                sense_id=cycle.sense_id,
                required_modules=cycle.required_modules,
                estimated_seconds=allocated,
                total_remaining_seconds=item.remaining_seconds,
                cycle_id=cycle.id,
                reason="Continue the original cycle requirements",
            )
        )
        remaining -= allocated
    new_added = 0
    collected_added = 0
    # Frequency remains primary; supporting coverage only breaks equivalent rank ties.
    candidates = sorted(
        candidates,
        key=lambda c: (c.frequency_rank, -len(set(c.support_sense_ids) & neglected), c.lexeme_id, c.sense_id),
    )
    for candidate in candidates:
        if candidate.frequency_rank > preferences.goal_frequency and not candidate.learner_requested:
            deferred[candidate.sense_id] = "Outside your selected frequency target"
            continue
        if candidate.sense_id in reserved:
            deferred[candidate.sense_id] = "A review or unfinished cycle already covers this sense"
            continue
        if all(
            objective.get((candidate.sense_id, skill)) is not None
            and objective[(candidate.sense_id, skill)].status == "mastered"
            for skill in scope
        ):
            deferred[candidate.sense_id] = "Already mastered in the selected skills"
            continue
        if all(
            objective.get((candidate.sense_id, skill)) is not None
            and objective[(candidate.sense_id, skill)].status != "unassessed"
            for skill in scope
        ):
            deferred[candidate.sense_id] = "Selected objectives already introduced; continue due review"
            continue
        eligible, reason = eligible_candidate(candidate, scope, prerequisites)
        if not eligible:
            deferred[candidate.sense_id] = reason
            continue
        if candidate.learner_requested:
            share = Fraction(
                collected_introduced_count + collected_added + 1, introduced_count + new_added + 1
            )
            if share > POLICY.collected_share:
                deferred[candidate.sense_id] = "Collection queue share reserved for a later plan"
                continue
        if remaining < min_slice_seconds or due_seconds >= budget:
            deferred[candidate.sense_id] = "Review workload uses this sitting's budget"
            continue
        total = POLICY.introduction_seconds + sum(
            candidate.estimated_seconds.get(s, POLICY.new_cycle_seconds[SKILLS.index(s)]) for s in scope
        )
        if total <= 0:
            raise DomainError("invalid content duration estimate")
        allocated = min(total, remaining)
        selected.append(
            PlannedWork(
                kind="new",
                sense_id=candidate.sense_id,
                required_modules=scope,
                estimated_seconds=allocated,
                total_remaining_seconds=total,
                reason="From your collection queue"
                if candidate.learner_requested
                else "Next eligible sense in the pinned frequency ranking",
                frequency_rank=candidate.frequency_rank,
                maintenance_senses=tuple(sorted(set(candidate.support_sense_ids) & neglected)),
            )
        )
        remaining -= allocated
        new_added += 1
        collected_added += candidate.learner_requested
        reserved.add(candidate.sense_id)
    return StudyPlan(
        state="ready" if selected else "no_eligible_content",
        enabled_modules=scope,
        preference_revision=preferences.revision,
        budget_seconds=budget,
        allocated_seconds=budget - remaining,
        due_seconds=due_seconds,
        review_focused=due_seconds >= budget,
        work=tuple(selected),
        mismatched_cycle_ids=tuple(mismatched),
        deferred=deferred,
    )


def should_remind(
    preferences: Preferences, now: datetime, reviews: list[LearningState], *, acknowledged_revision: int
) -> bool:
    if (
        not preferences.reminders
        or not preferences.enabled_modules
        or acknowledged_revision != preferences.revision
    ):
        return False
    try:
        local = utc(now).astimezone(ZoneInfo(preferences.timezone))
    except ZoneInfoNotFoundError as exc:
        raise DomainError("unknown reminder timezone") from exc
    start, end, hour = preferences.quiet_start, preferences.quiet_end, local.hour
    quiet = (start <= hour < end) if start < end else (hour >= start or hour < end) if start > end else False
    if quiet:
        return False
    return any(
        r.skill in preferences.enabled_modules
        and r.status != "mastered"
        and r.next_due is not None
        and utc(r.next_due) <= utc(now)
        for r in reviews
    )
