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
