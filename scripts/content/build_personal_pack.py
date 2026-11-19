"""Project the pinned starter catalog into the offline iOS resource folder.

Run this script to regenerate the bundle, or pass --check to verify it without
writing files. Both commands use the checked-in source catalog and MP3s offline.
Audio paths are relative to the application bundle. Each content_sha256 hashes
the module before that field is added using canonical_json. Answers and sample
responses are included for local self-review and shown after submission.
"""

import argparse
import json
from pathlib import Path

if __package__:
    from . import build_dev_starter as starter
else:
    import build_dev_starter as starter


DEFAULT_SOURCE = starter.DEFAULT_OUTPUT
DEFAULT_OUTPUT = Path(__file__).resolve().parents[2] / "apps" / "ios" / "Resources" / "PersonalStarter"
NOTICE = (
    "Draft starter practice with synthetic Mandarin audio, for self-review only. "
    "Qualified human review is pending."
)
ATTRIBUTION_INTRO = (
    b"This offline pack includes learner-facing material and synthetic MP3s from the\n"
    b"development starter catalog. The source catalog retains the original provenance\n"
    b"and review records. Attribution for that catalog follows.\n\n"
)
ENTRY_FIELDS = ("id", "form", "pinyin", "meaning", "sense_id", "review_status", "quarantined")
MODULE_FIELDS = ("id", "revision", "family_id", "instructions", "text")
AUDIO_FIELDS = ("audio_file", "audio_sha256", "audio_script_sha256")
PAYLOAD_FIELDS = {
    "introduction": ("example", "explanation_en", "meaning_zh", "pronunciation_notes", "usage_notes"),
    "listening": ("scenario", "pinyin", "translation_en"),
    "reading": ("scenario", "pinyin", "translation_en"),
    "speaking": ("scenario", "goal", "opening", "example_response", "common_mistakes"),
    "writing": (
        "task",
        "expectations",
        "target_construction",
        "reference_response",
        "reference_explanation",
        "content_guidance",
        "usage_guidance",
        "acceptable_variation",
        "common_failures",
    ),
}
OPTIONAL_PAYLOAD_FIELDS = {
    "introduction": ("scenario",),
    "speaking": (
        "correction_explanation_en",
        "correction_note_en",
        "error_explanation_en",
        "mistake_explanation_en",
    ),
    "writing": (
        "reference_details",
        "reference_pinyin",
        "reference_response_bilingual",
        "reference_translation",
        "reference_translation_en",
    ),
}


def canonical_json(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def bilingual(value: dict, label: str) -> dict:
    starter.require(
        isinstance(value, dict)
        and all(isinstance(value.get(locale), str) and value[locale].strip() for locale in ("en", "zh")),
        f"Invalid bilingual text for {label}",
    )
    return {locale: value[locale] for locale in ("en", "zh")}


def project_questions(questions: list, label: str) -> list:
    starter.require(isinstance(questions, list) and len(questions) == 1, f"Expected one question for {label}")
    question = questions[0]
    starter.require(
        isinstance(question["id"], str) and question["id"].strip(), f"Invalid question ID for {label}"
    )
    options = question["options"]
    starter.require(isinstance(options, list) and len(options) >= 2, f"Too few options for {label}")
    option_ids = [option["id"] for option in options]
    starter.require(
        all(isinstance(option_id, str) and option_id.strip() for option_id in option_ids)
        and len(set(option_ids)) == len(option_ids),
        f"Invalid option IDs for {label}",
    )
    starter.require(question["answer"] in option_ids, f"Answer must match an option for {label}")
    return [
        {
            "id": question["id"],
            "prompt": bilingual(question["prompt"], f"{label} prompt"),
            "options": [
                {"id": option["id"], "text": bilingual(option["text"], f"{label} option")}
                for option in options
            ],
            "answer": question["answer"],
            "explanation": bilingual(question["explanation"], f"{label} explanation"),
        }
    ]


def project_module(entry: dict, skill: str, source: Path) -> dict:
    asset = entry[skill]
    entry_id = entry["id"]
    label = f"{entry_id} {skill}"
    starter.require(
        asset["type"] == skill
        and asset["entry_id"] == entry_id
        and asset["sense_id"] == entry["sense_id"]
        and asset["family_id"] == asset["content_family_id"],
        f"Invalid module identity for {label}",
    )
    starter.require(asset["status"]["publication"] == "draft", f"Expected draft content for {label}")
    starter.require(
        type(asset["revision"]) is int and asset["revision"] > 0,
        f"Invalid revision for {label}",
    )
    starter.require(
        all(isinstance(asset[key], str) and asset[key].strip() for key in ("id", "family_id", "text")),
        f"Missing module identity or text for {label}",
    )

    module = {key: asset[key] for key in MODULE_FIELDS}
    module["instructions"] = bilingual(asset["instructions"], f"{label} instructions")
    payload = asset["payload"]
    module_payload = {key: payload[key] for key in PAYLOAD_FIELDS[skill]}
    module_payload.update(
        {key: payload[key] for key in OPTIONAL_PAYLOAD_FIELDS.get(skill, ()) if key in payload}
    )
    if skill in {"listening", "reading"}:
        module_payload["questions"] = project_questions(payload["questions"], label)
    module["payload"] = module_payload

    if skill == "listening":
        relative_path = asset["audio_file"]
        starter.require(relative_path == f"audio/{entry_id}.mp3", f"Invalid audio path for {label}")
        audio_path = (source / relative_path).resolve()
        starter.require(audio_path.is_relative_to(source / "audio"), f"Audio path escapes source for {label}")
        audio = starter.checked_bytes(audio_path, asset["audio_sha256"])
        starter.require(len(audio) > 1000, f"Empty or truncated audio for {label}")
        starter.require(
            starter.digest(asset["text"].encode("utf-8")) == asset["audio_script_sha256"],
            f"Audio script checksum mismatch for {label}",
        )
        module.update({key: asset[key] for key in AUDIO_FIELDS})

    module["content_sha256"] = starter.digest(canonical_json(module))
    return module


def build_catalog(source: Path) -> dict:
    source = source.resolve()
    catalog = json.loads((source / "catalog.json").read_text(encoding="utf-8"))
    starter.require(
        catalog["schema_version"] == 1
        and catalog["source_commit"] == starter.SOURCE_COMMIT
        and catalog["manifest_sha256"] == starter.MANIFEST_SHA256
        and catalog["mode"] == "development_rehearsal_only"
        and catalog["human_approved"] is False
        and catalog["mastery_evidence"] is False,
        "Expected the pinned development starter catalog",
    )
    entries = catalog["entries"]
    starter.require(
        len(entries) == len(starter.ENTRY_IDS) and {entry["id"] for entry in entries} == starter.ENTRY_IDS,
        "Expected the 50 pinned starter entries",
    )
    projected_entries = []
    module_ids = set()
    for entry in entries:
        entry_id = entry["id"]
        quarantined = entry_id in starter.QUARANTINED
        review_status = "bounded_model_audit_passed"
        if quarantined:
            review_status = "quarantined"
        elif entry_id in starter.PENDING_REVIEW:
            review_status = "pending_independent_review"
        starter.require(
            entry["quarantined"] is quarantined and entry["review_status"] == review_status,
            f"Quarantine or review label drift for {entry_id}",
        )
        projected = {key: entry[key] for key in ENTRY_FIELDS}
        for skill in starter.MODULES:
            module = project_module(entry, skill, source)
            starter.require(module["id"] not in module_ids, f"Duplicate module ID {module['id']}")
            module_ids.add(module["id"])
            projected[skill] = module
        projected_entries.append(projected)

    return {
        "schema_version": 1,
        "source_commit": catalog["source_commit"],
        "notice": NOTICE,
        "entries": projected_entries,
    }


def render_catalog(catalog: dict) -> bytes:
    """Keep each entry on one line for compact output with entry-level diffs."""
    header = canonical_json({key: value for key, value in catalog.items() if key != "entries"})[:-1]
    entries = b",\n".join(b"  " + canonical_json(entry) for entry in catalog["entries"])
    return header + b',"entries":[\n' + entries + b"\n]}\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    try:
        starter.require(args.source.resolve() != args.output.resolve(), "Source and output must differ")
        files = {
            "catalog.json": render_catalog(build_catalog(args.source)),
            "NOTICE.md": ATTRIBUTION_INTRO + (args.source / "NOTICE.md").read_bytes(),
        }
        if args.check:
            for name, expected in files.items():
                path = args.output / name
                starter.require(
                    path.is_file() and path.read_bytes() == expected, f"Stale personal pack: {path}"
                )
            print(
                "Verified personal pack, 50 entries, 250 module hashes, 50 MP3 checksums and source labels."
            )
        else:
            args.output.mkdir(parents=True, exist_ok=True)
            for name, content in files.items():
                (args.output / name).write_bytes(content)
            print(f"Wrote 50 starter entries and attribution to {args.output}")
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.exit(1, f"Personal pack verification failed: {error}\n")


if __name__ == "__main__":
    main()
