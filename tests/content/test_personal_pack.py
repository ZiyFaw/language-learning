import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.content import build_dev_starter as starter
from scripts.content import build_personal_pack as personal


def test_personal_pack_is_the_current_bundled_projection():
    source_path = personal.DEFAULT_SOURCE / "catalog.json"
    source = json.loads(source_path.read_bytes())
    packed = personal.build_catalog(personal.DEFAULT_SOURCE)
    rendered = personal.render_catalog(packed)
    assert rendered == (personal.DEFAULT_OUTPUT / "catalog.json").read_bytes()
    assert len(rendered) < source_path.stat().st_size // 8
    assert set(packed) == {"schema_version", "source_commit", "notice", "entries"}
    assert packed["source_commit"] == starter.SOURCE_COMMIT
    assert (
        (personal.DEFAULT_OUTPUT / "NOTICE.md")
        .read_bytes()
        .endswith((personal.DEFAULT_SOURCE / "NOTICE.md").read_bytes())
    )

    originals = {entry["id"]: entry for entry in source["entries"]}
    assert [entry["id"] for entry in packed["entries"]] == list(originals)
    for entry in packed["entries"]:
        original = originals[entry["id"]]
        assert set(entry) == set(personal.ENTRY_FIELDS) | set(starter.MODULES)
        assert all(entry[field] == original[field] for field in personal.ENTRY_FIELDS)
        for skill in starter.MODULES:
            module = dict(entry[skill])
            checksum = module.pop("content_sha256")
            assert checksum == starter.digest(personal.canonical_json(module))
            assert set(module) == set(personal.MODULE_FIELDS) | {"payload"} | (
                set(personal.AUDIO_FIELDS) if skill == "listening" else set()
            )
            raw_payload = original[skill]["payload"]
            payload = module["payload"]
            if skill in {"listening", "reading"}:
                (question,) = payload["questions"]
                assert set(question) == {"id", "prompt", "options", "answer", "explanation"}
                assert question["answer"] == raw_payload["questions"][0]["answer"]
                assert question["explanation"] == raw_payload["questions"][0]["explanation"]
            if skill == "speaking":
                assert payload["example_response"] == raw_payload["example_response"]
            if skill == "writing":
                for field in ("reference_response", "content_guidance", "usage_guidance"):
                    assert payload[field] == raw_payload[field]


@pytest.fixture
def source_copy(tmp_path):
    return shutil.copytree(personal.DEFAULT_SOURCE, tmp_path / "source")


@pytest.mark.parametrize(
    ("field", "value", "message"),
    (
        ("audio_file", "../outside.mp3", "Invalid audio path"),
        ("audio_sha256", "0" * 64, "Checksum mismatch"),
        ("audio_script_sha256", "0" * 64, "Audio script checksum mismatch"),
        ("answer", "absent-option", "Answer must match an option"),
        ("quarantined", False, "Quarantine or review label drift"),
        ("review_status", "human_approved", "Quarantine or review label drift"),
    ),
)
def test_rejects_drift_in_source_catalog(source_copy, field, value, message):
    path = source_copy / "catalog.json"
    catalog = json.loads(path.read_bytes())
    entry = next(entry for entry in catalog["entries"] if entry["id"] == "e000606")
    if field == "answer":
        entry["listening"]["payload"]["questions"][0][field] = value
    elif field in entry["listening"]:
        entry["listening"][field] = value
    else:
        entry[field] = value
    path.write_text(json.dumps(catalog), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        personal.build_catalog(source_copy)


def test_rejects_audio_symlink_outside_source(source_copy):
    audio = source_copy / "audio" / "e000601.mp3"
    outside = audio.rename(source_copy.parent / "outside.mp3")
    audio.symlink_to(outside)
    with pytest.raises(ValueError, match="Audio path escapes source"):
        personal.build_catalog(source_copy)


def test_check_detects_a_stale_pack_without_rewriting_it(tmp_path):
    script = Path(personal.__file__)
    output = tmp_path / "PersonalStarter"
    command = [sys.executable, str(script), "--output", str(output)]
    subprocess.run(command, check=True, capture_output=True)
    subprocess.run(command + ["--check"], check=True, capture_output=True)

    path = output / "catalog.json"
    catalog = json.loads(path.read_bytes())
    catalog["entries"][0]["reading"]["content_sha256"] = "0" * 64
    stale = personal.render_catalog(catalog)
    path.write_bytes(stale)
    result = subprocess.run(command + ["--check"], capture_output=True)
    assert result.returncode == 1
    assert b"Stale personal pack" in result.stderr
    assert path.read_bytes() == stale
