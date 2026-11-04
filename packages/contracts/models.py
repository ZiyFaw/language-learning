from datetime import datetime
from enum import StrEnum
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

CONTRACT_VERSION = "1.0.1"
POLICY_VERSION = "1.1.0"


class Wire(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Skill(StrEnum):
    listening = "listening"
    reading = "reading"
    speaking = "speaking"
    writing = "writing"


SKILLS: tuple[Skill, ...] = tuple(Skill)


class Validity(StrEnum):
    unassisted = "unassisted"
    assisted = "assisted"
    uncertain = "uncertain"
    invalid = "invalid"


class Lifecycle(StrEnum):
    ready = "ready"
    active = "active"
    paused = "paused"
    pending = "pending"
    completed = "completed"
    incomplete = "incomplete"
    unavailable = "unavailable"


class Outcome(StrEnum):
    correct = "correct"
    incorrect = "incorrect"
    absent = "absent"
    assisted = "assisted"
    uncertain = "uncertain"
    invalid_prompt = "invalid_prompt"


class Score(Wire):
    numerator: int = Field(ge=0)
    denominator: int = Field(gt=0)

    @model_validator(mode="after")
    def bounded(self):
        if self.numerator > self.denominator:
            raise ValueError("score exceeds denominator")
        return self


class Preferences(Wire):
    language: str = "zh-Hans"
    enabled_modules: list[Skill] = Field(default_factory=lambda: list(SKILLS))
    revision: int = Field(default=0, ge=0)
    timezone: str = "UTC"
    daily_minutes: int = Field(default=20, ge=1, le=180)
    question_language: str = "en"
    script: Literal["Hans", "Hant"] = "Hans"
    goal_frequency: Literal[3000, 5000, 10000] = 3000
    pinyin_enabled: bool = True
    audio_speed: float = Field(default=1.0, ge=0.5, le=1.5)
    autoplay_audio: bool = False
    reminders: bool = False
    quiet_start: int = Field(default=22, ge=0, le=23)
    quiet_end: int = Field(default=8, ge=0, le=23)
    ai_consent: bool = False
    microphone_consent: bool = False
    interests: list[str] = Field(default_factory=list, max_length=20)

    @model_validator(mode="after")
    def order(self):
        try:
            ZoneInfo(self.timezone)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError("unknown IANA timezone")
        if len(set(self.enabled_modules)) != len(self.enabled_modules):
            raise ValueError("duplicate module")
        self.enabled_modules = [s for s in SKILLS if s in self.enabled_modules]
        return self


class PreferencesUpdate(Wire):
    expected_revision: int = Field(ge=0)
    enabled_modules: list[Skill] | None = None
    daily_minutes: int | None = Field(default=None, ge=1, le=180)
    timezone: str | None = None
    question_language: str | None = None
    reminders: bool | None = None
    quiet_start: int | None = Field(default=None, ge=0, le=23)
    quiet_end: int | None = Field(default=None, ge=0, le=23)
    script: Literal["Hans", "Hant"] | None = None
    goal_frequency: Literal[3000, 5000, 10000] | None = None
    pinyin_enabled: bool | None = None
    audio_speed: float | None = Field(default=None, ge=0.5, le=1.5)
    autoplay_audio: bool | None = None
    ai_consent: bool | None = None
    microphone_consent: bool | None = None
    interests: list[str] | None = None

    @model_validator(mode="after")
    def validate_update(self):
        if "enabled_modules" in self.model_fields_set:
            if self.enabled_modules is None:
                raise ValueError("modules cannot be null; omit or use empty array")
            if len(set(self.enabled_modules)) != len(self.enabled_modules):
                raise ValueError("duplicate module")
        if self.timezone is not None:
            try:
                ZoneInfo(self.timezone)
            except (ZoneInfoNotFoundError, ValueError):
                raise ValueError("unknown IANA timezone")
        return self


class Cycle(Wire):
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: str
    sense_id: str
    required_modules: tuple[Skill, ...]
    preference_revision: int
    policy_version: str = POLICY_VERSION
    revision: int = 0
    state: Lifecycle = Lifecycle.ready

    @model_validator(mode="after")
    def scope(self):
        if not self.required_modules or self.required_modules != tuple(
            s for s in SKILLS if s in self.required_modules
        ):
            raise ValueError("cycle requires nonempty ordered unique scope")
        return self


class CycleCreate(Wire):
    sense_id: str
    review_skill: Skill | None = None
    expected_preference_revision: int = Field(ge=0)


class ModuleResult(Wire):
    skill: Skill
    score: Score | None = None
    terminal: bool = False
    validity: Validity = Validity.unassisted
    target_tested: bool = True
    writing_usage: int | None = Field(default=None, ge=0, le=2)


class Span(Wire):
    start: int = Field(ge=0)
    end: int = Field(ge=0)
    text: str

    @model_validator(mode="after")
    def ordered(self):
        if self.end < self.start:
            raise ValueError("reversed UTF16 span")
        return self


class QuestionLocalization(Wire):
    prompt: str = Field(min_length=1)
    options: list[str] = Field(min_length=2)


class Question(Wire):
    id: str
    prompt: str
    options: list[str] = Field(min_length=2)
    answer: int = Field(ge=0)
    evidence: Span
    tests_target: bool = False
    base_language: str = Field(default="en", min_length=2, max_length=16)
    localized_versions: dict[str, QuestionLocalization] = Field(default_factory=dict)

    @model_validator(mode="after")
    def answer_exists(self):
        if self.answer >= len(self.options):
            raise ValueError("answer outside options")
        for language, localized in self.localized_versions.items():
            if language == self.base_language or not 2 <= len(language) <= 16:
                raise ValueError("invalid or redundant question language")
            if len(localized.options) != len(self.options):
                raise ValueError("localized answer options must preserve answer positions")
        return self


class Token(Wire):
    id: str
    span: Span
    lexeme_ids: list[str] = Field(default_factory=list)
    sense_ids: list[str] = Field(default_factory=list)


class Asset(Wire):
    id: str
    version: int = Field(ge=1)
    family_id: str
    language: str = "zh-Hans"
    skill: Skill
    sense_id: str
    usage_pattern_id: str
    text: str
    questions: list[Question] = Field(default_factory=list)
    tokens: list[Token] = Field(default_factory=list)
    support_sense_ids: list[str] = Field(default_factory=list)
    prerequisite_ids: list[str] = Field(default_factory=list)
    audio_key: str | None = None
    checksum: str
    status: Literal["draft", "validated", "reviewed", "published", "withdrawn"] = "draft"
    demo: bool = True
    provenance: dict[str, str] = Field(default_factory=dict)
    estimated_seconds: int = Field(default=120, gt=0)


class Frequency(Wire):
    dataset: str
    version: str
    rank: int = Field(gt=0)
    license: str
    source: str


class Classification(Wire):
    framework: str
    edition: str
    level: str | None = None
    source: str


class Sense(Wire):
    id: str
    meaning: str
    usage_patterns: list[str]
    common: bool = True


class Lexeme(Wire):
    id: str
    language: str
    form: str
    alternate_forms: list[str] = Field(default_factory=list)
    pronunciations: list[str] = Field(default_factory=list)
    senses: list[Sense]
    frequency: list[Frequency] = Field(default_factory=list)
    classifications: list[Classification] = Field(default_factory=list)
    provenance: dict[str, str]


class AttemptCreate(Wire):
    cycle_id: str
    skill: Skill
    asset_id: str
    slot: int = Field(ge=0, le=2)
    question_language: str | None = Field(default=None, min_length=2, max_length=16)
    reserve_only: bool = False


class AnswerSubmit(Wire):
    expected_revision: int = Field(ge=0)
    answers: list[int | None] = Field(min_length=3, max_length=3)
    replay_count: int = Field(default=0, ge=0, le=10000)
    playback_speed: float = Field(default=1.0, ge=0.5, le=1.5)


class RevisionAction(Wire):
    expected_revision: int = Field(ge=0)


class AttemptActivate(RevisionAction):
    question_language: str | None = Field(default=None, min_length=2, max_length=16)
    preference_revision: int | None = Field(default=None, ge=0)


class SpeakingEvidence(Wire):
    opportunity_id: str
    sense_id: str
    outcome: Outcome
    evidence: list[Span] = Field(default_factory=list)
    feedback: str = ""
    suggested_correction: str | None = None
    uncertainty_reason: str | None = None
    prompt_version: str | None = None
    pipeline_version: str | None = None
    rubric_version: str = POLICY_VERSION
    model_version: str = "mock-v1"


class WritingEvidence(Wire):
    submission_id: str
    content_score: int = Field(ge=0, le=2, strict=True)
    usage_score: int = Field(ge=0, le=2, strict=True)
    validity: Validity = Validity.unassisted
    evidence: list[Span] = Field(default_factory=list)
    feedback: str
    suggested_improvement: str | None = None
    error_categories: list[str] = Field(default_factory=list)
    prompt_version: str = "assessment-v1"
    pipeline_version: str | None = None
    rubric_version: str = POLICY_VERSION
    model_version: str


class ConversationCreate(Wire):
    mode: Literal["guided", "free"]
    cycle_id: str | None = None
    sense_id: str | None = None
    correction_intensity: Literal["none", "low", "normal", "high"] = "normal"
    duration_seconds: int = Field(default=480, ge=30, le=1800)


class TurnSubmit(Wire):
    expected_revision: int
    opportunity_id: str
    text: str = Field(max_length=4000)
    audio_key: str | None = None


class WritingCreate(Wire):
    cycle_id: str
    text: str = Field(min_length=1, max_length=10000)
    revision_of: str | None = None


class QueueAdd(Wire):
    lexeme_id: str | None = None
    sense_id: str | None = None
    asset_id: str
    span: Span


class SyncOperation(Wire):
    id: str
    device_id: str
    kind: str
    resource_id: str | None = None
    expected_revision: int | None = None
    payload: dict
    client_time: datetime

    @model_validator(mode="after")
    def aware_time(self):
        if self.client_time.tzinfo is None or self.client_time.utcoffset() is None:
            raise ValueError("explicit UTC offset required")
        return self


class SyncRequest(Wire):
    operations: list[SyncOperation] = Field(max_length=100)
    cursor: str | None = None


class Error(Wire):
    code: str
    message: str
    retryable: bool = False
    correlation_id: str


class Job(Wire):
    id: str
    state: Literal["queued", "running", "pending", "completed", "failed", "cancelled"]
    attempts: int = 0
    result_id: str | None = None
    error_code: str | None = None
