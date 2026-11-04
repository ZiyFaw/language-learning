from services.api.app.db import QueueRow
from services.api.app.media import MediaStore


def test_introduction_is_independent_and_exposure_is_not_assessment(harness):
    harness.preferences(["reading"])
    cycle = harness.cycle()
    intro = cycle["introduction"]
    assert intro and intro["demo"] is True
    assert all(intro["example"] not in asset["text"] for asset in cycle["assets"])
    assert harness.request("GET", "/v1/progress")["skills"] == []
    harness.request("POST", "/v1/exposures", {"sense_id": cycle["sense_id"], "kind": "introduction"})
    progress = harness.request("GET", "/v1/progress")
    assert progress["skills"] == []
    exposure = next(row for row in progress["exposure_coverage"] if row["sense_id"] == cycle["sense_id"])
    assert exposure["exposed_count"] == 1 and exposure["assessed_count"] == 0


def test_frequency_and_hsk_coverage_retain_selected_scope(harness):
    harness.preferences(["reading"])
    harness.finish(harness.cycle())
    progress = harness.request("GET", "/v1/progress")
    frequency = progress["frequency_coverage"][0]
    assert frequency["dataset"] == "demo-order" and frequency["version"] == "1"
    assert frequency["selected_skill_coverage"]["3000"] == {"known": 1, "total": 1}
    assert frequency["all_four_skill_coverage"]["3000"] == {"known": 0, "total": 1}
    assert progress["hsk_coverage"][0]["levels"]["not_listed"] == {
        "catalog_entries": 1,
        "selected_skills_mastered": 1,
        "all_four_mastered": 0,
    }
    harness.preferences([])
    paused = harness.request("GET", "/v1/progress")
    assert paused["frequency_coverage"][0]["selected_skill_coverage"]["3000"]["known"] == 0
    assert paused["skills"][0]["status"] == "mastered"


def test_conversation_collection_retains_source_deduplicates_and_does_not_score(harness):
    harness.preferences(["speaking"], ai_consent=True)
    cycle = harness.cycle()
    conversation = harness.request("POST", "/v1/conversations", {"mode": "guided", "cycle_id": cycle["id"]})
    conversation = harness.request(
        "POST",
        f"/v1/conversations/{conversation['id']}/turns",
        {
            "expected_revision": conversation["revision"],
            "opportunity_id": conversation["opportunity_id"],
            "text": "我喜欢看书。",
        },
    )
    path = f"/v1/conversations/{conversation['id']}/collect"
    first = harness.request("POST", path, {"sense_id": "demo-like-sense"})
    second = harness.request("POST", path, {"sense_id": "demo-like-sense"})
    assert first["id"] == second["id"] and second["deduplicated"]
    harness.request("POST", path, {"sense_id": "demo-tea-sense"}, expected=422)
    with harness.app.state.sessions() as session:
        row = session.get(QueueRow, first["id"])
        assert (
            row.conversation_id == conversation["id"]
            and row.asset_id is None
            and row.span["text"] == "我喜欢看书。"
        )
    assert harness.request("GET", "/v1/progress")["skills"] == []


def test_versioned_media_erasure_preserves_other_keys_and_bucket_encryption():
    class Client:
        def __init__(self):
            self.deleted = []
            self.upload = None
            self.versions = [
                {"Key": "learners/a/clip", "VersionId": "v1"},
                {"Key": "learners/a/clip-extra", "VersionId": "v2"},
            ]
            self.markers = [{"Key": "learners/a/clip", "VersionId": "marker"}]

        def list_object_versions(self, **kwargs):
            return {"Versions": self.versions, "DeleteMarkers": self.markers}

        def delete_objects(self, **kwargs):
            objects = kwargs["Delete"]["Objects"]
            self.deleted.extend(objects)
            self.versions = [row for row in self.versions if row not in objects]
            self.markers = [row for row in self.markers if row not in objects]
            return {}

        def put_object(self, **kwargs):
            self.upload = kwargs

    store = MediaStore.__new__(MediaStore)
    store.bucket = "test"
    store.client = Client()
    store.put("learners/a/clip", b"audio")
    assert "ServerSideEncryption" not in store.client.upload
    store.delete("learners/a/clip")
    store.delete("learners/a/clip")
    assert store.client.markers == []
    assert store.client.versions == [{"Key": "learners/a/clip-extra", "VersionId": "v2"}]
    assert store.client.deleted == [
        {"Key": "learners/a/clip", "VersionId": "v1"},
        {"Key": "learners/a/clip", "VersionId": "marker"},
    ]


def test_question_language_snapshot_and_playback_metadata(harness):
    harness.preferences(["reading"], question_language="en")
    cycle = harness.cycle()
    assets = [asset for asset in cycle["eligible_assets"] if asset["skill"] == "reading"]
    first = harness.start_attempt(cycle, assets[0], 0)
    assert first["question_language"] == "en"
    harness.preferences(["reading"], question_language="zh")
    restored = harness.request("GET", f"/v1/attempts/{first['id']}")
    assert restored["questions"] == first["questions"]
    second = harness.start_attempt(cycle, assets[1], 1)
    assert second["question_language"] == "zh"
    assert second["questions"][0]["prompt"] == assets[1]["questions"][0]["localized_versions"]["zh"]["prompt"]
    result = harness.request(
        "POST",
        f"/v1/attempts/{first['id']}/answers",
        {
            "expected_revision": first["revision"],
            "answers": [q["answer"] for q in first["questions"]],
            "replay_count": 4,
            "playback_speed": 0.75,
        },
    )
    assert result["score"] == {"numerator": 3, "denominator": 3}
    assert result["replay_count"] == 4 and result["playback_speed"] == 0.75
    harness.preferences(["reading"], question_language="fr")
    harness.request(
        "POST",
        "/v1/attempts",
        {
            "cycle_id": cycle["id"],
            "asset_id": assets[2]["id"],
            "skill": "reading",
            "slot": 2,
        },
        expected=422,
    )
    assert harness.request("GET", f"/v1/attempts/{first['id']}")["score"] == result["score"]


def test_eligible_assets_exclude_attempted_families_and_writing_report_id(harness):
    harness.preferences(["reading"])
    cycle = harness.cycle()
    asset = next(a for a in cycle["eligible_assets"] if a["skill"] == "reading")
    harness.start_attempt(cycle, asset, 0)
    view = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert asset["id"] in {a["id"] for a in view["assets"]}
    assert asset["family_id"] not in {a["family_id"] for a in view["eligible_assets"]}
    harness.preferences(["writing"], ai_consent=True)
    current = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    harness.request("POST", f"/v1/cycles/{cycle['id']}/stop", {"expected_revision": current["revision"]})
    submission = harness.writing(harness.cycle())
    assert submission["assessment_id"]
    report = harness.request(
        "POST",
        "/v1/reports",
        {
            "kind": "assessment",
            "resource_id": submission["assessment_id"],
            "reason": "Review retained evidence",
        },
    )
    assert report["state"] == "open"


def test_deleted_account_cannot_read_or_empty_sync(harness):
    harness.preferences(["reading"])
    harness.request("POST", "/v1/account/deletion")
    harness.request("GET", "/v1/catalog", expected=403)
    harness.request("POST", "/v1/sync", {"operations": []}, expected=403)


def test_reserved_items_activate_using_acknowledged_preferences(harness):
    from datetime import datetime, timezone
    from uuid import uuid4

    english = harness.preferences(["reading"], question_language="en")
    cycle = harness.cycle()
    assets = [asset for asset in cycle["eligible_assets"] if asset["skill"] == "reading"]
    reserved = []
    for slot, asset in enumerate(assets[:3]):
        reserved.append(
            harness.request(
                "POST",
                "/v1/attempts",
                {
                    "cycle_id": cycle["id"],
                    "asset_id": asset["id"],
                    "skill": "reading",
                    "slot": slot,
                    "reserve_only": True,
                },
            )
        )
    assert all(item["state"] == "reserved" and item["questions"] == [] for item in reserved)
    chinese = harness.preferences(["reading"], question_language="zh")
    first = harness.request(
        "POST",
        f"/v1/attempts/{reserved[0]['id']}/activate",
        {
            "expected_revision": 0,
        },
    )
    assert first["revision"] == 1 and first["question_language"] == "zh"
    harness.request(
        "POST",
        f"/v1/attempts/{reserved[1]['id']}/activate",
        {
            "expected_revision": 0,
            "preference_revision": chinese["revision"],
            "question_language": "en",
        },
        expected=409,
    )
    operation = {
        "id": str(uuid4()),
        "kind": "attempt.activate",
        "device_id": "offline",
        "resource_id": reserved[1]["id"],
        "expected_revision": 0,
        "client_time": datetime.now(timezone.utc).isoformat(),
        "payload": {"question_language": "en", "preference_revision": english["revision"]},
    }
    reply = harness.request("POST", "/v1/sync", {"operations": [operation]})
    acknowledgement = reply["acknowledgements"][0]
    assert acknowledgement["state"] == "acknowledged"
    assert acknowledgement["result"]["question_language"] == "en"
    assert (
        harness.request("POST", "/v1/sync", {"operations": [operation]})["acknowledgements"][0]
        == acknowledgement
    )
    harness.preferences(["reading"], question_language="fr")
    harness.request(
        "POST", f"/v1/attempts/{reserved[2]['id']}/activate", {"expected_revision": 0}, expected=422
    )
    assert harness.request("GET", f"/v1/attempts/{reserved[2]['id']}")["state"] == "reserved"
    assert harness.request("GET", f"/v1/attempts/{first['id']}")["questions"] == first["questions"]


def test_free_conversation_observes_only_uttered_senses_without_learning_credit(harness):
    harness.preferences([], ai_consent=True)
    conversation = harness.request("POST", "/v1/conversations", {"mode": "free"})
    conversation = harness.request(
        "POST",
        f"/v1/conversations/{conversation['id']}/turns",
        {
            "expected_revision": conversation["revision"],
            "opportunity_id": conversation["opportunity_id"],
            "text": "我喜欢看书。",
        },
    )
    conversation = harness.request(
        "POST",
        f"/v1/conversations/{conversation['id']}/end",
        {
            "expected_revision": conversation["revision"],
        },
    )
    assert conversation["summary"]["sense_ids"] == ["demo-like-sense"]
    assert harness.request("GET", "/v1/progress")["skills"] == []


def test_content_prerequisites_and_familiarity_cannot_be_bypassed(harness):
    from uuid import uuid4
    from services.api.app.db import AssetRow
    from services.api.app.service import asset_model
    from content.validation import asset_checksum

    harness.preferences(["reading"])
    cycle = harness.cycle()
    source = next(a for a in cycle["eligible_assets"] if a["skill"] == "reading")
    for changes in ({"prerequisite_ids": ["demo-tea-sense"]}, {"provenance": {}}):
        with harness.app.state.sessions.begin() as session:
            original = asset_model(session.get(AssetRow, source["id"]))
            candidate = original.model_copy(update={"id": str(uuid4()), "family_id": str(uuid4()), **changes})
            candidate = candidate.model_copy(update={"checksum": asset_checksum(candidate)})
            session.add(
                AssetRow(
                    id=candidate.id,
                    family_id=candidate.family_id,
                    version=candidate.version,
                    sense_id=candidate.sense_id,
                    skill=candidate.skill,
                    demo=True,
                    status="published",
                    payload=candidate.model_dump(mode="json"),
                )
            )
        harness.request(
            "POST",
            "/v1/attempts",
            {"cycle_id": cycle["id"], "asset_id": candidate.id, "skill": "reading", "slot": 0},
            expected=422,
        )


def test_unknown_collection_reopens_later_mastery_even_when_queue_exists(harness):
    harness.preferences(["reading"])
    cycle = harness.cycle()
    asset = next(a for a in cycle["eligible_assets"] if a["skill"] == "reading")
    token = next(token for token in asset["tokens"] if "demo-like-sense" in token["sense_ids"])
    body = {
        "asset_id": asset["id"],
        "span": token["span"],
        "lexeme_id": "demo-like",
        "sense_id": "demo-like-sense",
    }
    collected = harness.request("POST", "/v1/vocabulary-queue", body)
    harness.finish(cycle)
    assert "demo-like-sense" in harness.request("GET", "/v1/progress")["selected_mastered_senses"]
    repeated = harness.request("POST", "/v1/vocabulary-queue", body)
    assert repeated["id"] == collected["id"] and repeated["deduplicated"]
    assert harness.request("GET", "/v1/progress")["skills"][0]["status"] == "relearning"


def test_withdrawal_releases_active_slot_without_assistance(harness):
    from uuid import uuid4
    from services.api.app.db import AssetRow
    from services.api.app.service import asset_model
    from content.validation import asset_checksum

    harness.preferences(["reading"])
    cycle = harness.cycle()
    source = next(a for a in cycle["eligible_assets"] if a["skill"] == "reading")
    with harness.app.state.sessions.begin() as session:
        candidate = asset_model(session.get(AssetRow, source["id"])).model_copy(
            update={"id": str(uuid4()), "family_id": str(uuid4())}
        )
        candidate = candidate.model_copy(update={"checksum": asset_checksum(candidate)})
        session.add(
            AssetRow(
                id=candidate.id,
                family_id=candidate.family_id,
                version=candidate.version,
                sense_id=candidate.sense_id,
                skill=candidate.skill,
                demo=True,
                status="published",
                payload=candidate.model_dump(mode="json"),
            )
        )
    attempt = harness.start_attempt(cycle, candidate.model_dump(mode="json"), 0)
    harness.request(
        "POST",
        f"/v1/admin/assets/{candidate.id}/quarantine",
        {"expected_revision": 0, "reason": "unsafe content investigation"},
        headers={"Authorization": "Bearer dev:qa-admin"},
    )
    unavailable = harness.request("GET", f"/v1/attempts/{attempt['id']}")
    assert unavailable["state"] == "unavailable" and unavailable["assisted"] is False
    replacement = harness.start_attempt(cycle, source, 0)
    assert replacement["state"] == "active"


def test_editor_cannot_publish_private_audio_reference(harness):
    from uuid import uuid4

    harness.preferences(["reading"])
    cycle = harness.cycle()
    asset = cycle["assets"][0] | {
        "id": str(uuid4()),
        "status": "draft",
        "audio_key": "learners/other/private-recording",
    }
    harness.request(
        "POST",
        "/v1/admin/assets/import",
        {"asset": asset},
        headers={"Authorization": "Bearer dev:qa-admin"},
        expected=422,
    )
    harness.request(
        "POST",
        "/v1/admin/introductions",
        {
            "id": str(uuid4()),
            "sense_id": "demo-like-sense",
            "version": 1,
            "example": "Independent introduction",
            "pronunciation_audio_key": "learners/other/private-recording",
            "provenance": {"source": "original", "license": "project-development-only"},
        },
        headers={"Authorization": "Bearer dev:qa-admin"},
        expected=422,
    )
    harness.request("GET", "/v1/media/learners/other/private-recording", expected=404)


def test_editorial_introduction_list_preserves_audio_provenance_and_review(harness):
    from uuid import uuid4
    from services.api.app.db import IntroductionRow

    headers = {"Authorization": "Bearer dev:qa-admin"}
    body = {
        "id": str(uuid4()),
        "sense_id": "demo-like-sense",
        "version": 2,
        "example": "Structural editorial inspection fixture",
        "pronunciation_audio_key": "content/structural-introduction-audio.wav",
        "provenance": {"source": "synthetic-fixture", "license": "project-development-only"},
    }
    created = harness.request("POST", "/v1/admin/introductions", body, headers=headers)
    harness.request(
        "POST", "/v1/admin/introductions", body | {"id": str(uuid4())}, headers=headers, expected=409
    )
    harness.request("GET", "/v1/admin/introductions", expected=403)
    listed = next(
        r for r in harness.request("GET", "/v1/admin/introductions", headers=headers) if r["id"] == body["id"]
    )
    assert listed["pronunciation_audio_key"] == body["pronunciation_audio_key"]
    assert listed["provenance"] == body["provenance"]
    assert listed["checksum"] == created["checksum"]
    assert not listed["review"]
    # Storage fixture only: no development actor gains qualified human review authority.
    review = {"checksum": created["checksum"], "reviewer_id": "synthetic-reviewer", "approved": True}
    with harness.app.state.sessions.begin() as session:
        session.get(IntroductionRow, body["id"]).review = review
    listed = next(
        r for r in harness.request("GET", "/v1/admin/introductions", headers=headers) if r["id"] == body["id"]
    )
    assert listed["review"] == review
    harness.request(
        "POST",
        f"/v1/admin/introductions/{body['id']}/publish",
        {"expected_revision": 0},
        headers=headers,
        expected=422,
    )


def test_production_catalog_requires_rights_manifests(harness):
    from content.demo import load_demo

    entry = load_demo()[0][0].model_dump(mode="json")
    settings = harness.app.state.settings
    original_environment = settings.environment
    object.__setattr__(settings, "environment", "production")
    try:
        harness.request(
            "POST",
            "/v1/admin/catalog/import",
            {"entries": [entry]},
            headers={"Authorization": "Bearer dev:qa-admin"},
            expected=422,
        )
        manifest = {
            "id": "demo-order",
            "version": "1",
            "source_url": "https://example.invalid/source",
            "license_id": "project-development-only",
            "license_url": "https://example.invalid/license",
            "attribution": "Original structural test",
            "redistribution_permitted": False,
            "reviewed_by": "human-reviewer",
            "corpus_domain": "test",
            "observation_period": "test",
            "normalization": "none",
            "tokenizer_version": "1",
            "measure": "count",
            "blend_method": "none",
        }
        entry["classifications"] = []
        harness.request(
            "POST",
            "/v1/admin/catalog/import",
            {"entries": [entry], "frequency_datasets": [manifest]},
            headers={"Authorization": "Bearer dev:qa-admin"},
            expected=422,
        )
    finally:
        object.__setattr__(settings, "environment", original_environment)


def test_structural_audio_is_authenticated_and_cannot_enable_in_production(system_database):
    import hashlib
    import pytest
    from fastapi.testclient import TestClient
    from packages.ai_adapters.service import AIService
    from packages.ai_adapters.types import AIConfig
    from services.api.app.config import Settings
    from services.api.app.main import create_app
    from services.api.app.seed import import_catalog
    from content.testing import load_structural_fixture

    with pytest.raises(ValueError, match="test-only"):
        Settings(environment="production", structural_audio=True)
    url, engine = system_database
    app = create_app(
        Settings(database_url=url, environment="test", structural_audio=True),
        engine=engine,
        ai=AIService(AIConfig(environment="test", provider="mock")),
    )
    with app.state.sessions.begin() as session:
        import_catalog(session, *load_structural_fixture(environment="test", enabled=True))
    with TestClient(app) as client:
        assert client.get("/v1/test-media/tone-v1.wav").status_code == 401
        headers = {"Authorization": "Bearer dev:structural-test"}
        descriptor = client.get("/v1/media/structural-test/tone-v1.wav", headers=headers).json()
        response = client.get(descriptor["url"], headers=headers)
        assert response.status_code == 200
        assert descriptor["requires_authorization"] is True
        assert hashlib.sha256(response.content).hexdigest() == descriptor["checksum"]
        assert "not Mandarin" in descriptor["notice"]


def test_speaking_diagnostic_uncertain_audio_never_estimates_success(harness, monkeypatch):
    from uuid import uuid4
    from packages.ai_adapters.types import Recognition
    from content.testing import structural_tone_wav
    from services.api.app.db import MediaRow
    from sqlalchemy import select

    objects = {}

    class MemoryMedia:
        def __init__(self, settings):
            pass

        def put(self, key, content, mime):
            objects[key] = content

        def read(self, key):
            return objects[key]

        def delete(self, key):
            objects.pop(key, None)

    async def recognize(audio, mime, *, duration_seconds):
        assert mime == "audio/wav" and duration_seconds > 0
        return Recognition(
            text="unreliable transcript",
            usable=False,
            uncertainty_reason="low confidence",
            model_version="structural-test",
        )

    monkeypatch.setattr("services.api.app.media.MediaStore", MemoryMedia)
    monkeypatch.setattr(harness.ai, "recognize", recognize)
    object.__setattr__(harness.app.state.settings, "media_bucket", "structural-memory")
    harness.preferences(["speaking"], ai_consent=True, microphone_consent=True)
    diagnostic = harness.request("POST", "/v1/diagnostic", {"self_report": "returning"})
    audio = structural_tone_wav(environment="test", enabled=True)
    response = harness.client.post(
        f"/v1/diagnostic/{diagnostic['id']}/audio",
        content=audio,
        headers=harness.headers
        | {"Idempotency-Key": str(uuid4()), "Content-Type": "audio/wav", "X-Microphone-Consent": "true"},
    )
    assert response.status_code == 200, response.text
    key = response.json()["audio_key"]
    result = harness.request(
        "POST",
        f"/v1/diagnostic/{diagnostic['id']}/responses",
        {
            "asset_id": diagnostic["assets"][0]["id"],
            "audio_key": key,
        },
    )
    assert result["estimates"]["speaking"]["outcome"] == "uncertain"
    assert result["mastery_granted"] is False and not objects
    assert harness.request("GET", "/v1/progress")["skills"] == []
    with harness.app.state.sessions() as session:
        assert session.scalar(select(MediaRow).where(MediaRow.object_key == key)).deleted


def test_diagnostic_recommendation_changes_from_evidence_without_frequency_skip(harness):
    harness.preferences(["reading"])
    diagnostic = harness.request("POST", "/v1/diagnostic", {"self_report": "returning"})
    assert diagnostic["recommendation"] == "confirm_returning_knowledge"
    asset = diagnostic["assets"][0]
    response = harness.request(
        "POST",
        f"/v1/diagnostic/{diagnostic['id']}/responses",
        {
            "asset_id": asset["id"],
            "answers": [question["answer"] for question in asset["questions"]],
        },
    )
    estimate = response["starting_estimate"]
    assert estimate["starting_difficulty"] == "standard_foundation"
    assert estimate["allows_frequency_skip"] is False and estimate["mastery_granted"] is False
    assert estimate["tentative_known_objectives"] == ["demo-like-sense:reading"]
    plan = harness.request("GET", "/v1/study-plans")
    assert plan["starting_estimate"] == estimate
    assert harness.request("GET", "/v1/progress")["skills"] == []
    reset = harness.request("POST", "/v1/diagnostic", {"self_report": "returning", "start_from_zero": True})
    assert reset["starting_estimate"]["starting_from_zero"]
    assert reset["starting_estimate"]["tentative_known_objectives"] == []


def test_editorial_audio_upload_and_draft_playback_are_scoped(harness, monkeypatch):
    from uuid import uuid4
    from content.testing import structural_tone_wav
    from services.api.app.db import AssetRow
    from services.api.app.service import asset_model
    from content.validation import asset_checksum

    objects = {}

    class ContentMedia:
        def __init__(self, settings):
            pass

        def put(self, key, data, mime):
            objects[key] = data

        def url(self, key):
            assert key in objects
            return {
                "url": "https://private.example/content",
                "checksum": key.split("/")[1].split(".")[0],
                "expires_in": 300,
            }

    monkeypatch.setattr("services.api.app.media.MediaStore", ContentMedia)
    object.__setattr__(harness.app.state.settings, "media_bucket", "structural-memory")
    headers = {
        "Authorization": "Bearer dev:qa-admin",
        "Idempotency-Key": str(uuid4()),
        "Content-Type": "audio/wav",
    }
    upload = harness.client.post(
        "/v1/admin/media", content=structural_tone_wav(environment="test", enabled=True), headers=headers
    )
    assert upload.status_code == 200, upload.text
    key = upload.json()["audio_key"]
    assert key.startswith("content/")
    harness.preferences(["reading"])
    cycle = harness.cycle()
    source = cycle["assets"][0]
    with harness.app.state.sessions.begin() as session:
        asset = asset_model(session.get(AssetRow, source["id"])).model_copy(
            update={"id": str(uuid4()), "family_id": str(uuid4()), "audio_key": key, "status": "draft"}
        )
        asset = asset.model_copy(update={"checksum": asset_checksum(asset)})
        session.add(
            AssetRow(
                id=asset.id,
                family_id=asset.family_id,
                version=asset.version,
                sense_id=asset.sense_id,
                skill=asset.skill,
                demo=True,
                status="draft",
                payload=asset.model_dump(mode="json"),
            )
        )
    harness.request("GET", "/v1/media/" + key, expected=404)
    harness.request("GET", "/v1/admin/media/" + key, expected=403)
    descriptor = harness.request("GET", "/v1/admin/media/" + key, headers=headers)
    assert descriptor["checksum"] == upload.json()["checksum"]
    harness.request("GET", "/v1/admin/media/learners/another/private", headers=headers, expected=404)


def test_neglected_mastered_support_is_prioritized_in_delivered_content(harness):
    from datetime import timedelta
    from uuid import uuid4
    from services.api.app.auth import Identity
    from services.api.app.db import AssetRow, ProgressRow, now
    from services.api.app.service import asset_model, eligible_assets
    from content.validation import asset_checksum

    harness.preferences(["reading"])
    cycle = harness.cycle()
    source = next(asset for asset in cycle["assets"] if asset["skill"] == "reading")
    actor = Identity(harness.subject, frozenset())
    with harness.app.state.sessions.begin() as session:
        session.add(
            ProgressRow(
                account_id=actor.id,
                sense_id="demo-tea-sense",
                skill="reading",
                state={"status": "mastered", "mastered_at": (now() - timedelta(days=8)).isoformat()},
            )
        )
        candidate = asset_model(session.get(AssetRow, source["id"])).model_copy(
            update={
                "id": str(uuid4()),
                "family_id": "zzz-" + str(uuid4()),
                "support_sense_ids": ["demo-tea-sense"],
            }
        )
        candidate = candidate.model_copy(update={"checksum": asset_checksum(candidate)})
        session.add(
            AssetRow(
                id=candidate.id,
                family_id=candidate.family_id,
                version=candidate.version,
                sense_id=candidate.sense_id,
                skill=candidate.skill,
                demo=True,
                status="published",
                payload=candidate.model_dump(mode="json"),
            )
        )
        session.flush()
        selected = eligible_assets(
            session, actor.id, "demo-like-sense", "reading", harness.app.state.settings, limit=1
        )
        assert selected[0].id == candidate.id
        session.rollback()


def test_media_erasure_restarts_first_page_and_handles_null_version():
    class Client:
        def __init__(self):
            self.versions = [
                {"Key": "learners/a/audio", "VersionId": str(index)} for index in range(1001)
            ] + [{"Key": "learners/a/audio", "VersionId": "null"}]
            self.list_calls = 0
            self.delete_calls = 0

        def list_object_versions(self, **kwargs):
            self.list_calls += 1
            assert kwargs["MaxKeys"] == 1000
            return {"Versions": self.versions[:1000], "IsTruncated": len(self.versions) > 1000}

        def delete_objects(self, **kwargs):
            self.delete_calls += 1
            deleting = {row["VersionId"] for row in kwargs["Delete"]["Objects"]}
            self.versions = [row for row in self.versions if row["VersionId"] not in deleting]
            return {}

    store = MediaStore.__new__(MediaStore)
    store.bucket = "test"
    store.client = Client()
    store.delete("learners/a/audio")
    store.delete("learners/a/audio")
    assert store.client.versions == []
    assert store.client.delete_calls == 2 and store.client.list_calls == 4
