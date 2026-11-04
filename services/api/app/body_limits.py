"""Bound request memory before parsing, authentication dependencies, or application effects."""

import json
import re
from uuid import uuid4

_AUDIO_PATH = re.compile(r"^/v1/(?:admin/media|(?:conversations|diagnostic)/[^/]+/audio)$")


class BodyLimitMiddleware:
    def __init__(self, app, *, json_limit=2_000_000, audio_limit=8_000_000):
        if json_limit <= 0 or audio_limit <= 0:
            raise ValueError("Request body limits must be positive")
        self.app = app
        self.json_limit = json_limit
        self.audio_limit = audio_limit

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        limit = self.audio_limit if _AUDIO_PATH.fullmatch(scope.get("path", "")) else self.json_limit
        lengths = [value for name, value in scope.get("headers", []) if name.lower() == b"content-length"]
        if lengths:
            if len(set(lengths)) != 1 or not lengths[0].isdigit():
                return await self.reject(send, 400, "invalid_content_length")
            length = lengths[0].lstrip(b"0") or b"0"
            maximum = str(limit).encode()
            if len(length) > len(maximum) or (len(length) == len(maximum) and length > maximum):
                return await self.reject(send, 413, "request_body_too_large")
        # Do not invoke downstream code until every chunk is bounded. Exceptions from a receive
        # wrapper can be swallowed by framework exception handlers after an operation starts.
        body = bytearray()
        total = 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            if message["type"] != "http.request":
                continue
            total += len(message.get("body", b""))
            if total > limit:
                return await self.reject(send, 413, "request_body_too_large")
            body.extend(message.get("body", b""))
            if not message.get("more_body", False):
                break
        complete = bytes(body)
        del body
        replayed = False

        async def replay():
            nonlocal replayed
            if replayed:
                return await receive()
            replayed = True
            return {"type": "http.request", "body": complete, "more_body": False}

        await self.app(scope, replay, send)

    @staticmethod
    async def reject(send, status, code):
        content = json.dumps(
            {
                "code": code,
                "message": "Request body exceeds this endpoint's limit"
                if status == 413
                else "Invalid request content length",
                "retryable": False,
                "correlation_id": str(uuid4()),
            },
            separators=(",", ":"),
        ).encode()
        await send(
            {
                "type": "http.response.start",
                "status": status,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(content)).encode()),
                ],
            }
        )
        await send({"type": "http.response.body", "body": content})
