"""Reproduce the pinned development starter catalog and optional synthetic MP3s.

Normal use: python scripts/content/build_dev_starter.py --check (offline).
Regeneration requires the source files from the pinned commit, gTTS==2.5.4,
network access and ffmpeg/ffprobe. No runtime application dependency on gTTS.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess
import time


SOURCE_COMMIT = "31a84a9921247ea58f27949a4751641fb0e10402"
SOURCE_PATH = "content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80"
MANIFEST_SHA256 = "512a9c0a03197a805ad8c0f8af3eaa81072844b4112da1f7af5288ca129a0e04"
FORMS_SHA256 = "6fcbaa2c2c34c2e781498e3e796657745786daff7771ed1c7bcb3323ce778714"
MODULES = ("introduction", "listening", "reading", "speaking", "writing")
ENTRY_IDS = {f"e{number:06d}" for number in range(601, 651)}
QUARANTINED = {"e000606", "e000607", "e000618"}
PENDING_REVIEW = {"e000617", "e000625", "e000628", "e000637", "e000641", "e000647", "e000650"}
DEFAULT_OUTPUT = Path(__file__).resolve().parents[2] / "content" / "dev_starter"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checked_bytes(path, expected):
    data = path.read_bytes()
    require(digest(data) == expected, f"Checksum mismatch: {path}")
    return data


def import_entries(source_root):
    root = source_root / SOURCE_PATH
    delivery = root / "v2" / "delivery-final-050"
    manifest = json.loads(checked_bytes(delivery / "delivery.json", MANIFEST_SHA256))
    forms = {
        row["entry_id"]: row["form"]
        for row in csv.DictReader(
            checked_bytes(root / "entries.tsv", FORMS_SHA256).decode().splitlines(), delimiter="\t"
        )
    }
    require(
        set(manifest["files"]) == {f"bundles/{entry_id}.json" for entry_id in ENTRY_IDS},
        "Pinned delivery must contain exactly the expected 50 bundles",
    )
    entries = []
    for entry_id in sorted(ENTRY_IDS):
        name = f"bundles/{entry_id}.json"
        bundle = json.loads(checked_bytes(delivery / name, manifest["files"][name]))
        objective = bundle["objective"]
        require(objective["entry_id"] == entry_id, "Objective identity mismatch")
        require(len(bundle["assets"]) == 5, f"Expected five records: {entry_id}")
        assets = {asset["type"]: asset for asset in bundle["assets"]}
        require(set(assets) == set(MODULES), f"Missing module: {entry_id}")
        entry = {
            "id": entry_id,
            "form": forms[entry_id],
            "pinyin": objective["pronunciation"]["pinyin_numbered"],
            "meaning": objective["meaning_en"],
            "sense_id": objective["sense"]["id"],
            "review_status": (
                "quarantined"
                if entry_id in QUARANTINED
                else "pending_independent_review"
                if entry_id in PENDING_REVIEW
                else "bounded_model_audit_passed"
            ),
            "quarantined": entry_id in QUARANTINED,
            "source_bundle_sha256": manifest["files"][name],
            "objective": objective,
        }
        for module, asset in assets.items():
            require(asset["entry_id"] == entry_id, "Asset entry identity mismatch")
            require(asset["sense_id"] == entry["sense_id"], "Asset sense identity mismatch")
            # Retain every authored field, including hidden reference material and provenance.
            entry[module] = asset | {"family_id": asset["content_family_id"]}
        entries.append(entry)
    return entries


def audio_metadata(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    duration = float(json.loads(result.stdout)["format"]["duration"])
    require(0 < duration < 120, f"Invalid audio duration: {path}")
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"], check=True)
    return round(duration, 3)


def generate_audio(entry, output):
    from gtts import gTTS

    require(importlib.metadata.version("gTTS") == "2.5.4", "Use pinned gTTS==2.5.4")
    path = output / "audio" / f"{entry['id']}.mp3"
    path.parent.mkdir(parents=True, exist_ok=True)
    script = entry["listening"]["text"]
    temporary = path.with_suffix(".tmp.mp3")
    for attempt in range(3):
        try:
            gTTS(text=script, lang="zh-CN", timeout=(10, 30)).save(str(temporary))
            duration = audio_metadata(temporary)
            temporary.replace(path)
            break
        except Exception:
            temporary.unlink(missing_ok=True)
            if attempt == 2:
                raise
            time.sleep(attempt + 1)
    entry["listening"].update(
        audio_file=f"audio/{entry['id']}.mp3",
        audio_sha256=digest(path.read_bytes()),
        audio_script_sha256=digest(script.encode()),
        audio_source="gTTS 2.5.4; zh-CN; unreviewed synthetic preview",
        audio_duration_seconds=duration,
    )
    print(f"Generated {entry['id']}: {duration}s", flush=True)
    return entry


def check(output):
    catalog = json.loads((output / "catalog.json").read_text(encoding="utf-8"))
    require(catalog["schema_version"] == 1, "Unsupported starter schema")
    require(catalog["source_commit"] == SOURCE_COMMIT, "Unexpected source commit")
    require(catalog["manifest_sha256"] == MANIFEST_SHA256, "Unexpected source manifest")
    entries = catalog["entries"]
    require(
        len(entries) == 50 and {entry["id"] for entry in entries} == ENTRY_IDS,
        "Starter catalog must contain exactly e000601 through e000650",
    )
    require(
        {entry["id"] for entry in entries if entry["quarantined"]} == QUARANTINED,
        "Quarantine labels differ from the pinned delivery",
    )
    for entry in entries:
        for module in MODULES:
            asset = entry[module]
            require(asset["type"] == module and asset["entry_id"] == entry["id"], "Wrong module identity")
            require(asset["status"]["publication"] == "draft", "Starter assets must remain draft")
            require(asset["family_id"] == asset["content_family_id"], "Family alias mismatch")
        for module in ("listening", "reading"):
            questions = entry[module]["payload"]["questions"]
            require(len(questions) == 1, "Starter receptive module must contain one question")
            require(
                questions[0]["answer"] in {option["id"] for option in questions[0]["options"]},
                "Answer must match an option",
            )
        listening = entry["listening"]
        require(listening["audio_file"] == f"audio/{entry['id']}.mp3", "Invalid audio path")
        audio = checked_bytes(output / listening["audio_file"], listening["audio_sha256"])
        require(len(audio) > 1000, "Empty or truncated audio")
        require(digest(listening["text"].encode()) == listening["audio_script_sha256"], "Audio script drift")
    print("Verified 50 entries, 250 draft records, 50 MP3 checksums and 3 quarantine labels.")
    return catalog


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--source-root", type=Path)
    parser.add_argument("--generate-audio", action="store_true")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if args.check:
        require(not args.source_root and not args.generate_audio, "--check is offline and read-only")
        check(args.output)
        return
    require(args.source_root is not None, "Provide --source-root for the pinned source snapshot")
    entries = import_entries(args.source_root)
    args.output.mkdir(parents=True, exist_ok=True)
    if args.generate_audio:
        with ThreadPoolExecutor(max_workers=2) as pool:
            entries = list(pool.map(lambda entry: generate_audio(entry, args.output), entries))
    else:
        previous = {entry["id"]: entry for entry in check(args.output)["entries"]}
        for entry in entries:
            old = previous[entry["id"]]["listening"]
            require(
                digest(entry["listening"]["text"].encode()) == old["audio_script_sha256"],
                "Changed script requires --generate-audio",
            )
            entry["listening"].update({key: value for key, value in old.items() if key.startswith("audio_")})
    catalog = {
        "schema_version": 1,
        "source_commit": SOURCE_COMMIT,
        "source_pr": "https://github.com/ZiyFaw/language-learning/pull/68",
        "manifest_sha256": MANIFEST_SHA256,
        "mode": "development_rehearsal_only",
        "human_approved": False,
        "mastery_evidence": False,
        "entries": entries,
    }
    (args.output / "catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    check(args.output)


if __name__ == "__main__":
    main()
