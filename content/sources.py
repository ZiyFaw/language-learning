"""Import metadata contracts: source rights and ranking/framework editions remain explicit."""

from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator
from packages.contracts import Lexeme


class SourceRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    version: str
    source_url: str
    license_id: str
    license_url: str
    attribution: str
    redistribution_permitted: StrictBool
    reviewed_by: str | None = None

    @model_validator(mode="after")
    def nonempty_source(self):
        for name in ("id", "version", "source_url", "license_id", "license_url", "attribution"):
            if not getattr(self, name).strip():
                raise ValueError("source provenance fields cannot be blank")
        for value in self.__dict__.values():
            if isinstance(value, str) and not value.strip():
                raise ValueError("source metadata strings cannot be blank")
        return self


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
    entries: list[Lexeme] = Field(min_length=1)
    frequency_datasets: list[FrequencyDataset] = Field(default_factory=list)
    frameworks: list[ProficiencyFramework] = Field(default_factory=list)
    production: bool = False

    @model_validator(mode="after")
    def validate_sources(self):
        datasets = {(x.id, x.version): x for x in self.frequency_datasets}
        frameworks = {(x.framework, x.edition): x for x in self.frameworks}
        if len(datasets) != len(self.frequency_datasets) or len(frameworks) != len(self.frameworks):
            raise ValueError("duplicate source version or framework edition")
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
                source = datasets.get((rank.dataset, rank.version))
                if source is None:
                    raise ValueError("frequency source/version missing")
                if rank.license != source.license_id:
                    raise ValueError("frequency entry license differs from its source manifest")
            for mapping in entry.classifications:
                framework = frameworks.get((mapping.framework, mapping.edition))
                if not framework:
                    raise ValueError("framework edition source missing")
                if mapping.level is not None and mapping.level not in framework.levels:
                    raise ValueError("unsupported framework level")
        return self
