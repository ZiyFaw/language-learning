"""Conservative starting-point estimates, never scheduler or mastery evidence.

The backend supplies scored responses plus their immutable asset context. A correct
question does not imply knowledge of a frequency band or incidental prerequisites.
"""

from fractions import Fraction
from typing import Literal

from packages.contracts import Outcome, Score, Skill, SpeakingEvidence, Validity, WritingEvidence
from .policy import DomainError, DomainModel, ordered_scope

SelfReport = Literal["beginner", "returning"]
RecommendationAction = Literal[
    "structured_practice_paused",
    "begin_with_approved_foundation",
    "confirm_returning_knowledge",
    "begin_with_targeted_foundation",
    "continue_with_standard_foundation",
]


class DiagnosticContext(DomainModel):
    sense_id: str
    family_id: str
    prerequisite_ids: tuple[str, ...] = ()
    tested_prerequisite_ids: tuple[str, ...] = ()
    target_tested: bool = True


class StartingSkillEstimate(DomainModel):
    skill: Skill
    state: Literal["unassessed", "uncertain", "needs_support", "promising"]
    score: Score | None = None
    observed_sense_id: str | None = None
    context_family_id: str | None = None
    confidence: Literal["unassessed", "tentative"] = "unassessed"
    evidence_count: int = 0
    recommended_difficulty: Literal["scaffolded_foundation", "standard_foundation"] = "scaffolded_foundation"


class DiagnosticRecommendation(DomainModel):
    enabled_modules: tuple[Skill, ...]
    self_report: Literal["beginner", "returning"]
    recommendation: Literal[
        "structured_practice_paused",
        "begin_with_approved_foundation",
        "confirm_returning_knowledge",
        "begin_with_targeted_foundation",
        "continue_with_standard_foundation",
    ]
    starting_difficulty: Literal["scaffolded_foundation", "standard_foundation"]
    skill_estimates: tuple[StartingSkillEstimate, ...]
    tentative_known_objectives: tuple[str, ...] = ()
    prerequisite_recommendations: tuple[str, ...] = ()
    tentative_known_prerequisites: tuple[str, ...] = ()
    uncertainty: tuple[str, ...]
    starting_from_zero: bool = False
    mastery_granted: Literal[False] = False
    allows_frequency_skip: Literal[False] = False
    policy_version: str = "diagnostic-1.0.0"


def _score_response(skill: Skill, response: dict) -> Score | None:
    if response.get("assisted") or response.get("validity", "unassisted") != "unassisted":
        return None
    if skill in (Skill.listening, Skill.reading):
        correct, total = response.get("correct"), response.get("total")
        if type(correct) is not int or type(total) is not int or total <= 0 or not 0 <= correct <= total:
            raise DomainError("invalid diagnostic comprehension components")
        return Score(numerator=correct, denominator=total)
    if skill == Skill.writing:
        writing = WritingEvidence.model_validate(response)
        if writing.validity != Validity.unassisted:
            return None
        return Score(numerator=writing.content_score + writing.usage_score, denominator=4)
    evidence = SpeakingEvidence.model_validate(response)
    if evidence.outcome in (Outcome.uncertain, Outcome.invalid_prompt, Outcome.assisted):
        return None
    # This is one observed target-use opportunity, not a three-use module score.
    return Score(numerator=int(evidence.outcome == Outcome.correct), denominator=1)


def estimate_starting_knowledge(
    responses: dict[str, dict],
    enabled_modules: list[Skill | str],
    self_report: SelfReport = "beginner",
    *,
    contexts: dict[str, DiagnosticContext] | None = None,
    start_from_zero: bool = False,
) -> DiagnosticRecommendation:
    if self_report not in ("beginner", "returning"):
        raise DomainError("self-report must be beginner or returning")
    scope = ordered_scope(enabled_modules)
    contexts = contexts or {}
    estimates = []
    known: set[str] = set()
    prerequisites: set[str] = set()
    known_prerequisites: set[str] = set()
    uncertainty = {"no_delayed_retention_evidence", "self_report_is_unverified"}
    for skill in scope:
        response = None if start_from_zero else responses.get(skill.value)
        context = contexts.get(skill.value)
        if response is None:
            estimates.append(StartingSkillEstimate(skill=skill, state="unassessed"))
            uncertainty.add(f"{skill.value}:unassessed")
            continue
        if context is None or not context.sense_id or not context.family_id or not context.target_tested:
            estimates.append(StartingSkillEstimate(skill=skill, state="uncertain"))
            uncertainty.add(f"{skill.value}:unattributed_target_evidence")
            continue
        score = _score_response(skill, response)
        if score is None:
            estimates.append(
                StartingSkillEstimate(
                    skill=skill,
                    state="uncertain",
                    observed_sense_id=context.sense_id,
                    context_family_id=context.family_id,
                )
            )
            uncertainty.add(f"{skill.value}:assisted_or_uncertain")
            continue
        value = Fraction(score.numerator, score.denominator)
        promising = value > Fraction(7, 10)
        estimates.append(
            StartingSkillEstimate(
                skill=skill,
                state="promising" if promising else "needs_support",
                score=score,
                observed_sense_id=context.sense_id,
                context_family_id=context.family_id,
                confidence="tentative",
                evidence_count=1,
                recommended_difficulty="standard_foundation" if promising else "scaffolded_foundation",
            )
        )
        uncertainty.add(f"{skill.value}:single_context_sample")
        if value == 1:
            known.add(f"{context.sense_id}:{skill.value}")
            known_prerequisites.update(context.tested_prerequisite_ids)
        else:
            prerequisites.update(context.prerequisite_ids)
    prerequisites.difference_update(known_prerequisites)
    # Unobserved or weak enabled skills keep the combined recommendation scaffolded.
    standard = bool(estimates) and all(e.state == "promising" for e in estimates)
    recommendation: RecommendationAction
    if not scope:
        recommendation = "structured_practice_paused"
    elif start_from_zero:
        recommendation = "begin_with_approved_foundation"
    elif any(e.state == "needs_support" for e in estimates):
        recommendation = "begin_with_targeted_foundation"
    elif standard:
        recommendation = "continue_with_standard_foundation"
    elif self_report == "returning":
        recommendation = "confirm_returning_knowledge"
    else:
        recommendation = "begin_with_approved_foundation"
    return DiagnosticRecommendation(
        enabled_modules=scope,
        self_report=self_report,
        recommendation=recommendation,
        starting_difficulty="standard_foundation" if standard else "scaffolded_foundation",
        skill_estimates=tuple(estimates),
        tentative_known_objectives=tuple(sorted(known)),
        prerequisite_recommendations=tuple(sorted(prerequisites)),
        tentative_known_prerequisites=tuple(sorted(known_prerequisites)),
        uncertainty=tuple(sorted(uncertainty)),
        starting_from_zero=start_from_zero,
    )
