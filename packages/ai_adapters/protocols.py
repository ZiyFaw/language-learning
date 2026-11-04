"""Capability interfaces permit replacing one AI capability independently."""

from typing import Protocol
from packages.contracts import SpeakingEvidence, WritingEvidence
from .types import Recognition, TutorTurn, FreeFeedback


class RecognitionProvider(Protocol):
    async def recognize(
        self, audio: bytes, mime: str = "audio/mp4", *, duration_seconds: float = 0
    ) -> Recognition: ...


class SynthesisProvider(Protocol):
    async def synthesize(self, text: str) -> bytes: ...


class TutorProvider(Protocol):
    async def tutor(self, context: dict, previous_turns: list[dict]) -> TutorTurn: ...
    async def free_feedback(self, text: str, context: dict) -> FreeFeedback: ...


class AssessmentProvider(Protocol):
    async def assess_writing(
        self, submission_id: str, text: str, sense_id: str, prompt: str = "", *, sense_description: str = ""
    ) -> WritingEvidence: ...
    async def assess_speaking(
        self,
        opportunity_id: str,
        text: str,
        sense_id: str,
        assisted: bool = False,
        *,
        sense_description: str = "",
        prompt: str = "",
        supplied_corrections: list[str] | None = None,
    ) -> SpeakingEvidence: ...
