"""Explicit development rehearsal of staged content, separate from formal learning evidence.

These stateless routes never create cycles, assessments, progress, or provider jobs.
The caller supplies the application's normal authenticated/tombstone-aware reader.
"""

import copy
import hashlib
import json
from pathlib import Path
from typing import Literal

from fastapi import HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field


CONTENT_ROOT = Path(__file__).resolve().parents[3] / "content" / "dev_starter"
NOTICE = "Draft starter rehearsal. Synthetic audio and self-review do not award mastery."
METADATA = ("id", "form", "pinyin", "meaning", "sense_id", "review_status", "quarantined")


class StarterCheck(BaseModel):
    model_config = ConfigDict(extra="forbid")
    skill: Literal["listening", "reading", "speaking", "writing"]
    module_id: str | None = Field(default=None, min_length=1, max_length=100)
    expected_revision: int | None = Field(default=None, ge=1, strict=True)
    content_sha256: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    answer: int | None = Field(default=None, ge=0, strict=True)
    text: str = Field(default="", max_length=8000)
    recorded: bool = False


def load_catalog(root: Path) -> dict:
    catalog = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
    if catalog.get("schema_version") != 1 or not catalog.get("source_commit"):
        raise ValueError("Unsupported starter catalog")
    entries = catalog["entries"]
    if len({entry["id"] for entry in entries}) != len(entries):
        raise ValueError("Duplicate starter entry")
    for entry in entries:
        entry_id = entry["id"]
        if len(entry_id) != 7 or not entry_id.startswith("e") or not entry_id[1:].isdigit():
            raise ValueError("Invalid starter identity")
        for skill in ("listening", "reading"):
            questions = entry[skill]["payload"]["questions"]
            if len(questions) != 1:
                raise ValueError("Starter rehearsal requires one question")
            question = questions[0]
            option_ids = [option["id"] for option in question["options"]]
            if len(option_ids) < 2 or len(set(option_ids)) != len(option_ids):
                raise ValueError("Invalid starter options")
            if question["answer"] not in option_ids:
                raise ValueError("Invalid starter answer")
        listening = entry["listening"]
        if listening["audio_file"] != f"audio/{entry_id}.mp3":
            raise ValueError("Invalid starter audio path")
        audio = (root / listening["audio_file"]).read_bytes()
        if not audio or hashlib.sha256(audio).hexdigest() != listening["audio_sha256"]:
            raise ValueError("Starter audio checksum mismatch")
        if hashlib.sha256(listening["text"].encode()).hexdigest() != listening["audio_script_sha256"]:
            raise ValueError("Starter audio belongs to a different script")
    return catalog


def metadata(entry: dict) -> dict:
    return {key: copy.deepcopy(entry[key]) for key in METADATA}


def module_digest(module: dict) -> str:
    """Bind displayed prompts and concealed grading material to one snapshot."""
    encoded = json.dumps(module, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def learner_entry(entry: dict) -> dict:
    """Allowlist learner prompts, so new source annotations cannot leak answer material."""
    result = metadata(entry) | {"notice": NOTICE, "mastery_credit": False}
    for skill in ("introduction", "listening", "reading", "speaking", "writing"):
        source = entry[skill]
        module = {key: copy.deepcopy(source[key]) for key in ("id", "revision", "family_id", "instructions")}
        module["content_sha256"] = module_digest(source)
        payload = source["payload"]
        if skill == "introduction":
            module["text"] = source["text"]
            fields = (
                "example",
                "explanation_en",
                "meaning_zh",
                "pronunciation_notes",
                "scenario",
                "usage_notes",
            )
            module["payload"] = {key: copy.deepcopy(payload[key]) for key in fields if key in payload}
        elif skill in {"listening", "reading"}:
            module["payload"] = {
                "scenario": copy.deepcopy(payload.get("scenario", {})),
                "questions": [
                    {
                        "id": question["id"],
                        "prompt": copy.deepcopy(question["prompt"]),
                        "options": [
                            {key: copy.deepcopy(option[key]) for key in ("id", "text")}
                            for option in question["options"]
                        ],
                    }
                    for question in payload["questions"]
                ],
            }
            if skill == "reading":
                module["text"] = source["text"]
            else:
                module["audio_path"] = f"/v1/dev/starter/{entry['id']}/audio"
                module["audio_sha256"] = source["audio_sha256"]
        else:
            fields = (
                ("scenario", "goal", "opening")
                if skill == "speaking"
                else ("task", "expectations", "target_construction")
            )
            module["payload"] = {key: copy.deepcopy(payload[key]) for key in fields if key in payload}
        result[skill] = module
    return result


def check_response(entry: dict, body: StarterCheck) -> dict:
    module = entry[body.skill]
    # Older clients omit all three fields. Once a client sends any version
    # information, require the complete identity of the displayed module.
    if body.model_fields_set & {"module_id", "expected_revision", "content_sha256"} and (
        body.module_id != module["id"]
        or body.expected_revision != module["revision"]
        or body.content_sha256 != module_digest(module)
    ):
        raise HTTPException(409, "starter_module_revision_conflict")
    payload = module["payload"]
    result = {"skill": body.skill, "notice": NOTICE, "mastery_credit": False}
    if body.skill in {"listening", "reading"}:
        question = payload["questions"][0]
        if body.answer is None or body.answer >= len(question["options"]):
            raise HTTPException(422, "starter_answer_out_of_range")
        answer = next(i for i, option in enumerate(question["options"]) if option["id"] == question["answer"])
        return result | {
            "correct": body.answer == answer,
            "answer": answer,
            "explanation": copy.deepcopy(question["explanation"]),
            "transcript": module["text"],
        }
    if not body.text.strip() and not (body.skill == "speaking" and body.recorded):
        raise HTTPException(422, "starter_response_required")
    # The recording stays on the device. No speech recognition or AI grading is claimed.
    return result | {"assessment": "self_review", "reference": copy.deepcopy(payload)}


def register_dev_starter(app, reader, settings, *, content_root: Path | None = None):
    if not settings.dev_starter_content:
        return
    root = content_root or CONTENT_ROOT
    catalog = load_catalog(root)
    entries = {entry["id"]: entry for entry in catalog["entries"]}

    def entry_for(entry_id: str) -> dict:
        if entry_id not in entries:
            raise HTTPException(404, "starter_entry_not_found")
        return entries[entry_id]

    @app.get("/v1/dev/starter", include_in_schema=False)
    def starter_list(request: Request):
        reader(request)
        return {
            "schema_version": 1,
            "source_commit": catalog["source_commit"],
            "notice": NOTICE,
            "entries": [metadata(entry) for entry in entries.values()],
        }

    @app.get("/v1/dev/starter/{entry_id}", include_in_schema=False)
    def starter_detail(entry_id: str, request: Request):
        reader(request)
        return learner_entry(entry_for(entry_id))

    @app.get("/v1/dev/starter/{entry_id}/audio", include_in_schema=False)
    def starter_audio(entry_id: str, request: Request):
        reader(request)
        listening = entry_for(entry_id)["listening"]
        audio = (root / listening["audio_file"]).read_bytes()
        if hashlib.sha256(audio).hexdigest() != listening["audio_sha256"]:
            raise HTTPException(503, "starter_audio_unavailable")
        return Response(
            audio,
            media_type="audio/mpeg",
            headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"},
        )

    @app.post("/v1/dev/starter/{entry_id}/check", include_in_schema=False)
    def starter_check(entry_id: str, body: StarterCheck, request: Request):
        reader(request)
        return check_response(entry_for(entry_id), body)
