"""Import metadata contracts: source rights and ranking/framework editions remain explicit."""

from pydantic import BaseModel, ConfigDict, Field, model_validator
from packages.contracts import Lexeme


class SourceRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    version: str
    source_url: str
    license_id: str
    license_url: str
    attribution: str
    redistribution_permitted: bool
    reviewed_by: str | None = None


class FrequencyDataset(SourceRecord):
    corpus_domain: str
    observation_period: str
    normalization: str
    tokenizer_version: str
    measure: str
    blend_method: str
    tie_breaker: str = "stable lexical ID"


class ProficiencyFramework(SourceRecord):
    framework: str
    edition: str
    levels: list[str]
    source_kind: str


class CurriculumImport(BaseModel):
    model_config = ConfigDict(extra="forbid")
    entries: list[Lexeme]
    frequency_datasets: list[FrequencyDataset] = Field(default_factory=list)
    frameworks: list[ProficiencyFramework] = Field(default_factory=list)
    production: bool = False

    @model_validator(mode="after")
    def validate_sources(self):
        datasets = {(x.id, x.version): x for x in self.frequency_datasets}
        frameworks = {(x.framework, x.edition): x for x in self.frameworks}
        if len({entry.id for entry in self.entries}) != len(self.entries):
            raise ValueError("duplicate lexical ID")
        sense_ids = [s.id for entry in self.entries for s in entry.senses]
        if len(set(sense_ids)) != len(sense_ids):
            raise ValueError("sense IDs must be globally unique")
        for source in [*self.frequency_datasets, *self.frameworks]:
            if self.production and (not source.redistribution_permitted or not source.reviewed_by):
                raise ValueError("production source rights must be explicitly reviewed")
        for entry in self.entries:
            for rank in entry.frequency:
                if (rank.dataset, rank.version) not in datasets:
                    raise ValueError("frequency source/version missing")
            for mapping in entry.classifications:
                framework = frameworks.get((mapping.framework, mapping.edition))
                if not framework:
                    raise ValueError("framework edition source missing")
                if mapping.level is not None and mapping.level not in framework.levels:
                    raise ValueError("unsupported framework level")
        return self
