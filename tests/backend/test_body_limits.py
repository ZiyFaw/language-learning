"""Raw ASGI tests prove rejected bodies never reach request handlers."""

import asyncio
import json

from services.api.app.body_limits import BodyLimitMiddleware


def exchange(chunks, *, path="/v1/admin/catalog/import", headers=(), limit=8, audio_limit=16):
    called = []
    consumed = []
    responses = []
    messages = iter(chunks)

    async def application(scope, receive, send):
        called.append(True)
        body = b""
        while True:
            message = await receive()
            body += message.get("body", b"")
            if not message.get("more_body", False):
                break
        called.append(body)
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})

    async def receive():
        message = next(messages)
        consumed.append(message)
        return message

    async def send(message):
        responses.append(message)

    asyncio.run(
        BodyLimitMiddleware(application, json_limit=limit, audio_limit=audio_limit)(
            {"type": "http", "path": path, "headers": list(headers)}, receive, send
        )
    )
    return called, consumed, responses


def test_declared_oversized_request_is_rejected_before_read_or_handler():
    called, consumed, responses = exchange([], headers=[(b"content-length", b"9")])
    assert called == [] and consumed == []
    assert responses[0]["status"] == 413
    assert json.loads(responses[1]["body"])["code"] == "request_body_too_large"


def test_chunked_request_cannot_allocate_unbounded_body_or_mutate():
    called, consumed, responses = exchange(
        [
            {"type": "http.request", "body": b"12345", "more_body": True},
            {"type": "http.request", "body": b"6789", "more_body": True},
            {"type": "http.request", "body": b"never read", "more_body": False},
        ]
    )
    assert called == [] and len(consumed) == 2
    assert responses[0]["status"] == 413


def test_false_small_declared_length_does_not_bypass_cumulative_limit():
    called, _, responses = exchange(
        [{"type": "http.request", "body": b"123456789"}], headers=[(b"content-length", b"1")]
    )
    assert called == [] and responses[0]["status"] == 413


def test_audio_has_own_bounded_limit_and_preserves_exact_chunks():
    chunks = [
        {"type": "http.request", "body": b"12345678", "more_body": True},
        {"type": "http.request", "body": b"abcdefgh", "more_body": False},
    ]
    for path in ("/v1/admin/media", "/v1/conversations/id/audio", "/v1/diagnostic/id/audio"):
        called, _, responses = exchange(chunks, path=path)
        assert called == [True, b"12345678abcdefgh"] and responses[0]["status"] == 200
    called, _, responses = exchange(chunks, path="/v1/conversations/id/turns")
    assert not called and responses[0]["status"] == 413


def test_invalid_duplicate_content_lengths_and_disconnect_do_not_reach_handler():
    for headers in ([(b"content-length", b"-1")], [(b"content-length", b"1"), (b"content-length", b"2")]):
        called, consumed, responses = exchange([], headers=headers)
        assert called == [] and consumed == [] and responses[0]["status"] == 400
    called, _, responses = exchange([{"type": "http.disconnect"}])
    assert called == [] and responses == []


def test_many_tiny_chunks_are_coalesced_within_byte_limit():
    chunks = [{"type": "http.request", "body": b"a", "more_body": index < 7} for index in range(8)]
    called, _, responses = exchange(chunks)
    assert called == [True, b"aaaaaaaa"] and responses[0]["status"] == 200
    called, consumed, responses = exchange([], headers=[(b"content-length", b"9" * 5000)])
    assert not called and not consumed and responses[0]["status"] == 413
