import asyncio
from hashlib import sha256
import pytest
from content.audio import produce_audio_draft
from content.demo import load_demo
from content.validation import asset_checksum


class Provider:
    def __init__(self):
        self.text = None

    async def synthesize(self, text):
        self.text = text
        return b"contract-test-audio-not-real-speech"


class Storage:
    def __init__(self):
        self.objects = {}

    def put(self, key, data, content_type):
        self.objects[key] = (data, content_type)
        return sha256(data).hexdigest()


def test_audio_production_makes_new_draft_never_approval():
    _, assets = load_demo()
    source = assets[0]
    provider, storage = Provider(), Storage()
    draft = asyncio.run(
        produce_audio_draft(
            source,
            new_asset_id="demo-listening-audio-v2",
            new_version=source.version + 1,
            provider=provider,
            storage=storage,
            voice="test-voice",
            model_version="test-model",
            inspect=lambda data, mime: 20,
        )
    )
    assert source.audio_key is None and source.version == 2
    assert draft.status == "draft" and draft.family_id == source.family_id
    assert draft.provenance["audio_review"] == "pending-qualified-human"
    assert draft.provenance["audio_duration_seconds"] == "20"
    assert draft.checksum == asset_checksum(draft)
    assert draft.audio_key.startswith(f"content/demo-listening-audio-v2/v{source.version + 1}/")
    assert storage.objects[draft.audio_key][1] == "audio/mpeg"
    assert provider.text == source.text


def test_audio_requires_distinct_version_and_rejects_invalid_duration():
    _, assets = load_demo()
    source = assets[0]
    with pytest.raises(ValueError):
        asyncio.run(
            produce_audio_draft(
                source,
                new_asset_id=source.id,
                new_version=1,
                provider=Provider(),
                storage=Storage(),
                voice="voice",
                model_version="model",
                inspect=lambda data, mime: 20,
            )
        )
    storage = Storage()
    with pytest.raises(ValueError):
        asyncio.run(
            produce_audio_draft(
                source,
                new_asset_id="new",
                new_version=source.version + 1,
                provider=Provider(),
                storage=storage,
                voice="voice",
                model_version="model",
                inspect=lambda data, mime: 121,
            )
        )
    assert storage.objects == {}
