import io
import wave
from hashlib import sha256
import pytest
from content.testing import load_structural_fixture, structural_tone_wav, SENSE_ID, AUDIO_KEY, NOTICE
from content.selection import eligible
from packages.contracts import Skill


def test_structural_media_requires_explicit_test_environment():
    for environment in ["development", "staging", "production"]:
        with pytest.raises(PermissionError):
            load_structural_fixture(environment=environment, enabled=True)
        with pytest.raises(PermissionError):
            structural_tone_wav(environment=environment, enabled=True)
    for flag in [False, "true", 1]:
        with pytest.raises(PermissionError):
            structural_tone_wav(environment="test", enabled=flag)


def test_structural_tone_is_deterministic_bounded_and_all_skills_are_isolated():
    audio = structural_tone_wav(environment="test", enabled=True)
    assert audio == structural_tone_wav(environment="test", enabled=True)
    with wave.open(io.BytesIO(audio), "rb") as wav:
        assert wav.getnchannels() == 1 and wav.getframerate() == 16000 and wav.getsampwidth() == 2
        assert wav.getnframes() / wav.getframerate() == 0.75
    entries, assets = load_structural_fixture(environment="test", enabled=True)
    assert entries[0].language == "x-structural"
    assert len(assets) == 12
    assert eligible(assets, SENSE_ID, list(Skill), allow_demo=True)
    assert not eligible(assets, SENSE_ID, list(Skill), allow_demo=False)
    assert all(a.demo and NOTICE in a.text for a in assets)
    assert all(a.provenance["audio_sha256"] == sha256(audio).hexdigest() for a in assets)
    assert all(a.audio_key == AUDIO_KEY for a in assets if a.skill == Skill.listening)
