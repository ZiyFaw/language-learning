import asyncio
from datetime import datetime, timedelta, timezone
import json

from packages.ai_adapters import AIService, ConversationOrchestrator
from packages.ai_adapters.retention import redact_conversation
from packages.contracts import TurnSubmit


NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


def run(coro):
    return asyncio.run(coro)


def start():
    engine = ConversationOrchestrator(AIService())
    context = {
        "sense_id": "sense",
        "sense_description": "catalog meaning",
        "allowed_vocabulary": ["喝"],
        "interests": ["private interest"],
    }
    return engine, run(engine.start(context, session_id="session", now=NOW))


def submit(engine, state, text, clock=NOW):
    return run(
        engine.submit(
            state,
            TurnSubmit(
                expected_revision=state["revision"], opportunity_id=state["opportunity_id"], text=text
            ),
            now=clock,
        )
    )


def test_crash_recovery_excludes_absence_but_keeps_acknowledged_activity_and_failures():
    engine, state = start()
    state = submit(engine, state, "[incorrect] first", NOW + timedelta(seconds=30))
    state = submit(engine, state, "independent one", NOW + timedelta(seconds=60))
    state = engine.recover(state, now=NOW + timedelta(days=2))
    assert state["state"] == "paused" and state["score"] is None
    assert state["active_elapsed_seconds"] == 60
    assert engine.recover(state, now=NOW + timedelta(days=2)) == state
    state = run(engine.resume(state, now=NOW + timedelta(days=2)))
    state = submit(engine, state, "independent two", NOW + timedelta(days=2, seconds=1))
    state = submit(engine, state, "independent three", NOW + timedelta(days=2, seconds=2))
    assert state["score"] == {"numerator": 3, "denominator": 4}


def test_redaction_preserves_failures_and_assisted_repeat_protection_without_raw_text():
    engine, state = start()
    state = submit(engine, state, "[incorrect] private utterance")
    state = submit(engine, state, "independent private response")
    state = engine.end(state, now=NOW, pause=True)
    old_hashes = state["payload_hashes"]
    state = redact_conversation(state, NOW + timedelta(days=1))
    retained = json.dumps(state)
    assert "private utterance" not in retained and "independent private response" not in retained
    assert "A supplied structural correction" not in retained and "private interest" not in retained
    assert state["context"]["sense_description"] == "catalog meaning"
    assert state["payload_hashes"] == old_hashes
    assert state["successes"] == 1 and state["assessable"] == 2
    assert redact_conversation(state, NOW + timedelta(days=1)) == state
    state = run(engine.resume(state, now=NOW + timedelta(days=31)))
    state = submit(engine, state, "A supplied structural correction.", NOW + timedelta(days=31))
    assert state["turns"][-1]["evidence"]["outcome"] == "assisted"
    state = submit(engine, state, "fresh independent answer", NOW + timedelta(days=31))
    state = redact_conversation(state, NOW + timedelta(days=2))
    assert state["turns"][-1]["text"] == "fresh independent answer"
    assert state["prompt"] and state["last_tutor_turn"]
    state = submit(engine, state, "another fresh answer", NOW + timedelta(days=31))
    assert state["score"] == {"numerator": 3, "denominator": 5}


def test_current_conversation_redaction_is_noop_and_old_active_session_is_recoverable():
    engine, state = start()
    assert redact_conversation(state, NOW - timedelta(days=30)) == state
    state = submit(engine, state, "private response", NOW + timedelta(seconds=60))
    del state["last_observed_at"]  # Compatibility with states stored before the recovery field.
    del state["turns"][0]["utterance_fingerprint"]
    state = redact_conversation(state, NOW + timedelta(days=1))
    assert state["state"] == "paused" and state["active_elapsed_seconds"] == 60
    assert state["turns"][0]["utterance_fingerprint"] and not state["turns"][0]["text"]
    state = run(engine.resume(state, now=NOW + timedelta(days=31)))
    state = submit(engine, state, "private response", NOW + timedelta(days=31))
    assert state["turns"][-1]["evidence"]["outcome"] == "assisted"


def test_free_summary_expires_quotes_but_preserves_observed_sense_history():
    engine = ConversationOrchestrator(AIService())
    state = run(
        engine.start(
            {"sense_catalog": {"drink": {"forms": ["喝"], "description": "drink"}}},
            session_id="free",
            mode="free",
            now=NOW,
        )
    )
    state = submit(engine, state, "我喝水[incorrect]")
    state = engine.end(state, now=NOW)
    state = redact_conversation(state, NOW + timedelta(days=1))
    assert "我喝水" not in json.dumps(state, ensure_ascii=False)
    assert state["summary"]["sense_ids"] == ["drink"]
    assert state["summary"]["corrections"] == []
    assert state["summary"]["observations"][0]["evidence_retention_expired"]
    assert "evidence" not in state["summary"]["observations"][0]
    assert not state["summary"]["feedback_pending"]
    assert state["score"] is None


def test_expired_uncertain_evidence_keeps_version_refs_without_provider_free_text():
    engine, state = start()
    state = submit(engine, state, "[uncertain] private response")
    evidence = state["turns"][0]["evidence"]
    evidence["uncertainty_reason"] = "Unable to understand: private response"
    evidence["rubric_version"] = "historical-rubric"
    evidence["prompt_version"] = "historical-prompt"
    evidence["pipeline_version"] = "historical-pipeline"
    evidence["extra_provider_comment"] = "private response"
    expected_versions = {
        key: evidence[key]
        for key in ("rubric_version", "model_version", "prompt_version", "pipeline_version")
    }
    redacted = redact_conversation(state, NOW + timedelta(days=1))
    retained = redacted["turns"][0]["evidence"]
    assert "private response" not in json.dumps(redacted)
    assert {key: retained[key] for key in expected_versions} == expected_versions
    assert retained["outcome"] == "uncertain" and retained["uncertainty_reason"] is None
    assert redacted["assessable"] == 0 and redacted["successes"] == 0
    assert redacted["score"] is None
    assert redact_conversation(redacted, NOW + timedelta(days=1)) == redacted
