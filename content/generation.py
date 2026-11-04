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
    # Resolved from canonical catalog immediately before generation; caller values are overwritten.
    target_form: str | None = None
    sense_description: str | None = None
    allowed_forms: dict[str, list[str]] = Field(default_factory=dict)


class CandidateGenerator(Protocol):
    def generate(self, brief: GenerationBrief) -> dict: ...


def generate_candidate(
    brief: GenerationBrief, generator: CandidateGenerator, lexemes: list[Lexeme], *, approved_jobs: set[str]
) -> tuple[Asset, list[str]]:
    if brief.approved_job_id not in approved_jobs:
        raise PermissionError("content generation job has not been authorized")
    entries = {entry.id: entry for entry in lexemes}
    targets = [(entry, sense) for entry in lexemes for sense in entry.senses if sense.id == brief.sense_id]
    if len(targets) != 1:
        raise ValueError("brief needs one canonical target sense")
    target, sense = targets[0]
    if brief.usage_pattern_id not in sense.usage_patterns:
        raise ValueError("brief usage pattern does not belong to intended sense")
    if set(brief.allowed_lexeme_ids) - entries.keys():
        raise ValueError("brief references missing lexical entries")
    resolved = brief.model_copy(
        update={
            "target_form": target.form,
            "sense_description": sense.meaning,
            "allowed_forms": {
                entry_id: [entries[entry_id].form, *entries[entry_id].alternate_forms]
                for entry_id in brief.allowed_lexeme_ids
            },
        }
    )
    asset = Asset.model_validate(generator.generate(resolved))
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
