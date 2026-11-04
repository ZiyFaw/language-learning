import asyncio
import io
import json
import wave
from datetime import timedelta
from uuid import uuid4

import pytest
from sqlalchemy import select, func
from services.api.app.auth import Identity
from services.api.app.config import Settings
from services.api.app.db import (
    Account,
    AssessmentRow,
    ConversationRow,
    JobRow,
    OperationRow,
    OpportunityRow,
    ProgressRow,
    ReviewRow,
    WritingRow,
    now,
)
from services.api.app.jobs import DatabaseJobStore
from services.api.app.media import inspect_audio
from services.api.app.privacy import expire_retained_data


def test_production_cannot_enable_dev_identity_or_demo():
    with pytest.raises(ValueError):
        Settings(environment="production")
    with pytest.raises(ValueError):
        Settings(auth_mode="oidc")


def test_audio_metadata_cost_bound_and_format():
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(8000)
        audio.writeframes(b"\x00\x00" * 8000)
    assert inspect_audio(buffer.getvalue(), "audio/wav", 1) == 1
    with pytest.raises(ValueError):
        inspect_audio(buffer.getvalue(), "audio/mp4", 1)
    with pytest.raises(ValueError):
        inspect_audio(buffer.getvalue(), "audio/wav", 100)
    with pytest.raises(ValueError):
        inspect_audio(b"invalid audio", "audio/wav", 1)


def test_cross_user_authorization_and_idempotency_payload(harness):
    harness.preferences(["reading"])
    cycle = harness.cycle()
    harness.request(
        "GET", f"/v1/cycles/{cycle['id']}", headers={"Authorization": "Bearer dev:another"}, expected=404
    )
    current = harness.request("GET", "/v1/preferences")
    key = str(uuid4())
    body = {"expected_revision": current["revision"], "enabled_modules": []}
    first = harness.request("PATCH", "/v1/preferences", body, key=key)
    assert harness.request("PATCH", "/v1/preferences", body, key=key) == first
    harness.request(
        "PATCH", "/v1/preferences", body | {"enabled_modules": ["writing"]}, key=key, expected=409
    )


def test_deletion_revokes_reentry_and_erases_all_data(harness):
    harness.preferences(["writing"], ai_consent=True)
    cycle = harness.cycle()
    harness.request(
        "POST", "/v1/writing-submissions", {"cycle_id": cycle["id"], "text": "Private submission"}
    )
    assert harness.request("GET", "/v1/account/export")["writing_submissions"]
    deleted = harness.request("POST", "/v1/account/deletion")
    assert deleted["state"] == "deleted"
    harness.request("GET", "/v1/preferences", expected=403)
    actor = Identity(harness.subject, frozenset())
    with harness.app.state.sessions() as session:
        assert session.get(Account, actor.id).deleted
        assert (
            session.scalar(
                select(func.count()).select_from(WritingRow).where(WritingRow.account_id == actor.id)
            )
            == 0
        )
        assert (
            session.scalar(select(func.count()).select_from(JobRow).where(JobRow.account_id == actor.id)) == 0
        )


def test_worker_lease_expiry_and_consent_withdrawal(harness):
    harness.preferences(["writing"], ai_consent=True)
    cycle = harness.cycle()
    submission = harness.request(
        "POST", "/v1/writing-submissions", {"cycle_id": cycle["id"], "text": "My reason"}
    )
    store = DatabaseJobStore(harness.app.state.sessions)
    claim = asyncio.run(store.claim("a", 60))
    assert claim
    assert asyncio.run(store.claim("b", 60)) is None
    harness.preferences(["writing"], ai_consent=False)
    evidence = asyncio.run(harness.ai.assess_writing(submission["id"], "My reason", "demo-like-sense"))
    asyncio.run(store.complete(claim["id"], claim["lease_token"], evidence))
    with harness.app.state.sessions() as session:
        assert session.get(JobRow, claim["id"]).state == "cancelled"
        assert not session.scalars(select(ReviewRow).where(ReviewRow.cycle_id == cycle["id"])).all()


def test_writing_start_activates_cycle_once_and_revision_does_not_reopen_it(harness):
    harness.preferences(["writing"], ai_consent=True)
    cycle = harness.cycle()
    key = str(uuid4())
    body = {"cycle_id": cycle["id"], "text": "My reason"}
    submission = harness.request("POST", "/v1/writing-submissions", body, key=key)
    active = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert active["state"] == "active" and active["revision"] == cycle["revision"] + 1
    assert harness.request("POST", "/v1/writing-submissions", body, key=key) == submission
    assert harness.request("GET", f"/v1/cycles/{cycle['id']}")["revision"] == active["revision"]
    stopped = harness.request(
        "POST", f"/v1/cycles/{cycle['id']}/stop", {"expected_revision": active["revision"]}
    )
    harness.request("POST", "/v1/writing-submissions", body | {"revision_of": submission["id"]})
    assert harness.request("GET", f"/v1/cycles/{cycle['id']}")["state"] == "incomplete"
    assert harness.request("GET", f"/v1/cycles/{cycle['id']}")["revision"] == stopped["revision"]
    # This test does not run a worker; do not leave queued jobs for another test's worker.
    with harness.app.state.sessions.begin() as session:
        for job in session.scalars(select(JobRow).where(JobRow.account_id == Identity(harness.subject, frozenset()).id)):
            job.state = "cancelled"


def test_guided_activity_does_not_reopen_stopped_cycle(harness):
    harness.preferences(["speaking"], ai_consent=True)
    cycle = harness.cycle()
    conversation = harness.request("POST", "/v1/conversations", {"mode": "guided", "cycle_id": cycle["id"]})
    active = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    stopped = harness.request(
        "POST", f"/v1/cycles/{cycle['id']}/stop", {"expected_revision": active["revision"]}
    )
    harness.request(
        "POST", f"/v1/conversations/{conversation['id']}/end", {"expected_revision": conversation["revision"]}
    )
    final = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert final["state"] == "incomplete" and final["revision"] == stopped["revision"]
    assert final["results"] == []
    harness.request("POST", "/v1/conversations", {"mode": "guided", "cycle_id": cycle["id"]}, expected=409)


def test_free_conversation_cannot_attach_formal_assessment_to_a_cycle(harness):
    harness.preferences(["speaking"], ai_consent=True)
    cycle = harness.cycle()
    harness.request("POST", "/v1/conversations", {"mode": "free", "cycle_id": cycle["id"]}, expected=422)
    conversation = harness.request(
        "POST", "/v1/conversations", {"mode": "free", "sense_id": cycle["sense_id"]}
    )
    # Also guard legacy persisted free sessions that carry a cycle reference.
    with harness.app.state.sessions.begin() as session:
        session.get(ConversationRow, conversation["id"]).cycle_id = cycle["id"]
    harness.request(
        "POST", f"/v1/conversations/{conversation['id']}/end", {"expected_revision": conversation["revision"]}
    )
    unchanged = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert unchanged["state"] == "ready" and unchanged["results"] == []
    with harness.app.state.sessions() as session:
        assert not session.scalars(select(AssessmentRow).where(AssessmentRow.cycle_id == cycle["id"])).all()
        assert not session.scalars(select(ReviewRow).where(ReviewRow.cycle_id == cycle["id"])).all()


def test_retention_removes_quotes_but_keeps_receipts(harness):
    harness.preferences(["writing"], ai_consent=True)
    cycle = harness.cycle()
    submission = harness.writing(cycle)
    actor = Identity(harness.subject, frozenset())
    future = now() + timedelta(days=31)
    with harness.app.state.sessions.begin() as session:
        expire_retained_data(session, clock=future)
    retained = harness.request("GET", f"/v1/writing-submissions/{submission['id']}")
    assert retained["assessment"]["evidence"] == []
    assert retained["assessment"]["feedback"] == ""
    with harness.app.state.sessions() as session:
        assert session.get(WritingRow, submission["id"]).text is None
        receipts = session.scalars(select(OperationRow).where(OperationRow.account_id == actor.id)).all()
        assert receipts and all(r.response.get("effect_already_committed") for r in receipts)


def test_retention_allowlists_all_evidence_ledgers_and_erasure_removes_history(harness):
    """Category/reason strings may contain provider quotes, not just stable codes."""
    from copy import deepcopy
    from services.api.app.privacy import PERSONAL_TABLES

    harness.preferences(["speaking", "writing"], ai_consent=True)
    cycle = harness.cycle()
    conversation = harness.speaking(cycle)
    submission = harness.writing(cycle)
    actor = Identity(harness.subject, frozenset())
    old = now() - timedelta(days=31)
    quote = "synthetic-private-provider-quote"
    with harness.app.state.sessions.begin() as session:
        writing = session.get(WritingRow, submission["id"])
        writing.created_at = old
        original_assessment = deepcopy(writing.assessment)
        writing.assessment = writing.assessment | {
            "error_categories": [quote],
            "unexpected_provider_detail": quote,
        }
        fresh_id = str(uuid4())
        session.add(
            WritingRow(
                id=fresh_id,
                account_id=actor.id,
                cycle_id=cycle["id"],
                revision_of=writing.id,
                text="fresh retained submission",
                state="completed",
                assessment=deepcopy(writing.assessment),
            )
        )
        speaking = session.get(ConversationRow, conversation["id"])
        state = deepcopy(speaking.state)
        state["started_at"] = old.isoformat()
        state["last_tutor_at"] = old.isoformat()
        for turn in state["turns"]:
            turn["at"] = old.isoformat()
            turn["evidence"]["uncertainty_reason"] = quote
            turn["evidence"]["unexpected_provider_detail"] = quote
        speaking.state = state
        for row in session.scalars(select(OpportunityRow).where(OpportunityRow.account_id == actor.id)):
            row.created_at = old
            row.evidence = row.evidence | {"uncertainty_reason": quote, "unexpected_provider_detail": quote}
        for row in session.scalars(select(AssessmentRow).where(AssessmentRow.account_id == actor.id)):
            row.created_at = old
            row.evidence = row.evidence | {"error_categories": [quote], "uncertainty_reason": quote}
        for row in session.scalars(select(OperationRow).where(OperationRow.account_id == actor.id)):
            row.created_at = old
        reviews = {
            row.id: deepcopy(row.observation)
            for row in session.scalars(select(ReviewRow).where(ReviewRow.account_id == actor.id))
        }
        progress = {
            row.skill: deepcopy(row.state)
            for row in session.scalars(select(ProgressRow).where(ProgressRow.account_id == actor.id))
        }
    with harness.app.state.sessions.begin() as session:
        expire_retained_data(session)
    retained = harness.request("GET", f"/v1/writing-submissions/{submission['id']}")["assessment"]
    assert retained["error_categories"] == []
    assert "unexpected_provider_detail" not in retained
    for key in (
        "submission_id",
        "content_score",
        "usage_score",
        "validity",
        "model_version",
        "rubric_version",
    ):
        assert retained[key] == original_assessment[key]
    with harness.app.state.sessions() as session:
        assert session.get(WritingRow, fresh_id).assessment["error_categories"] == [quote]
        assert session.get(WritingRow, fresh_id).text == "fresh retained submission"
        state = session.get(ConversationRow, conversation["id"]).state
        assert state["successes"] == state["assessable"] == 3
        assert quote not in json.dumps(state)
        for row in session.scalars(select(OpportunityRow).where(OpportunityRow.account_id == actor.id)):
            assert row.evidence["outcome"] == "correct"
            assert row.evidence["uncertainty_reason"] is None
            assert quote not in json.dumps(row.evidence)
        assessments = session.scalars(select(AssessmentRow).where(AssessmentRow.account_id == actor.id)).all()
        assert all(quote not in json.dumps(row.evidence) for row in assessments)
        writing_assessment = next(row for row in assessments if row.skill == "writing")
        assert writing_assessment.evidence["model_version"] == original_assessment["model_version"]
        assert reviews == {
            row.id: row.observation
            for row in session.scalars(select(ReviewRow).where(ReviewRow.account_id == actor.id))
        }
        assert progress == {
            row.skill: row.state
            for row in session.scalars(select(ProgressRow).where(ProgressRow.account_id == actor.id))
        }
    exported = harness.request("GET", "/v1/account/export")
    exported["writing_submissions"] = [r for r in exported["writing_submissions"] if r["id"] != fresh_id]
    assert quote not in json.dumps(exported)
    harness.request("POST", "/v1/account/deletion")
    with harness.app.state.sessions() as session:
        for table in PERSONAL_TABLES:
            assert (
                session.scalar(select(func.count()).select_from(table).where(table.account_id == actor.id))
                == 0
            )


def test_diagnostic_estimates_never_grant_mastery(harness):
    harness.preferences(["reading"])
    start = harness.request("POST", "/v1/diagnostic", {"self_report": "returning"})
    asset = start["assets"][0]
    response = harness.request(
        "POST",
        f"/v1/diagnostic/{start['id']}/responses",
        {"asset_id": asset["id"], "answers": [q["answer"] for q in asset["questions"]]},
    )
    assert response["estimates"]["reading"] == {"correct": 3, "total": 3}
    assert response["mastery_granted"] is False
    assert harness.request("GET", "/v1/progress")["skills"] == []


def test_invalidating_mastered_assessment_replays_without_credit(harness):
    harness.preferences(["writing"], ai_consent=True)
    cycle = harness.cycle()
    harness.writing(cycle)
    actor = Identity(harness.subject, frozenset())
    with harness.app.state.sessions() as session:
        assessment = session.scalar(select(AssessmentRow).where(AssessmentRow.cycle_id == cycle["id"]))
        assessment_id = assessment.id
    report = harness.request(
        "POST",
        "/v1/reports",
        {"kind": "assessment", "resource_id": assessment_id, "reason": "incorrect grade"},
    )
    harness.request(
        "POST",
        f"/v1/admin/reports/{report['id']}/resolve",
        {"expected_revision": 0, "reason": "invalid evidence", "invalidate": True},
        headers={"Authorization": "Bearer dev:qa-admin"},
    )
    result = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert result["result"] is None and result["state"] == "pending"
    progress = harness.request("GET", "/v1/progress")
    assert progress["selected_mastered_senses"] == []
    with harness.app.state.sessions() as session:
        history = session.scalars(select(ReviewRow).where(ReviewRow.cycle_id == cycle["id"])).all()
        assert len(history) == 2
        assert session.get(ProgressRow, (actor.id, "demo-like-sense", "writing")).state["review_count"] == 0


def test_stopped_cycle_late_answer_is_saved_as_extra_practice(harness):
    harness.preferences(["reading"])
    cycle = harness.cycle()
    assets = sorted(
        (asset for asset in cycle["assets"] if asset["skill"] == "reading"), key=lambda asset: asset["id"]
    )
    for slot, asset in enumerate(assets[:2]):
        harness.answer(harness.start_attempt(cycle, asset, slot), asset)
    attempt = harness.start_attempt(cycle, assets[2], 2)
    current = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    harness.request("POST", f"/v1/cycles/{cycle['id']}/stop", {"expected_revision": current["revision"]})
    answer = harness.answer(attempt, assets[2])
    assert answer["canonical"] is False
    current = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert current["state"] == "incomplete" and current["result"] is None
    assert harness.request("GET", "/v1/progress")["skills"] == []


def test_deployed_database_requires_hostname_verified_tls():
    settings = dict(
        environment="production",
        auth_mode="oidc",
        demo_content=False,
        oidc_issuer="https://issuer.example",
        oidc_audience="client",
        oidc_jwks_url="https://issuer.example/keys",
    )
    with pytest.raises(ValueError, match="verify-full"):
        Settings(**settings, database_url="postgresql+psycopg://server/db?sslmode=require")
    assert (
        Settings(**settings, database_url="postgresql+psycopg://server/db?sslmode=verify-full").environment
        == "production"
    )


def test_concurrent_support_resolutions_have_one_revision_winner(harness):
    from concurrent.futures import ThreadPoolExecutor

    object.__setattr__(harness.app.state.settings, "admin_subjects", ("qa-admin", "qa-admin-2"))
    harness.preferences(["writing"], ai_consent=True)
    cycle = harness.cycle()
    writing = harness.writing(cycle)
    report = harness.request(
        "POST",
        "/v1/reports",
        {"kind": "assessment", "resource_id": writing["assessment_id"], "reason": "Review once"},
    )

    def resolve(subject):
        return harness.client.post(
            f"/v1/admin/reports/{report['id']}/resolve",
            json={"expected_revision": 0, "reason": "Invalid evidence confirmed", "invalidate": True},
            headers={"Authorization": f"Bearer dev:{subject}", "Idempotency-Key": str(uuid4())},
        ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(resolve, ["qa-admin", "qa-admin-2"]))
    assert sorted(statuses) == [200, 409]
    with harness.app.state.sessions() as session:
        assert (
            session.scalar(
                select(func.count()).select_from(AssessmentRow).where(AssessmentRow.cycle_id == cycle["id"])
            )
            == 2
        )


def test_provider_pause_resumes_with_fresh_opportunity_and_stable_receipt(harness):
    harness.preferences(["speaking"], ai_consent=True)
    conversation = harness.request(
        "POST", "/v1/conversations", {"mode": "guided", "cycle_id": harness.cycle()["id"]}
    )
    key = "turn-" + conversation["id"] + "-" + conversation["opportunity_id"]
    original = {
        "expected_revision": conversation["revision"],
        "opportunity_id": conversation["opportunity_id"],
        "text": "[timeout]",
    }
    paused = harness.request("POST", f"/v1/conversations/{conversation['id']}/turns", original, key=key)
    assert paused["state"] == "paused"
    resumed = harness.request(
        "POST", f"/v1/conversations/{conversation['id']}/resume", {"expected_revision": paused["revision"]}
    )
    assert resumed["opportunity_id"] != conversation["opportunity_id"]
    accepted = harness.request(
        "POST",
        f"/v1/conversations/{conversation['id']}/turns",
        {
            "expected_revision": resumed["revision"],
            "opportunity_id": resumed["opportunity_id"],
            "text": "我喜欢看书。",
        },
        key="turn-" + conversation["id"] + "-" + resumed["opportunity_id"],
    )
    assert accepted["success_count"] == 1
    assert (
        harness.request("POST", f"/v1/conversations/{conversation['id']}/turns", original, key=key) == paused
    )
    assert harness.request("GET", f"/v1/conversations/{conversation['id']}")["success_count"] == 1


def test_editorial_session_returns_trusted_actor_identity(harness):
    harness.request("GET", "/v1/admin/session", expected=403)
    session = harness.request("GET", "/v1/admin/session", headers={"Authorization": "Bearer dev:qa-admin"})
    assert session["actor_id"] == Identity("qa-admin", frozenset()).id
    assert "reviewer" in session["roles"] and "mandarin_reviewer" not in session["roles"]


def test_restored_interrupted_conversation_preserves_failures_without_absence_penalty(harness, monkeypatch):
    import services.api.app.service as service

    harness.preferences(["speaking"], ai_consent=True)
    cycle = harness.cycle()
    conversation = harness.request("POST", "/v1/conversations", {"mode": "guided", "cycle_id": cycle["id"]})
    active_cycle = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert active_cycle["state"] == "active"
    assert active_cycle["revision"] == cycle["revision"] + 1
    assert (
        harness.request("POST", "/v1/conversations", {"mode": "guided", "cycle_id": cycle["id"]})
        == conversation
    )
    assert harness.request("GET", f"/v1/cycles/{cycle['id']}")["revision"] == active_cycle["revision"]
    for value in ("[incorrect] earlier attempt", "我喜欢看书。"):
        conversation = harness.request(
            "POST",
            f"/v1/conversations/{conversation['id']}/turns",
            {
                "expected_revision": conversation["revision"],
                "opportunity_id": conversation["opportunity_id"],
                "text": value,
            },
        )
    later = now() + timedelta(days=2)
    monkeypatch.setattr(service, "now", lambda: later)
    recovered = harness.request(
        "POST",
        f"/v1/conversations/{conversation['id']}/recover",
        {"expected_revision": conversation["revision"]},
    )
    assert (
        recovered["state"] == "paused"
        and recovered["success_count"] == 1
        and recovered["assessable_count"] == 2
    )
    assert harness.request("GET", f"/v1/cycles/{cycle['id']}")["state"] == "active"
    harness.request(
        "POST",
        f"/v1/conversations/{conversation['id']}/recover",
        {"expected_revision": conversation["revision"]},
        expected=409,
    )
    conversation = harness.request(
        "POST", f"/v1/conversations/{conversation['id']}/resume", {"expected_revision": recovered["revision"]}
    )
    assert conversation["state"] == "active"
    for value in ("我喜欢茶。", "我喜欢音乐。"):
        conversation = harness.request(
            "POST",
            f"/v1/conversations/{conversation['id']}/turns",
            {
                "expected_revision": conversation["revision"],
                "opportunity_id": conversation["opportunity_id"],
                "text": value,
            },
        )
    assert conversation["state"] == "completed" and conversation["success_count"] == 3
    assert conversation["assessable_count"] == 4
    completed = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert completed["results"][0]["score"] == {"numerator": 3, "denominator": 4}


def test_retention_preserves_guided_denominator_and_new_turn_text(harness, monkeypatch):
    import services.api.app.service as service
    from services.api.app.db import ConversationRow

    harness.preferences(["speaking"], ai_consent=True)
    cycle = harness.cycle()
    conversation = harness.request("POST", "/v1/conversations", {"mode": "guided", "cycle_id": cycle["id"]})
    for value in ("[incorrect] old failed utterance", "我喜欢看书。"):
        conversation = harness.request(
            "POST",
            f"/v1/conversations/{conversation['id']}/turns",
            {
                "expected_revision": conversation["revision"],
                "opportunity_id": conversation["opportunity_id"],
                "text": value,
            },
        )
    conversation = harness.request(
        "POST",
        f"/v1/conversations/{conversation['id']}/pause",
        {"expected_revision": conversation["revision"]},
    )
    later = now() + timedelta(days=35)
    with harness.app.state.sessions.begin() as session:
        expire_retained_data(session, clock=later)
    with harness.app.state.sessions() as session:
        state = session.get(ConversationRow, conversation["id"]).state
        assert len(state["turns"]) == 2
        assert all(not turn.get("text") for turn in state["turns"])
        assert [turn["evidence"]["outcome"] for turn in state["turns"]] == ["incorrect", "correct"]
    monkeypatch.setattr(service, "now", lambda: later)
    conversation = harness.request(
        "POST",
        f"/v1/conversations/{conversation['id']}/resume",
        {"expected_revision": conversation["revision"]},
    )
    conversation = harness.request(
        "POST",
        f"/v1/conversations/{conversation['id']}/turns",
        {
            "expected_revision": conversation["revision"],
            "opportunity_id": conversation["opportunity_id"],
            "text": "我喜欢茶。",
        },
    )
    with harness.app.state.sessions.begin() as session:
        expire_retained_data(session, clock=later + timedelta(days=1))
    with harness.app.state.sessions() as session:
        state = session.get(ConversationRow, conversation["id"]).state
        assert state["turns"][-1]["text"] == "我喜欢茶。"
    conversation = harness.request(
        "POST",
        f"/v1/conversations/{conversation['id']}/turns",
        {
            "expected_revision": conversation["revision"],
            "opportunity_id": conversation["opportunity_id"],
            "text": "我喜欢音乐。",
        },
    )
    assert conversation["state"] == "completed" and conversation["assessable_count"] == 4
    assert harness.request("GET", f"/v1/cycles/{cycle['id']}")["results"][0]["score"] == {
        "numerator": 3,
        "denominator": 4,
    }


def test_account_erasure_removes_cross_actor_support_notes(harness):
    from services.api.app.db import AuditRow

    harness.preferences(["writing"], ai_consent=True)
    submission = harness.writing(harness.cycle())
    report = harness.request(
        "POST",
        "/v1/reports",
        {"kind": "assessment", "resource_id": submission["assessment_id"], "reason": "Private quoted text"},
    )
    harness.request(
        "POST",
        f"/v1/admin/reports/{report['id']}/resolve",
        {"expected_revision": 0, "reason": "Operator repeats private quoted text"},
        headers={"Authorization": "Bearer dev:qa-admin"},
    )
    with harness.app.state.sessions.begin() as session:
        session.add(
            AuditRow(
                actor_id=Identity("qa-admin", frozenset()).id,
                action="assessment.note",
                resource_id=submission["assessment_id"],
                reason="Another private quote",
            )
        )
        ids = session.scalars(
            select(AuditRow.id).where(AuditRow.resource_id.in_([report["id"], submission["assessment_id"]]))
        ).all()
    harness.request("POST", "/v1/account/deletion")
    with harness.app.state.sessions() as session:
        rows = session.scalars(select(AuditRow).where(AuditRow.id.in_(ids))).all()
        assert rows and all(row.reason == "learner_data_erased" for row in rows)
        assert all(row.resource_id == "erased_learner_resource" for row in rows)


def test_audit_free_text_retention_applies_to_other_actors(harness):
    from services.api.app.db import AuditRow

    harness.preferences([])
    old_id, fresh_id = str(uuid4()), str(uuid4())
    with harness.app.state.sessions.begin() as session:
        session.add(
            AuditRow(
                id=old_id,
                actor_id="support-operator",
                action="report.resolve",
                resource_id="old-report",
                reason="old private quote",
                at=now() - timedelta(days=31),
            )
        )
        session.add(
            AuditRow(
                id=fresh_id,
                actor_id="support-operator",
                action="report.resolve",
                resource_id="fresh-report",
                reason="retained current note",
                at=now(),
            )
        )
        expire_retained_data(session)
    with harness.app.state.sessions() as session:
        assert session.get(AuditRow, old_id).reason == "retention_expired"
        assert session.get(AuditRow, fresh_id).reason == "retained current note"


def test_retention_uses_source_age_for_corrections_and_recent_receipts(harness):
    from copy import deepcopy

    harness.preferences(["speaking", "writing"], ai_consent=True)
    cycle = harness.cycle()
    conversation = harness.request("POST", "/v1/conversations", {"mode": "guided", "cycle_id": cycle["id"]})
    conversation = harness.request(
        "POST", f"/v1/conversations/{conversation['id']}/turns",
        {"expected_revision": conversation["revision"], "opportunity_id": conversation["opportunity_id"],
         "text": "喜欢 old source quote"},
    )
    old = now() - timedelta(days=31)
    with harness.app.state.sessions.begin() as session:
        state_row = session.get(ConversationRow, conversation["id"])
        state = deepcopy(state_row.state)
        state["turns"][0]["at"] = old.isoformat()
        state_row.state = state
    # The fresh response contains the old turn, like a day-29 end or resume.
    key = str(uuid4())
    body = {"expected_revision": conversation["revision"]}
    path = f"/v1/conversations/{conversation['id']}/end"
    snapshot = harness.request("POST", path, body, key=key)
    assert "old source quote" in json.dumps(snapshot)
    submission = harness.writing(cycle)
    with harness.app.state.sessions.begin() as session:
        writing = session.get(WritingRow, submission["id"])
        writing.created_at = old
        source = session.scalar(select(AssessmentRow).where(AssessmentRow.cycle_id == cycle["id"],
                                                             AssessmentRow.skill == "writing"))
        corrected = deepcopy(source.evidence) | {"model_version": "corrected-model", "prompt_version": "corrected-prompt",
                                                 "rubric_version": "corrected-rubric", "pipeline_version": "pipeline-2",
                                                 "feedback": "old source quote"}
        correction = AssessmentRow(account_id=source.account_id, cycle_id=source.cycle_id, skill="writing",
                                   revision=1, result=deepcopy(source.result), evidence=corrected)
        session.add(correction)
    with harness.app.state.sessions.begin() as session:
        expire_retained_data(session)
    assert harness.request("POST", path, body, key=key) == {
        "state": "receipt_expired", "effect_already_committed": True
    }
    with harness.app.state.sessions.begin() as session:
        correction = session.scalar(select(AssessmentRow).where(AssessmentRow.cycle_id == cycle["id"],
                                                                 AssessmentRow.skill == "writing",
                                                                 AssessmentRow.revision == 1))
        assert "old source quote" not in json.dumps(correction.evidence)
        assert [correction.evidence[k] for k in ("model_version", "prompt_version", "rubric_version", "pipeline_version")] == [
            "corrected-model", "corrected-prompt", "corrected-rubric", "pipeline-2"
        ]
        assert "old source quote" not in json.dumps(session.get(ConversationRow, conversation["id"]).state)
        assert session.get(OperationRow, (correction.account_id, key)).response["effect_already_committed"]
        result = deepcopy(correction.result)
        expire_retained_data(session, clock=now() + timedelta(days=31))
        assert correction.result == result
        assert correction.evidence["model_version"] == "corrected-model"


@pytest.mark.parametrize("action", ["inspect", "resolve"])
def test_support_report_access_serializes_with_learner_erasure(harness, action):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from time import monotonic, sleep
    from sqlalchemy import text
    from services.api.app.db import AuditRow, ReportRow
    from services.api.app.privacy import erase_account

    harness.preferences(["writing"], ai_consent=True)
    actor = Identity(harness.subject, frozenset())
    report_id = str(uuid4())
    with harness.app.state.sessions.begin() as session:
        session.add(ReportRow(id=report_id, account_id=actor.id, kind="assessment",
                              resource_id="synthetic-assessment", reason="private report quote"))
    started = Event()

    def support_access():
        started.set()
        headers = {"Authorization": "Bearer dev:qa-admin"}
        if action == "inspect":
            return harness.client.get(f"/v1/admin/reports/{report_id}", headers=headers)
        return harness.client.post(
            f"/v1/admin/reports/{report_id}/resolve", headers=headers | {"Idempotency-Key": str(uuid4())},
            json={"expected_revision": 0, "reason": "private support quote"},
        )

    with ThreadPoolExecutor(max_workers=1) as pool:
        with harness.app.state.sessions.begin() as session:
            session.scalar(select(Account).where(Account.id == actor.id).with_for_update())
            future = pool.submit(support_access)
            assert started.wait(5)
            deadline = monotonic() + 10
            while monotonic() < deadline:
                session.execute(text("SELECT pg_stat_clear_snapshot()"))
                waiting = session.scalar(text("""
                    SELECT count(*) FROM pg_stat_activity
                    WHERE datname = current_database() AND wait_event_type = 'Lock'
                      AND query ILIKE '%accounts%' AND pid <> pg_backend_pid()
                """))
                if waiting:
                    break
                sleep(0.02)
            assert waiting, "support request did not wait for the learner lock"
            erase_account(session, actor.id)
        assert future.result(timeout=10).status_code == 404
    with harness.app.state.sessions() as session:
        assert session.get(ReportRow, report_id) is None
        assert not session.scalars(select(AuditRow).where(AuditRow.resource_id == report_id)).all()


def test_expired_conversation_creation_receipt_preserves_only_resource_id(harness):
    harness.preferences(["speaking"], ai_consent=True)
    cycle = harness.cycle()
    key = str(uuid4())
    body = {"mode": "guided", "cycle_id": cycle["id"]}
    first = harness.request("POST", "/v1/conversations", body, key=key)
    with harness.app.state.sessions.begin() as session:
        expire_retained_data(session, clock=now() + timedelta(days=31))
        expire_retained_data(session, clock=now() + timedelta(days=32))
    replay = harness.request("POST", "/v1/conversations", body, key=key)
    assert replay == {"id": first["id"], "state": "receipt_expired", "effect_already_committed": True}
    with harness.app.state.sessions() as session:
        actor = Identity(harness.subject, frozenset())
        assert session.scalar(select(func.count()).select_from(ConversationRow).where(
            ConversationRow.account_id == actor.id
        )) == 1


def test_retention_waits_for_inflight_conversation_mutation(harness):
    from concurrent.futures import ThreadPoolExecutor
    from copy import deepcopy
    from threading import Event
    from time import monotonic, sleep
    from sqlalchemy import text

    harness.preferences(["speaking"], ai_consent=True)
    cycle = harness.cycle()
    conversation = harness.request("POST", "/v1/conversations", {"mode": "guided", "cycle_id": cycle["id"]})
    conversation = harness.request(
        "POST", f"/v1/conversations/{conversation['id']}/turns",
        {"expected_revision": conversation["revision"], "opportunity_id": conversation["opportunity_id"],
         "text": "喜欢 private source"},
    )
    actor = Identity(harness.subject, frozenset())
    started = Event()

    def sweep():
        started.set()
        with harness.app.state.sessions.begin() as session:
            expire_retained_data(session)

    with ThreadPoolExecutor(max_workers=1) as pool:
        with harness.app.state.sessions.begin() as session:
            session.scalar(select(Account).where(Account.id == actor.id).with_for_update())
            row = session.get(ConversationRow, conversation["id"])
            state = deepcopy(row.state)
            state["turns"][0]["at"] = (now() - timedelta(days=31)).isoformat()
            row.state = state
            future = pool.submit(sweep)
            assert started.wait(5)
            deadline = monotonic() + 10
            while monotonic() < deadline:
                session.execute(text("SELECT pg_stat_clear_snapshot()"))
                waiting = session.scalar(text("""
                    SELECT count(*) FROM pg_stat_activity
                    WHERE datname = current_database() AND wait_event_type = 'Lock'
                      AND query ILIKE '%accounts%' AND pid <> pg_backend_pid()
                """))
                if waiting:
                    break
                sleep(0.02)
            assert waiting, "retention did not wait for the in-flight mutation"
        future.result(timeout=10)
    with harness.app.state.sessions() as session:
        state = session.get(ConversationRow, conversation["id"]).state
        assert "private source" not in json.dumps(state)
