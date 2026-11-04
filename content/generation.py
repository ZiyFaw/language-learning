"""Generation returns draft candidates only. Durable job transport is supplied by worker layer."""

from typing import Protocol
from pydantic import BaseModel, ConfigDict, Field
from packages.contracts import Asset, Lexeme, Skill
from content.validation import validate_asset


class GenerationBrief(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    version: int = Field(ge=1)
    sense_id: str
    usage_pattern_id: str
    skill: Skill
    scenario: str
    allowed_lexeme_ids: list[str]
    prerequisite_ids: list[str]
    max_characters: int = Field(ge=10, le=3000)
    approved_job_id: str
    source_license: str


class CandidateGenerator(Protocol):
    def generate(self, brief: GenerationBrief) -> dict: ...


def generate_candidate(
    brief: GenerationBrief, generator: CandidateGenerator, lexemes: list[Lexeme], *, approved_jobs: set[str]
) -> tuple[Asset, list[str]]:
    if brief.approved_job_id not in approved_jobs:
        raise PermissionError("content generation job has not been authorized")
    asset = Asset.model_validate(generator.generate(brief))
    if asset.status != "draft":
        raise ValueError("generator may only create drafts")
    if (asset.sense_id, asset.usage_pattern_id, asset.skill) != (
        brief.sense_id,
        brief.usage_pattern_id,
        brief.skill,
    ):
        raise ValueError("candidate violates the versioned brief")
    issues = validate_asset(asset, lexemes, require_audio=False)
    if len(asset.text) > brief.max_characters:
        issues.append("brief_length_exceeded")
    if set(asset.prerequisite_ids) - set(brief.prerequisite_ids):
        issues.append("undeclared_prerequisite")
    if any(set(t.lexeme_ids) - set(brief.allowed_lexeme_ids) for t in asset.tokens):
        issues.append("undeclared_vocabulary")
    return asset, sorted(set(issues))
