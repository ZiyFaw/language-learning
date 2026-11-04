"""Provider-only contracts. None of these objects authorizes progress changes."""

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, SecretStr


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
    text_model: str = "gpt-4.1-mini"
    recognition_model: str = "gpt-4o-mini-transcribe"
    speech_model: str = "gpt-4o-mini-tts"
    voice: str = "alloy"
    timeout_seconds: float = Field(default=20, gt=0, le=120)
    max_tokens: int = Field(default=1200, gt=0, le=4096)
    max_audio_bytes: int = Field(default=8_000_000, gt=0, le=25_000_000)
    max_audio_seconds: int = Field(default=120, gt=0, le=480)
    disabled: bool = False
    # Structural test outcomes; never a linguistic evaluator.
    mock_outcomes: tuple[str, ...] = ("correct",)
    mock_writing_scores: tuple[int, int] = (2, 2)


class Recognition(BaseModel):
    text: str
    usable: bool
    uncertainty_reason: str | None = None
    model_version: str


class TutorTurn(BaseModel):
    text: str
    opportunity_id: str | None = None
    glosses: dict[str, str] = Field(default_factory=dict)
    model_version: str


class Usage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0
    audio_seconds: float = 0
    # Operational counts only. No learner content.
    at: datetime | None = None
