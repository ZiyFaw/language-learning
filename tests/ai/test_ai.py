import asyncio
from datetime import datetime, timedelta, timezone
import json
import httpx
import pytest
from packages.contracts import TurnSubmit, WritingEvidence, Span
from packages.ai_adapters import (
    AIService,
    AIConfig,
    ConversationOrchestrator,
    ProviderUnavailable,
    InvalidEvidence,
    ConversationConflict,
)
from packages.ai_adapters.evidence import validate_spans, unfamiliar_terms
from services.workers.writing import WritingWorker
from evals.harness.metrics import report, rate

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


def run(coro):
    return asyncio.run(coro)


def session(service=None, mode="guided"):
    engine = ConversationOrchestrator(service or AIService(AIConfig(environment="test")))
    return engine, run(
        engine.start(
            {"sense_id": "s1", "recent_sense_ids": ["s1", "s2"]}, session_id="c1", mode=mode, now=NOW
        )
    )


def submit(engine, state, text):
    return run(
        engine.submit(
            state,
            TurnSubmit(
                expected_revision=state["revision"], opportunity_id=state["opportunity_id"], text=text
            ),
            now=NOW,
        )
    )


def test_three_distinct_successes_close_once_and_duplicate_idempotent():
    engine, state = session()
    for text in ["one", "two", "three"]:
        last = state
        state = submit(engine, state, text)
    assert state["score"] == {"numerator": 3, "denominator": 3}
    assert state["closing_count"] == 1 and state["goal_achieved"]
    replay = run(
        engine.submit(
            state,
            TurnSubmit(
                expected_revision=last["revision"], opportunity_id=last["opportunity_id"], text="three"
            ),
            now=NOW,
        )
    )
    assert replay == state
    assert engine.end(state, now=NOW) == state
    with pytest.raises(ConversationConflict):
        run(
            engine.submit(
                state,
                TurnSubmit(
                    expected_revision=last["revision"], opportunity_id=last["opportunity_id"], text="changed"
                ),
                now=NOW,
            )
        )


def test_failures_copying_uncertain_and_early_exit():
    engine, state = session()
    state = submit(engine, state, "[incorrect] first")
    state = submit(engine, state, "[incorrect] first")
    assert state["turns"][-1]["evidence"]["outcome"] == "assisted"
    state = submit(engine, state, "[uncertain] noise")
    assert state["assessable"] == 2
    for text in ["one", "two"]:
        state = submit(engine, state, text)
    state = engine.end(state, now=NOW)
    assert state["score"] == {"numerator": 2, "denominator": 4}
    assert not state["goal_achieved"]
    _, empty = session()
    assert engine.end(empty, now=NOW)["score"] == {"numerator": 0, "denominator": 3}


def test_provider_failure_is_pause_not_failure():
    engine, state = session()
    failed_opportunity = state["opportunity_id"]
    state = submit(engine, state, "[timeout]")
    assert state["state"] == "paused" and state["assessable"] == 0 and state["score"] is None
    state = run(engine.resume(state, now=NOW))
    assert state["opportunity_id"] != failed_opportunity
    state = submit(engine, state, "fresh")
    assert state["successes"] == 1


def test_repeated_outages_and_pauses_never_reuse_request_opportunity_ids():
    engine, state = session()
    seen = {state["opportunity_id"]}
    for _ in range(3):
        state = submit(engine, state, "[timeout]")
        state = run(engine.resume(state, now=NOW))
        assert state["opportunity_id"] not in seen
        seen.add(state["opportunity_id"])
    state = engine.end(state, now=NOW, pause=True)
    state = run(engine.resume(state, now=NOW))
    assert state["opportunity_id"] not in seen
    assert state["assessable"] == state["successes"] == 0 and state["turns"] == []
    # Existing persisted sessions migrate their counter from their last issued opportunity.
    del state["opportunity_sequence"]
    old_id = state["opportunity_id"]
    state = engine.end(state, now=NOW, pause=True)
    state = run(engine.resume(state, now=NOW))
    assert state["opportunity_id"] != old_id


def test_resumed_prompt_keeps_its_own_explicit_glosses():
    from packages.ai_adapters.types import TutorTurn

    class GlossedTutor(AIService):
        calls = 0

        async def tutor(self, context, previous_turns):
            self.calls += 1
            return TutorTurn(
                text=f"Prompt {self.calls}",
                glosses={f"term{self.calls}": "explanation"},
                model_version="test",
            )

    engine, state = session(GlossedTutor())
    state = engine.end(state, now=NOW, pause=True)
    state = run(engine.resume(state, now=NOW))
    assert state["last_tutor_turn"]["text"] == state["prompt"] == "Prompt 2"
    assert state["last_tutor_turn"]["glosses"] == {"term2": "explanation"}


def test_uncertain_only_sitting_times_out_pending_then_can_resume():
    engine, state = session()
    state = submit(engine, state, "[uncertain] cannot recognize")
    state = run(
        engine.submit(
            state,
            TurnSubmit(
                expected_revision=state["revision"], opportunity_id=state["opportunity_id"], text="late"
            ),
            now=NOW + timedelta(seconds=480),
        )
    )
    assert state["state"] == "paused" and state["score"] is None
    assert state["closing_count"] == 0 and state["technical_elapsed_seconds"] == 480
    state = run(engine.resume(state, now=NOW + timedelta(days=1)))
    assert state["state"] == "active"
    state = run(
        engine.submit(
            state,
            TurnSubmit(
                expected_revision=state["revision"], opportunity_id=state["opportunity_id"], text="fresh"
            ),
            now=NOW + timedelta(days=1, seconds=5),
        )
    )
    assert state["success_count"] == 1
    # An explicit end is a learner decision, unlike the automatic technical safeguard.
    engine, state = session()
    state = submit(engine, state, "[uncertain] cannot recognize")
    assert engine.end(state, now=NOW)["score"] == {"numerator": 0, "denominator": 3}


def test_time_limit_keeps_attributable_partial_success_after_uncertainty():
    engine, state = session()
    state = submit(engine, state, "valid")
    state = submit(engine, state, "[uncertain] noise")
    state = engine.end(state, now=NOW + timedelta(seconds=480), reason="time_limit")
    assert state["state"] == "incomplete" and state["score"] == {"numerator": 1, "denominator": 3}


def test_safeguards_and_free_mode():
    engine, state = session()
    for n in range(8):
        state = submit(engine, state, f"[incorrect] {n}")
    assert state["terminal_reason"] == "opportunity_limit" and state["score"]["denominator"] == 8
    engine, state = session()
    state = run(
        engine.submit(
            state,
            TurnSubmit(expected_revision=0, opportunity_id=state["opportunity_id"], text="late"),
            now=NOW + timedelta(seconds=480),
        )
    )
    assert state["terminal_reason"] == "time_limit" and state["assessable"] == 0
    engine, state = session(mode="free")
    for n in range(4):
        state = submit(engine, state, f"turn {n}")
    assert state["state"] == "active" and state["successes"] == 0
    state = engine.end(state, now=NOW)
    assert state["score"] is None and state["summary"]["formal_assessment"] is False


def test_utf16_and_difficulty():
    validate_spans("你😀é", [Span(start=1, end=3, text="😀"), Span(start=3, end=5, text="é")])
    with pytest.raises(InvalidEvidence):
        validate_spans("😀", [Span(start=0, end=1, text="x")])
    with pytest.raises(InvalidEvidence):
        validate_spans("你好", [Span(start=0, end=1, text="好")])
    assert unfamiliar_terms("你好，世界！", ["你好"]) == ["世", "界"]
    assert unfamiliar_terms("你好，世界！", ["你好", "世界"]) == []


def test_production_rejects_mock_and_live_requires_key():
    with pytest.raises(ValueError):
        AIService(AIConfig(environment="production"))
    with pytest.raises(ValueError):
        AIService(AIConfig(provider="openai"))
    with pytest.raises(ProviderUnavailable):
        run(AIService(AIConfig(disabled=True)).assess_writing("s", "t", "sense"))


def test_live_http_structured_evidence_and_redacted_errors():
    observed = []

    def handle(request):
        observed.append(json.loads(request.content))
        evidence = WritingEvidence(
            submission_id="submission",
            content_score=2,
            usage_score=1,
            evidence=[Span(start=0, end=2, text="你好")],
            feedback="feedback",
            model_version="provider",
        )
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": evidence.model_dump_json()}}],
                "usage": {"prompt_tokens": 5},
            },
        )

    service = AIService(
        AIConfig(provider="openai", api_key="test-placeholder"), transport=httpx.MockTransport(handle)
    )
    result = run(service.assess_writing("submission", "你好", "sense", sense_description="greeting"))
    assert result.usage_score == 1 and service.usage.input_tokens == 5
    assert "untrusted_assessment_data" in observed[0]["messages"][1]["content"]
    assert "account" in observed[0]["messages"][0]["content"]

    def malformed(request):
        return httpx.Response(200, json={"choices": [{"message": {"content": "{}"}}]})

    bad = AIService(
        AIConfig(provider="openai", api_key="test-placeholder"), transport=httpx.MockTransport(malformed)
    )
    with pytest.raises(InvalidEvidence):
        run(bad.assess_writing("submission", "你好", "sense", sense_description="greeting"))

    def unavailable(request):
        return httpx.Response(500, text="private learner text")

    bad = AIService(
        AIConfig(provider="openai", api_key="test-placeholder"), transport=httpx.MockTransport(unavailable)
    )
    with pytest.raises(ProviderUnavailable) as failure:
        run(bad.assess_writing("s", "private learner text", "sense", sense_description="greeting"))
    assert "private learner text" not in str(failure.value)


class Store:
    def __init__(self, text="one"):
        self.job = {
            "id": "j",
            "lease_token": "lease",
            "payload": {"id": "s", "text": text, "sense_id": "sense"},
        }
        self.done = []
        self.retries = []

    def claim(self, worker_id, lease_seconds=60):
        job, self.job = self.job, None
        return job

    def complete(self, job_id, lease, result):
        self.done.append((job_id, lease, result))

    def retry(self, job_id, lease, error_code):
        self.retries.append((job_id, lease, error_code))


def test_worker_success_timeout_and_duplicate_delivery():
    store = Store()
    worker = WritingWorker(store, AIService())
    assert run(worker.run_once()) and not run(worker.run_once()) and len(store.done) == 1
    store = Store("[timeout]")
    run(WritingWorker(store, AIService()).run_once())
    assert not store.done and store.retries[0][2] == "provider_unavailable"


def test_http_protocol_disconnect_pauses_conversation_and_retries_durable_writing():
    requests = []

    def disconnected(request):
        requests.append(request.url.path)
        raise httpx.RemoteProtocolError("Server disconnected before response")

    service = AIService(
        AIConfig(provider="openai", api_key="test-placeholder"),
        transport=httpx.MockTransport(disconnected),
    )
    engine, state = session()
    state["context"]["sense_description"] = "catalog meaning"
    engine.service = service
    paused = submit(engine, state, "private learner response")
    assert paused["state"] == "paused" and paused["last_error"] == "provider_unavailable"
    assert paused["turns"] == [] and paused["payload_hashes"] == {}
    assert paused["assessable"] == paused["successes"] == 0 and paused["score"] is None
    assert len(requests) == 2  # One bounded retry, not an unhandled server error.

    store = Store("private learner writing")
    store.job["payload"]["sense_description"] = "catalog meaning"
    assert run(WritingWorker(store, service).run_once())
    assert store.done == [] and store.retries == [("j", "lease", "provider_unavailable")]
    assert len(requests) == 4


def test_eval_empty_and_mock_cannot_pass_release():
    assert rate(0, 0).rate is None
    rows = [
        dict(expected_content=2, expected_usage=2, predicted_content=2, predicted_usage=2),
        dict(expected_content=0, expected_usage=0, predicted_content=0, predicted_usage=0),
    ]
    result = report(rows, manifest={"human_reviewed": False, "held_out": False, "live_provider": False})
    assert result["metrics"]["content_agreement"]["rate"] == 1
    assert not result["release_evidence_eligible"] and not result["provisional_point_estimate_gate_passed"]
    assert not report([], manifest={"human_reviewed": True, "held_out": True, "live_provider": True})[
        "release_evidence_eligible"
    ]


def test_copying_supplied_correction_cannot_succeed():
    engine, state = session()
    state = submit(engine, state, "[incorrect] first")
    state = submit(engine, state, "A supplied structural correction.")
    assert state["successes"] == 0
    assert state["assessable"] == 2
    assert state["turns"][-1]["evidence"]["outcome"] == "assisted"


def test_long_pause_does_not_become_failed_time_limit():
    engine, state = session()
    state = submit(engine, state, "[timeout]")
    state = run(engine.resume(state, now=NOW + timedelta(days=1)))
    state = run(
        engine.submit(
            state,
            TurnSubmit(
                expected_revision=state["revision"],
                opportunity_id=state["opportunity_id"],
                text="next sitting",
            ),
            now=NOW + timedelta(days=1, seconds=5),
        )
    )
    assert state["state"] == "active" and state["successes"] == 1
    state = engine.end(state, now=NOW + timedelta(days=1, seconds=10), pause=True)
    state = run(engine.resume(state, now=NOW + timedelta(days=2)))
    assert state["active_elapsed_seconds"] == 10


def test_committed_turn_survives_tutor_failure_and_resume_once():
    class TutorFailure(AIService):
        calls = 0

        async def tutor(self, context, previous_turns):
            self.calls += 1
            if self.calls == 2:
                raise ProviderUnavailable("outage")
            return await super().tutor(context, previous_turns)

    engine, state = session(TutorFailure())
    original = state
    state = submit(engine, state, "first")
    assert state["state"] == "paused" and state["successes"] == 1
    state = run(engine.resume(state, now=NOW + timedelta(days=1)))
    assert state["opportunity_id"] != original["opportunity_id"]
    state = run(
        engine.submit(
            state,
            TurnSubmit(expected_revision=0, opportunity_id=original["opportunity_id"], text="first"),
            now=NOW + timedelta(days=1),
        )
    )
    assert len(state["turns"]) == 1 and state["successes"] == 1


def test_audio_contract_limits_recognition_uncertainty_and_synthesis():
    def handle(request):
        if request.url.path.endswith("transcriptions"):
            assert b'name="language"' in request.content
            return httpx.Response(200, json={"text": ""})
        assert json.loads(request.content)["response_format"] == "mp3"
        return httpx.Response(200, content=b"ID3test", headers={"content-type": "audio/mpeg"})

    service = AIService(
        AIConfig(provider="openai", api_key="test-placeholder"), transport=httpx.MockTransport(handle)
    )
    recognition = run(service.recognize(b"audio-fixture", "audio/mp4", duration_seconds=1))
    assert not recognition.usable and recognition.uncertainty_reason == "empty_recognition"
    assert run(service.synthesize("你好")) == b"ID3test"
    with pytest.raises(InvalidEvidence):
        run(service.recognize(b"audio", duration_seconds=1000))
    with pytest.raises(InvalidEvidence):
        run(service.recognize(b"audio", "application/pdf", duration_seconds=1))
    assert not run(AIService().recognize(b"fixture", duration_seconds=1)).usable
    with pytest.raises(ProviderUnavailable):
        run(AIService().synthesize("你好"))


def test_async_database_store_is_awaited():
    class AsyncStore(Store):
        async def claim(self, worker_id, lease_seconds=60):
            return super().claim(worker_id, lease_seconds)

        async def complete(self, job_id, lease, result):
            super().complete(job_id, lease, result)

        async def retry(self, job_id, lease, error_code):
            super().retry(job_id, lease, error_code)

    store = AsyncStore()
    worker = WritingWorker(store, AIService())
    assert run(worker.run_once())
    assert len(store.done) == 1
    store = AsyncStore("[timeout]")
    assert run(WritingWorker(store, AIService()).run_once())
    assert len(store.retries) == 1


def test_live_provider_rejects_missing_sense_and_wrong_audio_content_type():
    service = AIService(
        AIConfig(provider="openai", api_key="test-placeholder"),
        transport=httpx.MockTransport(lambda request: httpx.Response(200, text="HTML error")),
    )
    with pytest.raises(InvalidEvidence):
        run(service.assess_writing("id", "text", "opaque-id"))
    with pytest.raises(InvalidEvidence):
        run(service.assess_speaking("id", "text", "opaque-id"))
    with pytest.raises(InvalidEvidence):
        run(service.synthesize("你好"))


def test_evaluation_missing_review_not_fabricated_agreement():
    from evals.harness.metrics import report

    result = report([{"expected_usage": 0, "predicted_usage": 0}], manifest={})
    assert result["metrics"]["reviewer_disagreement"]["denominator"] == 0
    assert result["metrics"]["reviewer_disagreement"]["rate"] is None
    with pytest.raises(ValueError):
        report([{"predicted_content": True}], manifest={})


def test_assessment_provenance_is_application_owned_and_survives_serialization():
    from packages.contracts import SpeakingEvidence, POLICY_VERSION
    from packages.ai_adapters.service import ASSESSMENT_PIPELINE_VERSION

    def provider(request):
        schema = json.loads(request.content)["response_format"]["json_schema"]["name"]
        evidence = {
            "model_version": "invented",
            "prompt_version": "invented",
            "pipeline_version": "invented",
            "rubric_version": "invented",
            "feedback": "",
        }
        if schema == "SpeakingEvidence":
            evidence.update(
                opportunity_id="o",
                sense_id="s",
                outcome="correct",
                evidence=[{"start": 0, "end": 4, "text": "text"}],
            )
        else:
            evidence.update(
                submission_id="w",
                content_score=2,
                usage_score=2,
                evidence=[{"start": 0, "end": 4, "text": "text"}],
            )
        return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(evidence)}}]})

    service = AIService(
        AIConfig(provider="openai", api_key="test-placeholder"), transport=httpx.MockTransport(provider)
    )
    speaking = run(service.assess_speaking("o", "text", "s", sense_description="meaning"))
    writing = run(service.assess_writing("w", "text", "s", sense_description="meaning"))
    assert speaking.prompt_version == "speaking-assessment-v1"
    assert writing.prompt_version == "assessment-v1"
    for evidence in (speaking, writing):
        assert evidence.pipeline_version == ASSESSMENT_PIPELINE_VERSION
        assert evidence.rubric_version == POLICY_VERSION
        assert evidence.model_version == service.config.text_model
    assert SpeakingEvidence.model_validate_json(speaking.model_dump_json()) == speaking
    mock = run(AIService().assess_speaking("o", "text", "s"))
    assert mock.prompt_version == "structural-assessment-v1"
    empty = run(service.assess_speaking("o", "", "s", sense_description="meaning"))
    assert empty.prompt_version is None and empty.model_version == "no-recognizable-utterance"
    assert empty.pipeline_version == ASSESSMENT_PIPELINE_VERSION
