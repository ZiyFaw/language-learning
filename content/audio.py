"""Generate an immutable audio-bearing draft. Synthesis never approves audio quality."""

from hashlib import sha256
from typing import Protocol, Callable
from packages.contracts import Asset, Skill
from content.validation import asset_checksum


class SpeechProvider(Protocol):
    async def synthesize(self, text: str) -> bytes: ...


class ObjectSink(Protocol):
    def put(self, key: str, data: bytes, content_type: str) -> str: ...


async def produce_audio_draft(
    asset: Asset,
    *,
    new_asset_id: str,
    new_version: int,
    provider: SpeechProvider,
    storage: ObjectSink,
    voice: str,
    model_version: str,
    inspect: Callable[[bytes, str], float] | None = None,
) -> Asset:
    if asset.skill != Skill.listening or asset.status == "withdrawn":
        raise ValueError("audio production requires an active listening candidate")
    if new_asset_id == asset.id or new_version <= asset.version:
        raise ValueError("audio production creates a distinct immutable asset version")
    if not new_asset_id or len(new_asset_id) > 100 or not all(c.isalnum() or c in "-_" for c in new_asset_id):
        raise ValueError("safe new asset identifier required")
    if not voice or not model_version:
        raise ValueError("pinned speaker and synthesis model required")
    if not asset.text or len(asset.text) > 3000:
        raise ValueError("text outside synthesis bounds")
    if inspect is None:
        from services.api.app.media import inspect_audio

        inspect = inspect_audio
    data = await provider.synthesize(asset.text)
    if not data or len(data) > 10 * 1024 * 1024:
        raise ValueError("synthesis output outside media bounds")
    duration = inspect(data, "audio/mpeg")
    if not 0 < duration <= 120:
        raise ValueError("content audio exceeds bounded duration")
    digest = sha256(data).hexdigest()
    key = f"content/{new_asset_id}/v{new_version}/{digest}.mp3"
    stored_digest = storage.put(key, data, "audio/mpeg")
    if stored_digest != digest:
        raise ValueError("stored audio checksum mismatch")
    draft = asset.model_copy(
        deep=True,
        update={
            "id": new_asset_id,
            "version": new_version,
            "status": "draft",
            "audio_key": key,
            "provenance": {
                **asset.provenance,
                "source_lineage": f"{asset.id}:v{asset.version}",
                "audio_sha256": digest,
                "audio_bytes": str(len(data)),
                "audio_duration_seconds": str(duration),
                "audio_voice": voice,
                "audio_model_version": model_version,
                "audio_review": "pending-qualified-human",
                "alignment_review": "pending-qualified-human",
            },
        },
    )
    draft.checksum = asset_checksum(draft)
    return draft
