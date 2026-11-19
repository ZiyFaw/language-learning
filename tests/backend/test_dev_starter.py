"""Development starter playback/checks must never become formal learning evidence."""

import copy
import hashlib
import json

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from services.api.app.auth import Authenticator, Identity
from services.api.app.config import Settings
from services.api.app.dev_starter import learner_entry, load_catalog, register_dev_starter


@pytest.fixture
def starter_root(tmp_path):
    audio = b"fixture-audio-bytes"
    (tmp_path / "audio").mkdir()
    (tmp_path / "audio/e000601.mp3").write_bytes(audio)
    question = {
        "id": "q1",
        "prompt": {"en": "Who?", "zh": "谁？"},
        "options": [
            {"id": "A", "text": {"en": "Teacher", "zh": "老师"}},
            {"id": "B", "text": {"en": "Friend", "zh": "朋友"}, "editor_note": "secret-option-note"},
        ],
        "answer": "B",
        "evidence_quote": "secret-evidence",
        "explanation": {"en": "Contact the friend.", "zh": "联系朋友。"},
    }
    entry = {
        "id": "e000601",
        "form": "联系",
        "pinyin": "lian2 xi4",
        "meaning": "contact",
        "sense_id": "s000785",
        "review_status": "draft",
        "quarantined": False,
    }
    for skill in ("introduction", "listening", "reading", "speaking", "writing"):
        entry[skill] = {
            "id": f"a-{skill}",
            "revision": 1,
            "family_id": f"family-{skill}",
            "instructions": {"en": "Try it", "zh": "试试"},
            "text": f"secret-{skill}-text",
            "payload": {
                "questions": [copy.deepcopy(question)],
                "translation_en": "secret-translation",
                "pinyin": "secret-pinyin",
                "scenario": {"en": "Meet a friend"},
                "task": {"en": "Write a reason"},
                "goal": {"en": "Contact a friend"},
                "opening": {"en": "Tell me your plan"},
                "expectations": {"en": "Give a reason"},
                "example_response": {"zh": "secret-example"},
                "reference_response": "secret-reference",
                "common_mistakes": ["secret-correction"],
            },
        }
    entry["listening"].update(
        audio_file="audio/e000601.mp3",
        audio_sha256=hashlib.sha256(audio).hexdigest(),
        audio_script_sha256=hashlib.sha256(entry["listening"]["text"].encode()).hexdigest(),
    )
    (tmp_path / "catalog.json").write_text(
        json.dumps({"schema_version": 1, "source_commit": "pinned-source", "entries": [entry]}),
        encoding="utf-8",
    )
    return tmp_path


@pytest.fixture
def starter(starter_root):
    settings = Settings(environment="test", dev_starter_content=True)
    auth = Authenticator(settings)
    app = FastAPI()
    register_dev_starter(
        app,
        lambda request: auth.authenticate(request.headers.get("Authorization")),
        settings,
        content_root=starter_root,
    )
    with TestClient(app, headers={"Authorization": "Bearer dev:starter-test"}) as client:
        yield client


def test_starter_configuration_and_disabled_routes(starter_root, monkeypatch):
    for environment, demo in (("production", False), ("staging", False), ("development", False)):
        with pytest.raises(ValueError, match="Starter rehearsal"):
            Settings(environment=environment, demo_content=demo, dev_starter_content=True)
    monkeypatch.setenv("DEV_STARTER_CONTENT", "true")
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DEMO_CONTENT", "true")
    assert Settings.from_env().dev_starter_content
    app = FastAPI()
    register_dev_starter(app, lambda _: None, Settings(), content_root=starter_root / "missing")
    assert TestClient(app).get("/v1/dev/starter").status_code == 404


def test_every_route_requires_auth_and_is_outside_stable_openapi(starter):
    for method, path, body in (
        ("GET", "/v1/dev/starter", None),
        ("GET", "/v1/dev/starter/e000601", None),
        ("GET", "/v1/dev/starter/e000601/audio", None),
        ("POST", "/v1/dev/starter/e000601/check", {"skill": "reading", "answer": 1}),
    ):
        result = starter.request(method, path, json=body, headers={"Authorization": ""})
        assert result.status_code == 401
    assert not starter.get("/openapi.json").json()["paths"]


def test_prompts_hide_answers_transcripts_and_productive_samples(starter):
    entry = starter.get("/v1/dev/starter/e000601").json()
    assert entry["reading"]["text"] == "secret-reading-text"
    assert entry["introduction"]["text"] == "secret-introduction-text"
    for skill in ("introduction", "listening", "reading", "speaking", "writing"):
        module = entry[skill]
        serialized = json.dumps(module)
        for secret in (
            "secret-evidence",
            "secret-example",
            "secret-reference",
            "secret-correction",
            "secret-pinyin",
            "secret-translation",
            "secret-option-note",
        ):
            assert secret not in serialized
        if skill not in {"introduction", "reading"}:
            assert "text" not in module
        if skill in {"listening", "reading"}:
            assert "answer" not in module["payload"]["questions"][0]
    assert entry["listening"]["audio_path"] == "/v1/dev/starter/e000601/audio"


def test_single_question_checks_and_productive_reveal(starter):
    path = "/v1/dev/starter/e000601/check"
    for skill in ("listening", "reading"):
        wrong = starter.post(path, json={"skill": skill, "answer": 0}).json()
        right = starter.post(path, json={"skill": skill, "answer": 1}).json()
        assert not wrong["correct"] and right["correct"] and right["answer"] == 1
        assert right["transcript"] == f"secret-{skill}-text"
        assert right["mastery_credit"] is False
        for value in (None, -1, 2, True, "1"):
            assert starter.post(path, json={"skill": skill, "answer": value}).status_code == 422
    assert starter.post(path, json={"skill": "writing", "recorded": True}).status_code == 422
    assert starter.post(path, json={"skill": "speaking"}).status_code == 422
    for body in ({"skill": "speaking", "recorded": True}, {"skill": "writing", "text": "我的回答。"}):
        response = starter.post(path, json=body)
        assert response.status_code == 200
        assert response.json()["assessment"] == "self_review"
        assert response.json()["reference"]["reference_response"] == "secret-reference"
        assert response.json()["mastery_credit"] is False
    assert starter.post(path, json={"skill": "writing", "text": "x" * 8001}).status_code == 422


def test_checks_match_the_version_of_the_selected_module(starter):
    detail_path = "/v1/dev/starter/e000601"
    modules = starter.get(detail_path).json()
    check_path = f"{detail_path}/check"
    for skill, submission in (
        ("listening", {"answer": 1}),
        ("reading", {"answer": 1}),
        ("speaking", {"recorded": True}),
        ("writing", {"text": "我的回答。"}),
    ):
        module = modules[skill]
        version = {
            "module_id": module["id"],
            "expected_revision": module["revision"],
            "content_sha256": module["content_sha256"],
        }
        body = {"skill": skill} | submission
        assert starter.post(check_path, json=body | version).status_code == 200
        assert starter.post(check_path, json=body).status_code == 200

        # Check identity before rejecting the unfilled response or revealing any feedback.
        empty = {"skill": skill}
        for invalid in (
            version | {"expected_revision": module["revision"] + 1},
            version | {"content_sha256": "0" * 64},
            version | {"module_id": modules["introduction"]["id"]},
            version | {"content_sha256": modules["introduction"]["content_sha256"]},
            {"expected_revision": module["revision"]},
            {"module_id": None, "expected_revision": None, "content_sha256": None},
        ):
            result = starter.post(check_path, json=empty | invalid)
            assert result.status_code == 409
            assert result.json() == {"detail": "starter_module_revision_conflict"}


def test_content_hashes_bind_hidden_content_and_are_stable(starter, starter_root):
    entry = load_catalog(starter_root)["entries"][0]
    path = "/v1/dev/starter/e000601"
    before = starter.get(path).json()
    assert starter.get(path).json() == before
    reading = entry["reading"]
    canonical = json.dumps(reading, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    checksum = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    assert before["reading"]["content_sha256"] == checksum

    reading["payload"]["questions"][0]["answer"] = "A"
    after = learner_entry(entry)
    assert after["reading"]["content_sha256"] != checksum
    assert after["reading"]["revision"] == before["reading"]["revision"]
    assert after["reading"]["payload"] == before["reading"]["payload"]
    assert after["listening"] == before["listening"]

    # Exercise a fresh server with the changed answer key and unchanged revision.
    app = FastAPI()
    catalog_path = starter_root / "catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    catalog["entries"][0] = entry
    catalog_path.write_text(json.dumps(catalog), encoding="utf-8")
    register_dev_starter(
        app, lambda _: None, Settings(environment="test", dev_starter_content=True), content_root=starter_root
    )
    with TestClient(app) as updated:
        result = updated.post(
            f"{path}/check",
            json={
                "skill": "reading",
                "answer": 1,
                "module_id": reading["id"],
                "expected_revision": reading["revision"],
                "content_sha256": checksum,
            },
        )
    assert result.status_code == 409


def test_audio_checksums_and_paths(starter, starter_root):
    audio = starter.get("/v1/dev/starter/e000601/audio")
    assert audio.status_code == 200 and audio.content == b"fixture-audio-bytes"
    assert audio.headers["content-type"] == "audio/mpeg"
    assert starter.get("/v1/dev/starter/e000999/audio").status_code == 404
    (starter_root / "audio/e000601.mp3").write_bytes(b"changed")
    assert starter.get("/v1/dev/starter/e000601/audio").status_code == 503
    with pytest.raises(ValueError, match="checksum"):
        load_catalog(starter_root)
    catalog = json.loads((starter_root / "catalog.json").read_text())
    catalog["entries"][0]["listening"]["audio_file"] = "../../private.mp3"
    (starter_root / "catalog.json").write_text(json.dumps(catalog))
    with pytest.raises(ValueError, match="audio path"):
        load_catalog(starter_root)


def test_real_application_starter_preserves_progress_and_account_deletion(
    system_database, starter_root, monkeypatch
):
    from packages.ai_adapters.service import AIService
    from packages.ai_adapters.types import AIConfig
    from services.api.app import dev_starter
    from services.api.app.db import Account, AssessmentRow, AttemptRow, CycleRow, OperationRow, ProgressRow
    from services.api.app.main import create_app

    monkeypatch.setattr(dev_starter, "CONTENT_ROOT", starter_root)
    url, engine = system_database
    app = create_app(
        Settings(database_url=url, environment="test", dev_starter_content=True),
        engine=engine,
        ai=AIService(AIConfig(environment="test", provider="mock")),
    )
    actor = Identity("starter-acceptance", frozenset())
    tables = (CycleRow, AttemptRow, AssessmentRow, OperationRow, ProgressRow)
    with TestClient(app, headers={"Authorization": f"Bearer dev:{actor.subject}"}) as client:
        assert client.get("/v1/preferences").status_code == 200
        with app.state.sessions() as session:
            before = [session.scalar(select(func.count()).select_from(table)) for table in tables]
        assert client.get("/v1/dev/starter").status_code == 200
        for body in (
            {"skill": "listening", "answer": 1},
            {"skill": "reading", "answer": 1},
            {"skill": "speaking", "recorded": True},
            {"skill": "writing", "text": "因为方便。"},
        ):
            assert client.post("/v1/dev/starter/e000601/check", json=body).status_code == 200
        with app.state.sessions.begin() as session:
            after = [session.scalar(select(func.count()).select_from(table)) for table in tables]
            assert before == after
            session.get(Account, actor.id).deleted = True
        for path in ("/v1/dev/starter", "/v1/dev/starter/e000601", "/v1/dev/starter/e000601/audio"):
            assert client.get(path).status_code == 403
        assert (
            client.post("/v1/dev/starter/e000601/check", json={"skill": "reading", "answer": 1}).status_code
            == 403
        )
