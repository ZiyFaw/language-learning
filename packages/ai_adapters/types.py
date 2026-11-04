"""Provider-only contracts. None of these objects authorizes progress changes."""

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, SecretStr
from packages.contracts import Span


class ProviderError(RuntimeError):
    code = "provider_unavailable"
    retryable = True


class ProviderUnavailable(ProviderError):
    pass


class InvalidEvidence(ProviderError):
    code = "invalid_provider_evidence"


class ConversationConflict(ValueError):
    pass


class AIConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")
    environment: Literal["test", "development", "staging", "production"] = "development"
    provider: Literal["mock", "openai"] = "mock"
    api_key: SecretStr | None = None
    base_url: str = "https://api.openai.com/v1"
    text_model: str = "gpt-4.1-mini-2025-04-14"
    recognition_model: str = "gpt-4o-mini-transcribe"
    speech_model: str = "gpt-4o-mini-tts"
    voice: str = "alloy"
    timeout_seconds: float = Field(default=20, gt=0, le=120)
    max_tokens: int = Field(default=1200, gt=0, le=4096)
    max_audio_bytes: int = Field(default=8_000_000, gt=0, le=25_000_000)
    max_audio_seconds: int = Field(default=120, gt=0, le=480)
    disabled: bool = False
    # Structural test outcomes; never a linguistic evaluator.
    mock_outcomes: tuple[str, ...] = Field(default=("correct",), min_length=1)
    mock_writing_scores: tuple[int, int] = (2, 2)


class Recognition(BaseModel):
    text: str
    usable: bool
    uncertainty_reason: str | None = None
    model_version: str


class TutorTurn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=1, max_length=1500)
    opportunity_id: str | None = None
    glosses: dict[str, str] = Field(default_factory=dict, max_length=3)
    model_version: str


class PracticedSense(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sense_id: str = Field(min_length=1, max_length=200)
    evidence: Span


class FreeCorrection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    evidence: Span
    explanation: str = Field(min_length=1, max_length=500)
    suggestion: str = Field(min_length=1, max_length=500)
    severity: Literal["meaning", "style"]


class FreeFeedback(BaseModel):
    """Informal observations only: deliberately contains no score or validity rating."""

    model_config = ConfigDict(extra="forbid")
    practiced_senses: list[PracticedSense] = Field(default_factory=list, max_length=20)
    corrections: list[FreeCorrection] = Field(default_factory=list, max_length=3)
    model_version: str


class Usage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0
    audio_seconds: float = 0
    # Operational counts only. No learner content.
    at: datetime | None = None
