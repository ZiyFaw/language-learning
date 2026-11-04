"""Regression gates for canonical policy integration after corrections and later reviews."""

from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from services.api.app.auth import Identity
from services.api.app.db import AssessmentRow, ReviewRow


def _assessment(harness, cycle_id, skill):
    with harness.app.state.sessions() as session:
        rows = session.scalars(
            select(AssessmentRow).where(AssessmentRow.cycle_id == cycle_id, AssessmentRow.skill == skill)
        ).all()
        return max(rows, key=lambda row: row.revision).id


def _report(harness, assessment_id):
    return harness.request(
        "POST",
        "/v1/reports",
        {
            "kind": "assessment",
            "resource_id": assessment_id,
            "reason": "Structural regression dispute",
        },
    )


def test_correcting_writing_replays_sibling_cycle_qualifications_once(harness):
    harness.preferences(["listening", "reading", "speaking", "writing"], ai_consent=True)
    harness.ai.config.mock_writing_scores = (0, 0)
    cycle = harness.cycle()
    harness.receptive(cycle, "listening")
    harness.receptive(cycle, "reading")
    harness.speaking(cycle)
    submission = harness.writing(cycle)
    initial = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert initial["result"]["score"] == {"numerator": 3, "denominator": 4}
    assert initial["result"]["mastered_skills"] == []
    report = _report(harness, _assessment(harness, cycle["id"], "writing"))
    correction = submission["assessment"] | {"content_score": 2, "usage_score": 2}
    harness.request(
        "POST",
        f"/v1/admin/reports/{report['id']}/resolve",
        {
            "expected_revision": 0,
            "reason": "Corrected both dimensions after evidence review",
            "corrected_evidence": correction,
        },
        headers={"Authorization": "Bearer dev:qa-admin"},
    )
    final = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert final["result"]["score"] == {"numerator": 1, "denominator": 1}
    progress = harness.request("GET", "/v1/progress")
    assert progress["all_four_mastered_senses"] == ["demo-like-sense"]
    assert all(row["status"] == "mastered" and row["review_count"] == 1 for row in progress["skills"])
    assert all(row["next_due"] is None and row["lapse_count"] == 0 for row in progress["skills"])
    with harness.app.state.sessions() as session:
        events = session.scalars(select(ReviewRow).where(ReviewRow.cycle_id == cycle["id"])).all()
        for skill in cycle["required_modules"]:
            history = sorted(
                (row for row in events if row.skill == skill), key=lambda row: row.observation["revision"]
            )
            assert len(history) == 2
            assert history[0].observation["mastery_qualified"] is False
            assert history[1].observation["mastery_qualified"] is True
            assert history[1].observation["supersedes_id"] == history[0].id
            assert history[1].at == history[0].at


def test_invalidated_required_result_reopens_entire_cycle_scope(harness):
    harness.preferences(["listening", "reading", "speaking", "writing"], ai_consent=True)
    cycle = harness.cycle()
    assert harness.finish(cycle)["result"]["classification"] == "mastered"
    report = _report(harness, _assessment(harness, cycle["id"], "writing"))
    harness.request(
        "POST",
        f"/v1/admin/reports/{report['id']}/resolve",
        {
            "expected_revision": 0,
            "reason": "Evidence did not support the submitted grade",
            "invalidate": True,
        },
        headers={"Authorization": "Bearer dev:qa-admin"},
    )
    final = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert final["state"] == "pending" and final["result"] is None
    assert final["required_modules"] == cycle["required_modules"]
    progress = harness.request("GET", "/v1/progress")
    assert progress["selected_mastered_senses"] == progress["all_four_mastered_senses"] == []
    states = {row["skill"]: row for row in progress["skills"]}
    assert states["writing"]["review_count"] == 0 and states["writing"]["status"] == "unassessed"
    assert all(states[skill]["review_count"] == 1 for skill in ("listening", "reading", "speaking"))


def test_subsequent_review_uses_fsrs_instead_of_initial_cycle_days(harness, monkeypatch):
    import services.api.app.service as service

    harness.preferences(["reading"])
    cycle = harness.cycle()
    harness.receptive(cycle, "reading", correct=False)
    first = harness.request("GET", "/v1/progress")["skills"][0]
    first_due = datetime.fromisoformat(first["next_due"])
    later = first_due + timedelta(seconds=1)
    monkeypatch.setattr(service, "now", lambda: later.astimezone(timezone.utc))
    preferences = harness.request("GET", "/v1/preferences")
    review = harness.request(
        "POST",
        "/v1/cycles",
        {
            "sense_id": "demo-like-sense",
            "expected_preference_revision": preferences["revision"],
            "review_skill": "reading",
        },
    )
    assert review["id"] != cycle["id"] and review["required_modules"] == ["reading"]
    assets = sorted(review["assets"], key=lambda asset: asset["id"])
    for slot, asset in enumerate(assets[:3]):
        attempt = harness.start_attempt(review, asset, slot)
        answers = [question["answer"] for question in asset["questions"]]
        answers[-1] = (answers[-1] + 1) % len(asset["questions"][-1]["options"])
        harness.request(
            "POST",
            f"/v1/attempts/{attempt['id']}/answers",
            {
                "expected_revision": attempt["revision"],
                "answers": answers,
            },
        )
    state = harness.request("GET", "/v1/progress")["skills"][0]
    assert state["review_count"] == 2
    assert datetime.fromisoformat(state["next_due"]) == datetime.fromisoformat(state["card"]["due"])
    assert datetime.fromisoformat(state["next_due"]) != later + timedelta(days=3)
    actor = Identity(harness.subject, frozenset())
    with harness.app.state.sessions() as session:
        events = session.scalars(select(ReviewRow).where(ReviewRow.account_id == actor.id)).all()
        first_event = next(row for row in events if row.cycle_id == cycle["id"])
        review_event = next(row for row in events if row.cycle_id == review["id"])
        assert first_event.observation["initial_cycle"] is True
        assert review_event.observation["initial_cycle"] is False


def test_quote_expiry_preserves_corrected_replay_and_later_invalidation(harness):
    """Content erasure cannot alter scores or prevent outcome-only review replay."""
    from services.api.app.db import ProgressRow, WritingRow, now
    from services.api.app.privacy import expire_retained_data
    from services.api.app.service import replay_progress

    harness.preferences(["listening", "reading", "speaking", "writing"], ai_consent=True)
    harness.ai.config.mock_writing_scores = (0, 0)
    cycle = harness.cycle()
    harness.receptive(cycle, "listening")
    harness.receptive(cycle, "reading")
    harness.speaking(cycle)
    submission = harness.writing(cycle)
    report = _report(harness, _assessment(harness, cycle["id"], "writing"))
    correction = submission["assessment"] | {"content_score": 2, "usage_score": 2}
    harness.request(
        "POST",
        f"/v1/admin/reports/{report['id']}/resolve",
        {
            "expected_revision": 0,
            "reason": "Reviewed structural outcome correction before expiry",
            "corrected_evidence": correction,
        },
        headers={"Authorization": "Bearer dev:qa-admin"},
    )
    final = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert final["result"]["score"] == {"numerator": 1, "denominator": 1}
    actor = Identity(harness.subject, frozenset())
    expiry_clock = now() + timedelta(days=35)
    with harness.app.state.sessions.begin() as session:
        original_states = {
            row.skill: row.state
            for row in session.scalars(select(ProgressRow).where(ProgressRow.account_id == actor.id))
        }
        original_events = {
            row.id: row.observation
            for row in session.scalars(select(ReviewRow).where(ReviewRow.cycle_id == cycle["id"]))
        }
        expire_retained_data(session, clock=expiry_clock)
    with harness.app.state.sessions.begin() as session:
        assert session.get(WritingRow, submission["id"]).text is None
        assessments = session.scalars(
            select(AssessmentRow).where(AssessmentRow.cycle_id == cycle["id"])
        ).all()
        for row in assessments:
            if row.skill == "writing":
                assert row.evidence["evidence"] == []
                assert row.evidence["feedback"] == ""
                assert row.evidence["model_version"] == correction["model_version"]
                assert row.evidence["prompt_version"] == correction["prompt_version"]
                assert row.evidence["pipeline_version"] == correction["pipeline_version"]
            else:
                assert row.evidence == {}
        retained_events = {
            row.id: row.observation
            for row in session.scalars(select(ReviewRow).where(ReviewRow.cycle_id == cycle["id"]))
        }
        assert retained_events == original_events
        for skill in cycle["required_modules"]:
            replay_progress(session, actor.id, cycle["sense_id"], skill)
        session.flush()
        rebuilt = {
            row.skill: row.state
            for row in session.scalars(select(ProgressRow).where(ProgressRow.account_id == actor.id))
        }
        assert rebuilt == original_states
    assert harness.request("GET", f"/v1/cycles/{cycle['id']}") == final

    # Expired quotes cannot be regraded, but a disputed outcome may still be invalidated.
    report = _report(harness, _assessment(harness, cycle["id"], "writing"))
    harness.request(
        "POST",
        f"/v1/admin/reports/{report['id']}/resolve",
        {
            "expected_revision": 0,
            "reason": "Cannot reassess an expired submission",
            "corrected_evidence": correction,
        },
        expected=422,
        headers={"Authorization": "Bearer dev:qa-admin"},
    )
    harness.request(
        "POST",
        f"/v1/admin/reports/{report['id']}/resolve",
        {
            "expected_revision": 0,
            "reason": "Withdraw unsupported structural assessment",
            "invalidate": True,
        },
        headers={"Authorization": "Bearer dev:qa-admin"},
    )
    pending = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert pending["required_modules"] == cycle["required_modules"]
    assert pending["state"] == "pending" and pending["result"] is None
    progress = harness.request("GET", "/v1/progress")
    assert progress["selected_mastered_senses"] == progress["all_four_mastered_senses"] == []
    states = {row["skill"]: row for row in progress["skills"]}
    assert states["writing"]["review_count"] == 0 and states["writing"]["status"] == "unassessed"
    assert all(states[skill]["review_count"] == 1 for skill in ("listening", "reading", "speaking"))
    with harness.app.state.sessions.begin() as session:
        expire_retained_data(session, clock=expiry_clock)
    assert harness.request("GET", "/v1/progress") == progress
