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
    class Paginator:
        def paginate(self, **kwargs):
            yield {
                "Versions": [
                    {"Key": "learners/a/clip", "VersionId": "v1"},
                    {"Key": "learners/a/clip-extra", "VersionId": "v2"},
                ],
                "DeleteMarkers": [{"Key": "learners/a/clip", "VersionId": "marker"}],
            }

    class Client:
        def __init__(self):
            self.deleted = []
            self.upload = None

        def get_paginator(self, name):
            assert name == "list_object_versions"
            return Paginator()

        def delete_objects(self, **kwargs):
            self.deleted.extend(kwargs["Delete"]["Objects"])
            return {}

        def put_object(self, **kwargs):
            self.upload = kwargs

    store = MediaStore.__new__(MediaStore)
    store.bucket = "test"
    store.client = Client()
    store.put("learners/a/clip", b"audio")
    assert "ServerSideEncryption" not in store.client.upload
    store.delete("learners/a/clip")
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
    harness.request("POST", "/v1/sync", {"device_id": "device", "operations": []}, expected=403)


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
        "resource_id": reserved[1]["id"],
        "expected_revision": 0,
        "client_time": datetime.now(timezone.utc).isoformat(),
        "payload": {"question_language": "en", "preference_revision": english["revision"]},
    }
    reply = harness.request("POST", "/v1/sync", {"device_id": "offline", "operations": [operation]})
    acknowledgement = reply["acknowledgements"][0]
    assert acknowledgement["state"] == "acknowledged"
    assert acknowledgement["result"]["question_language"] == "en"
    assert (
        harness.request("POST", "/v1/sync", {"device_id": "offline", "operations": [operation]})[
            "acknowledgements"
        ][0]
        == acknowledgement
    )
    harness.preferences(["reading"], question_language="fr")
    harness.request(
        "POST", f"/v1/attempts/{reserved[2]['id']}/activate", {"expected_revision": 0}, expected=422
    )
    assert harness.request("GET", f"/v1/attempts/{reserved[2]['id']}")["state"] == "reserved"
    assert harness.request("GET", f"/v1/attempts/{first['id']}")["questions"] == first["questions"]
