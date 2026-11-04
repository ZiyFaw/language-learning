"""Pinned product policy. These are provisional product choices, not efficacy claims."""

from datetime import datetime, timedelta, timezone
from enum import StrEnum
from fractions import Fraction
from typing import Iterable
from pydantic import BaseModel, ConfigDict
from packages.contracts import POLICY_VERSION, Skill

SKILLS: tuple[Skill, ...] = tuple(Skill(s) for s in Skill)


class DomainError(ValueError):
    """Invalid evidence or transition; never converted to a learner failure."""


class DuplicateConflict(DomainError):
    pass


class ReplayRequired(DomainError):
    pass


class DomainModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Classification(StrEnum):
    short = "short"
    medium = "medium"
    long = "long"
    mastered = "mastered"


class LearningPolicy(DomainModel):
    version: str = POLICY_VERSION
    receptive_items: int = 3
    questions_per_item: int = 3
    replacement_limit: int = 2
    speaking_successes: int = 3
    speaking_max_opportunities: int = 8
    speaking_max_seconds: int = 480
    desired_retention: float = 0.9
    initial_short_days: int = 1
    initial_medium_days: int = 3
    initial_long_days: int = 7
    delayed_confirmation_days: int = 7
    repeated_lapse_threshold: int = 3
    new_cycle_seconds: tuple[int, int, int, int] = (360, 360, 480, 300)
    introduction_seconds: int = 60
    review_seconds: int = 180
    collected_share: Fraction = Fraction(1, 5)


POLICY = LearningPolicy()


def utc(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise DomainError("timestamp must include an explicit timezone")
    return value.astimezone(timezone.utc)


def ordered_scope(skills: Iterable[Skill | str]) -> tuple[Skill, ...]:
    values = tuple(Skill(s) for s in skills)
    if len(values) != len(set(values)):
        raise DomainError("duplicate skill in scope")
    return tuple(s for s in SKILLS if s in values)


def classify(score: Fraction) -> Classification:
    if not 0 <= score <= 1:
        raise DomainError("score outside [0,1]")
    if score == 1:
        return Classification.mastered
    if score < Fraction(1, 2):
        return Classification.short
    if score <= Fraction(7, 10):
        return Classification.medium
    return Classification.long


def initial_interval(band: Classification, policy: LearningPolicy = POLICY) -> timedelta | None:
    return {
        Classification.short: timedelta(days=policy.initial_short_days),
        Classification.medium: timedelta(days=policy.initial_medium_days),
        Classification.long: timedelta(days=policy.initial_long_days),
        Classification.mastered: None,
    }[band]
