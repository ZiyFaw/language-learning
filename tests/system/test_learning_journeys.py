"""Product acceptance across real HTTP routes and PostgreSQL, using labeled demo data."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from fractions import Fraction
from itertools import combinations
from uuid import uuid4

import pytest

SKILLS = ("listening", "reading", "speaking", "writing")
SCOPES = [scope for size in range(5) for scope in combinations(SKILLS, size)]


@pytest.mark.parametrize("scope", SCOPES, ids=lambda value: "+".join(value) or "paused")
def test_all_module_selections_complete_with_canonical_scope(harness, scope):
    defaults = harness.request("GET", "/v1/preferences")
    assert defaults["enabled_modules"] == list(SKILLS)
    preferences = harness.preferences(scope, ai_consent=True, microphone_consent=True)
    cycle = harness.cycle()
    if not scope:
        assert cycle == {"state": "paused", "cycle": None, "score": None}
        plan = harness.request("GET", "/v1/study-plans")
        assert plan["state"] == "paused" and plan["work"] == []
        conversation = harness.request("POST", "/v1/conversations", {"mode": "free"})
        assert conversation["mode"] == "free" and conversation["cycle_id"] is None
        assert harness.request("GET", "/v1/progress")["skills"] == []
        return
    assert cycle["required_modules"] == list(scope)
    assert cycle["preference_revision"] == preferences["revision"]
    final = harness.finish(cycle)
    assert final["state"] == "completed"
    assert final["result"]["score_scope"] == list(scope)
    score = final["result"]["score"]
    assert Fraction(score["numerator"], score["denominator"]) == 1
    assert {r["skill"] for r in final["results"]} == set(scope)
    progress = harness.request("GET", "/v1/progress")
    assert {r["skill"] for r in progress["skills"]} == set(scope)
    assert all(r["review_count"] == 1 and r["status"] == "mastered" for r in progress["skills"])
    assert bool(progress["all_four_mastered_senses"]) == (len(scope) == 4)
    # Reading a completed result and retrying transport cannot create new review events.
    assert harness.request("GET", f"/v1/cycles/{cycle['id']}")["result"] == final["result"]
    assert harness.request("GET", "/v1/progress") == progress


def test_preferences_cannot_erase_failed_required_module(harness):
    harness.preferences(["listening", "reading"])
    cycle = harness.cycle()
    after_listening = harness.receptive(cycle, "listening", correct=False)
    assert after_listening["results"][0]["score"]["numerator"] == 0
    harness.preferences(["reading"])
    refreshed = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    conflict = harness.request(
        "POST",
        f"/v1/cycles/{cycle['id']}/resume",
        {
            "expected_revision": refreshed["revision"],
        },
        expected=409,
    )
    assert conflict["code"] == "cycle_scope_confirmation_required"
    resumed = harness.request(
        "POST",
        f"/v1/cycles/{cycle['id']}/resume",
        {
            "expected_revision": refreshed["revision"],
            "continue_original": True,
        },
    )
    assert resumed["required_modules"] == ["listening", "reading"]
    final = harness.receptive(cycle, "reading")
    assert final["state"] == "completed"
    assert final["result"]["score_scope"] == ["listening", "reading"]
    assert final["result"]["score"] == {"numerator": 1, "denominator": 2}
    assert final["result"]["classification"] == "medium"
    progress = harness.request("GET", "/v1/progress")
    listening = next(r for r in progress["skills"] if r["skill"] == "listening")
    assert not listening["active"] and listening["last_score"]["numerator"] == 0
    assert listening["due_at"] is not None and listening["review_count"] == 1


def test_postsubmit_assistance_keeps_original_failure_and_extra_practice(harness):
    harness.preferences(["reading"])
    cycle = harness.cycle()
    assets = sorted(cycle["assets"], key=lambda a: a["id"])
    first = harness.answer(harness.start_attempt(cycle, assets[0], 0), assets[0], correct=False)
    revealed = harness.request(
        "POST",
        f"/v1/attempts/{first['id']}/assistance",
        {
            "expected_revision": first["revision"],
        },
    )
    assert revealed["assisted"] and revealed["score"]["numerator"] == 0
    replacement = next(a for a in assets if a["id"] == revealed["replacement_asset_id"])
    extra = harness.answer(harness.start_attempt(cycle, replacement, 0), replacement)
    assert extra["canonical"] is False
    remaining = [a for a in assets if a["id"] not in {assets[0]["id"], replacement["id"]}]
    for slot, asset in enumerate(remaining[:2], start=1):
        harness.answer(harness.start_attempt(cycle, asset, slot), asset)
    final = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert final["result"]["score"] == {"numerator": 2, "denominator": 3}
    assert harness.request("GET", "/v1/progress")["skills"][0]["review_count"] == 1


def test_disable_and_reenable_preserves_due_state(harness):
    harness.preferences(["reading"])
    cycle = harness.cycle()
    harness.receptive(cycle, "reading", correct=False)
    original = harness.request("GET", "/v1/progress")["skills"][0]
    harness.preferences([])
    inactive = harness.request("GET", "/v1/progress")["skills"][0]
    assert inactive["active"] is False
    for key in ("card", "next_due", "last_assessed_at", "last_score", "review_count", "lapse_count"):
        assert inactive[key] == original[key]
    assert harness.request("GET", "/v1/study-plans")["work"] == []
    harness.preferences(["reading"])
    restored = harness.request("GET", "/v1/progress")["skills"][0]
    assert restored["active"] is True
    assert restored["next_due"] == original["next_due"] and restored["review_count"] == 1


def test_offline_atomic_preferences_conflict_and_idempotent_replay(harness):
    harness.request("GET", "/v1/preferences")
    stamp = datetime.now(timezone.utc).isoformat()
    operation = {
        "id": str(uuid4()),
        "device_id": "device-a",
        "kind": "preferences.update",
        "expected_revision": 0,
        "payload": {"enabled_modules": ["reading"]},
        "client_time": stamp,
    }
    body = {"operations": [operation]}
    first = harness.request("POST", "/v1/sync", body)
    assert first["acknowledgements"][0]["state"] == "acknowledged"
    replay = harness.request("POST", "/v1/sync", body)
    assert replay["acknowledgements"] == first["acknowledgements"]
    competing = operation | {
        "id": str(uuid4()),
        "device_id": "device-b",
        "payload": {"enabled_modules": ["speaking"]},
    }
    conflict = harness.request("POST", "/v1/sync", {"operations": [competing]})
    assert conflict["acknowledgements"][0]["state"] == "conflict"
    reused = operation | {"payload": {"enabled_modules": []}}
    key_conflict = harness.request("POST", "/v1/sync", {"operations": [reused]})
    assert key_conflict["acknowledgements"][0]["code"] == "idempotency_conflict"
    prefs = harness.request("GET", "/v1/preferences")
    assert prefs["enabled_modules"] == ["reading"] and prefs["revision"] == 1


def test_two_devices_concurrent_retry_commits_one_answer(harness):
    harness.preferences(["reading"])
    cycle = harness.cycle()
    assets = sorted(cycle["assets"], key=lambda a: a["id"])
    attempt = harness.start_attempt(cycle, assets[0], 0)
    body = {
        "expected_revision": attempt["revision"],
        "answers": [q["answer"] for q in assets[0]["questions"]],
    }
    key = str(uuid4())

    def send():
        return harness.client.post(
            f"/v1/attempts/{attempt['id']}/answers",
            json=body,
            headers=harness.headers | {"Idempotency-Key": key},
        )

    with ThreadPoolExecutor(max_workers=2) as executor:
        replies = list(executor.map(lambda _: send(), range(2)))
    assert [r.status_code for r in replies] == [200, 200]
    assert replies[0].json() == replies[1].json()
    for slot, asset in enumerate(assets[1:3], start=1):
        harness.answer(harness.start_attempt(cycle, asset, slot), asset)
    progress = harness.request("GET", "/v1/progress")["skills"][0]
    assert progress["review_count"] == 1 and len(progress["applied_episode_ids"]) == 1


def test_cross_learner_cycle_is_not_readable(harness):
    harness.preferences(["reading"])
    cycle = harness.cycle()
    denied = harness.request(
        "GET",
        f"/v1/cycles/{cycle['id']}",
        expected=404,
        headers={"Authorization": "Bearer dev:another-system-learner"},
    )
    assert denied["code"] == "not_found"


def test_two_independent_speaking_successes_then_end_is_not_mastery(harness):
    harness.preferences(["speaking"], ai_consent=True)
    cycle = harness.cycle()
    conversation = harness.speaking(cycle, turns=2)
    assert conversation["state"] == "incomplete" and conversation["success_count"] == 2
    final = harness.request("GET", f"/v1/cycles/{cycle['id']}")
    assert final["result"]["score"] == {"numerator": 2, "denominator": 3}
    assert final["result"]["mastered_skills"] == []
    assert harness.request("GET", "/v1/progress")["all_four_mastered_senses"] == []


def test_writing_timeout_retries_durably_and_commits_one_effect(harness):
    import asyncio
    from datetime import timedelta
    from packages.ai_adapters.types import ProviderUnavailable
    from services.api.app.db import JobRow, now
    from services.api.app.jobs import DatabaseJobStore
    from services.workers.writing import WritingWorker

    harness.preferences(["writing"], ai_consent=True)
    cycle = harness.cycle()
    submission = harness.request(
        "POST",
        "/v1/writing-submissions",
        {
            "cycle_id": cycle["id"],
            "text": "我喜欢茶，因为茶很好喝。",
        },
    )
    original = harness.ai.assess_writing

    async def unavailable(*args, **kwargs):
        raise ProviderUnavailable("deterministic fault injection")

    harness.ai.assess_writing = unavailable
    store = DatabaseJobStore(harness.app.state.sessions)
    worker = WritingWorker(store, harness.ai, worker_id="system-recovery")
    assert asyncio.run(worker.run_once()) is True
    pending = harness.request("GET", f"/v1/writing-submissions/{submission['id']}")
    assert pending["state"] == "pending" and pending["assessment"] is None
    assert harness.request("GET", f"/v1/cycles/{cycle['id']}")["result"] is None
    assert harness.request("GET", "/v1/progress")["skills"] == []
    # Advance the queue's retry clock without waiting for wall time.
    with harness.app.state.sessions.begin() as session:
        job = session.get(JobRow, submission["job_id"])
        assert job.state == "pending" and job.attempts == 1
        job.available_at = now() - timedelta(seconds=1)
    harness.ai.assess_writing = original
    assert asyncio.run(worker.run_once()) is True
    completed = harness.request("GET", f"/v1/writing-submissions/{submission['id']}")
    assert completed["state"] == "completed"
    assert asyncio.run(worker.run_once()) is False
    progress = harness.request("GET", "/v1/progress")["skills"][0]
    assert progress["review_count"] == 1


def test_export_and_deletion_remove_retained_learning_data(harness):
    harness.preferences(["reading"])
    cycle = harness.cycle()
    harness.receptive(cycle, "reading")
    exported = harness.request("GET", "/v1/account/export")
    assert len(exported["cycles"]) == 1 and len(exported["progress"]) == 1
    assert len(exported["attempts"]) == 3
    deleted = harness.request("POST", "/v1/account/deletion")
    assert deleted["state"] == "deleted"
    harness.request("GET", "/v1/account/export", expected=403)
    # The erased credential is revoked. Verify stored data independently instead of
    # recreating a learner session to inspect an empty account.
    from services.api.app.auth import Identity
    from services.api.app.privacy import export_account

    actor = Identity(harness.subject, frozenset())
    with harness.app.state.sessions() as session:
        after = export_account(session, actor.id)
    for key, value in after.items():
        if isinstance(value, list):
            assert value == [], key
