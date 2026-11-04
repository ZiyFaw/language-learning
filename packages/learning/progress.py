"""Coverage and diagnostic summaries do not fabricate retrieval evidence."""

from datetime import datetime, timedelta
from typing import Literal
from packages.contracts import Skill
from .policy import SKILLS, DomainError, DomainModel, ordered_scope, utc
from .scheduler import LearningState


class SenseCoverage(DomainModel):
    sense_id: str
    selected_skills: tuple[Skill, ...]
    selected_mastered: bool
    all_four_mastered: bool
    mastered_skills: tuple[Skill, ...]
    inactive_skills: tuple[Skill, ...]
    delayed_confirmed_skills: tuple[Skill, ...]


def sense_coverage(sense_id: str, states: list[LearningState], enabled_modules: list[Skill]) -> SenseCoverage:
    scope = ordered_scope(enabled_modules)
    relevant = [s for s in states if s.sense_id == sense_id]
    if len({s.skill for s in relevant}) != len(relevant):
        raise DomainError("duplicate current skill projection")
    mastered = tuple(s for s in SKILLS if any(r.skill == s and r.status == "mastered" for r in relevant))
    confirmed = tuple(s for s in SKILLS if any(r.skill == s and r.delayed_confirmed_at for r in relevant))
    return SenseCoverage(
        sense_id=sense_id,
        selected_skills=scope,
        selected_mastered=bool(scope) and set(scope).issubset(mastered),
        all_four_mastered=set(SKILLS).issubset(mastered),
        mastered_skills=mastered,
        inactive_skills=tuple(s for s in SKILLS if s not in scope),
        delayed_confirmed_skills=confirmed,
    )


def entry_mastered(
    common_sense_ids: list[str], states: list[LearningState], *, enabled_modules: list[Skill] | None = None
) -> bool:
    if not common_sense_ids:
        return False
    selected = list(SKILLS) if enabled_modules is None else enabled_modules
    return all(sense_coverage(s, states, selected).selected_mastered for s in common_sense_ids)


class ExposureObservation(DomainModel):
    id: str
    learner_id: str
    sense_id: str
    family_id: str
    kind: Literal["served", "exposed", "assessed"]
    occurred_at: datetime
    role: Literal["primary", "secondary", "support"] = "support"
    assessment_event_id: str | None = None


class ContextCoverage(DomainModel):
    sense_id: str
    served_count: int
    exposed_count: int
    assessed_count: int
    last_exposed_at: datetime | None
    families_exposed: tuple[str, ...]


def context_coverage(sense_id: str, events: list[ExposureObservation]) -> ContextCoverage:
    unique: dict[str, ExposureObservation] = {}
    for event in events:
        if event.id in unique and unique[event.id] != event:
            raise DomainError("exposure id conflicts with existing observation")
        if event.sense_id != sense_id:
            continue
        if event.kind == "assessed" and (event.role == "support" or not event.assessment_event_id):
            raise DomainError("supporting exposure is not attributable assessment")
        utc(event.occurred_at)
        unique[event.id] = event
    values = list(unique.values())
    exposed = [e for e in values if e.kind == "exposed"]
    return ContextCoverage(
        sense_id=sense_id,
        served_count=sum(e.kind == "served" for e in values),
        exposed_count=len(exposed),
        assessed_count=sum(e.kind == "assessed" for e in values),
        last_exposed_at=max((utc(e.occurred_at) for e in exposed), default=None),
        families_exposed=tuple(sorted({e.family_id for e in exposed})),
    )


def neglected_mastered_senses(
    states: list[LearningState], coverage: list[ContextCoverage], now: datetime, *, after_days: int = 7
) -> set[str]:
    now = utc(now)
    covered = {c.sense_id: c for c in coverage}
    result = set()
    for state in states:
        if state.status != "mastered" or state.mastered_at is None:
            continue
        last = covered.get(state.sense_id)
        since = last.last_exposed_at if last and last.last_exposed_at else state.mastered_at
        if now - utc(since) >= timedelta(days=after_days):
            result.add(state.sense_id)
    return result


class DiagnosticObservation(DomainModel):
    sense_id: str
    skill: Skill
    correct: bool | None
    prerequisite_ids: tuple[str, ...] = ()
    unassisted: bool = True


class DiagnosticSummary(DomainModel):
    enabled_modules: tuple[Skill, ...]
    estimated_known_objectives: tuple[str, ...]
    prerequisite_recommendations: tuple[str, ...]
    assessed_counts: dict[Skill, int]
    uncertain_count: int
    mastery_awarded: bool = False
    starting_from_zero: bool = False


def diagnostic_summary(
    observations: list[DiagnosticObservation], enabled_modules: list[Skill], *, start_from_zero: bool = False
) -> DiagnosticSummary:
    scope = ordered_scope(enabled_modules)
    # A diagnostic is a curriculum estimate, not an import of mastery or memory states.
    eligible = [o for o in observations if o.skill in scope and o.unassisted]
    if start_from_zero:
        eligible = []
    known = tuple(sorted({f"{o.sense_id}:{o.skill}" for o in eligible if o.correct is True}))
    prerequisites = tuple(sorted({p for o in eligible if o.correct is False for p in o.prerequisite_ids}))
    return DiagnosticSummary(
        enabled_modules=scope,
        estimated_known_objectives=known,
        prerequisite_recommendations=prerequisites,
        assessed_counts={s: sum(o.skill == s and o.correct is not None for o in eligible) for s in scope},
        uncertain_count=sum(o.correct is None for o in eligible),
        starting_from_zero=start_from_zero,
    )


def coverage_by_band(
    known_lexeme_ids: set[str], ranked_entries: dict[str, int], bands: tuple[int, ...]
) -> dict:
    """Coverage counts, never a highest-seen rank treated as proficiency."""
    return {
        str(band): {
            "known": sum(rank <= band and key in known_lexeme_ids for key, rank in ranked_entries.items()),
            "total": sum(rank <= band for rank in ranked_entries.values()),
        }
        for band in bands
    }
