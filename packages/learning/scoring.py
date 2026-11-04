"""Exact module arithmetic and scope finalization, with no persistence or network."""

from collections.abc import Iterable, Mapping
from fractions import Fraction
from typing import Literal
from pydantic import Field, model_validator
from packages.contracts import ModuleResult, Outcome, Score, Skill, Validity
from .policy import Classification, DomainError, DomainModel, POLICY, classify, ordered_scope


class ComprehensionItem(DomainModel):
    id: str
    slot: int = Field(ge=0, le=2)
    family_id: str
    answers: tuple[bool | None, ...] = ()
    submitted: bool = False
    validity: Validity = Validity.unassisted
    target_tested: bool = True
    extra_practice: bool = False

    @model_validator(mode="after")
    def submitted_shape(self):
        if self.submitted and len(self.answers) != POLICY.questions_per_item:
            raise ValueError("submitted item requires three answers (None means unanswered)")
        return self


class CycleResult(DomainModel):
    score_scope: tuple[Skill, ...]
    score: Score
    classification: Classification
    mastered_skills: tuple[Skill, ...]
    weak_skills: tuple[Skill, ...]
    validity: Validity
    policy_version: str = POLICY.version

    @property
    def fraction(self) -> Fraction:
        return Fraction(self.score.numerator, self.score.denominator)

    @property
    def percentage(self) -> float:
        return float(100 * self.fraction)


def as_fraction(score: Score) -> Fraction:
    return Fraction(score.numerator, score.denominator)


def exact_score(value: Fraction) -> Score:
    return Score(numerator=value.numerator, denominator=value.denominator)


def score_receptive(skill: Skill, items: Iterable[ComprehensionItem]) -> ModuleResult:
    skill = Skill(skill)
    if skill not in (Skill.listening, Skill.reading):
        raise DomainError("receptive evidence cannot score a productive skill")
    committed: dict[int, ComprehensionItem] = {}
    identities: dict[str, ComprehensionItem] = {}
    for item in items:
        if item.id in identities and identities[item.id] != item:
            raise DomainError("item identity reused for different evidence")
        identities[item.id] = item
        if item.extra_practice or not item.submitted:
            continue
        if item.validity != Validity.unassisted or not item.target_tested:
            continue
        previous = committed.get(item.slot)
        if previous is not None and previous != item:
            raise DomainError("two canonical submitted items for one slot")
        committed[item.slot] = item
    if len(committed) < POLICY.receptive_items:
        return ModuleResult(skill=skill)
    if len({i.family_id for i in committed.values()}) != POLICY.receptive_items:
        raise DomainError("repeated content family is not fresh assessment evidence")
    correct = sum(answer is True for item in committed.values() for answer in item.answers)
    return ModuleResult(skill=skill, score=Score(numerator=correct, denominator=9), terminal=True)


def score_speaking(outcomes: Iterable[Outcome | str], terminal: bool = False) -> ModuleResult:
    values = tuple(Outcome(o) for o in outcomes)
    assessable = tuple(o for o in values if o not in (Outcome.uncertain, Outcome.invalid_prompt))
    successes = min(POLICY.speaking_successes, assessable.count(Outcome.correct))
    # Technical pauses remain pending even when no response can be judged.
    if not terminal:
        return ModuleResult(skill=Skill.speaking)
    return ModuleResult(
        skill=Skill.speaking,
        terminal=True,
        score=Score(numerator=successes, denominator=max(POLICY.speaking_successes, len(assessable))),
    )


def score_writing(
    content: int, usage: int, validity: Validity = Validity.unassisted, target_tested: bool = True
) -> ModuleResult:
    if type(content) is not int or type(usage) is not int or content not in range(3) or usage not in range(3):
        raise DomainError("writing dimensions must be integers in {0,1,2}")
    validity = Validity(validity)
    if validity in (Validity.uncertain, Validity.invalid):
        return ModuleResult(skill=Skill.writing, validity=validity, writing_usage=usage)
    return ModuleResult(
        skill=Skill.writing,
        score=Score(numerator=content + usage, denominator=4),
        terminal=True,
        validity=validity,
        writing_usage=usage,
        target_tested=target_tested,
    )


def finalize_cycle(
    required_modules: Iterable[Skill | str], results: Mapping[Skill | str, ModuleResult]
) -> CycleResult | None:
    """Average only the immutable required snapshot, never current preferences.

    None means paused/no scope or pending evidence; technical uncertainty is not zero.
    A perfect assisted result may be displayed, but cannot enter the mastered branch.
    """
    scope = ordered_scope(required_modules)
    if not scope:
        return None
    normalized = {Skill(k): v for k, v in results.items()}
    for skill, result in normalized.items():
        if result.skill != skill:
            raise DomainError("result skill does not match mapping key")
    selected: list[ModuleResult] = []
    fractions: dict[Skill, Fraction] = {}
    for skill in scope:
        r = normalized.get(skill)
        if (
            r is None
            or not r.terminal
            or r.score is None
            or r.validity in (Validity.invalid, Validity.uncertain)
        ):
            return None
        selected.append(r)
        fractions[skill] = as_fraction(r.score)
    score = sum(fractions.values(), Fraction()) / len(scope)
    valid_mastery = all(r.validity == Validity.unassisted and r.target_tested for r in selected)
    band = classify(score)
    if band == Classification.mastered and not valid_mastery:
        band = Classification.long
    weak = tuple(
        r.skill
        for r in selected
        if fractions[r.skill] < Fraction(1, 2) or (r.skill == Skill.writing and r.writing_usage == 0)
    )
    return CycleResult(
        score_scope=scope,
        score=exact_score(score),
        classification=band,
        mastered_skills=scope if band == Classification.mastered else (),
        weak_skills=weak,
        validity=Validity.unassisted if valid_mastery else Validity.assisted,
    )


def rating_name(result: ModuleResult) -> Literal["Again", "Hard", "Good", "Easy"] | None:
    if (
        not result.terminal
        or result.score is None
        or result.validity != Validity.unassisted
        or not result.target_tested
    ):
        return None
    score = as_fraction(result.score)
    if score < Fraction(1, 2) or (result.skill == Skill.writing and result.writing_usage == 0):
        return "Again"
    if score <= Fraction(7, 10):
        return "Hard"
    if score < 1:
        return "Good"
    return "Easy"
