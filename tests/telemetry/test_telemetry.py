from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI, Request
import asyncio
import json
import pytest
from services.api.app.telemetry import Metrics, TelemetryMiddleware, MAX_REQUEST_SERIES


def asgi_request(app, method, path, *, body=None, headers=(), query=b""):
    messages = []
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "root_path": "",
        "query_string": query,
        "headers": list(headers),
        "server": ("test", 80),
        "client": ("test", 1),
    }

    async def receive():
        return {"type": "http.request", "body": json.dumps(body).encode(), "more_body": False}

    async def send(message):
        messages.append(message)

    try:
        asyncio.run(app(scope, receive, send))
    except RuntimeError:
        # Starlette rethrows unhandled application errors after sending its 500 response.
        pass
    return next(message["status"] for message in messages if message["type"] == "http.response.start")


def test_only_templates_and_fixed_labels_reach_exposition():
    metrics = Metrics(["/v1/attempts/{attempt_id}"])
    metrics.record_request("/v1/attempts/private-learner-id", "SECRET-TOKEN", 418, 0.2, True)
    metrics.record_request("/v1/attempts/{attempt_id}", "POST", 200, 0.1, False)
    metrics.record_provider("PRIVATE-WRITING", "Bearer sensitive")
    metrics.record_provider("writing", "timeout")
    metrics.record_job("writing", "pending")
    metrics.record_job("private-job-id", "secret provider error")
    rendered = metrics.render_prometheus()
    for forbidden in [
        "private-learner-id",
        "SECRET-TOKEN",
        "PRIVATE-WRITING",
        "Bearer sensitive",
        "private-job-id",
        "secret provider error",
    ]:
        assert forbidden not in rendered
    assert 'route="__unmatched__",method="OTHER",status_class="4xx"' in rendered
    assert 'capability="writing",outcome="timeout"' in rendered
    assert 'kind="writing",state="pending"' in rendered
    assert 'source="supplied"} 1' in rendered
    assert 'source="generated"} 1' in rendered


def test_asgi_middleware_does_not_capture_body_query_headers_or_raw_id():
    app = FastAPI()

    @app.post("/v1/attempts/{attempt_id}")
    async def submission(attempt_id: str, request: Request):
        await request.json()
        return {"saved": True}

    metrics = Metrics([route.path for route in app.routes])
    app.add_middleware(TelemetryMiddleware, metrics=metrics)
    assert (
        asgi_request(
            app,
            "POST",
            "/v1/attempts/private-id",
            query=b"secret_query=confidential",
            body={"text": "private learner submission"},
            headers=[(b"authorization", b"Bearer private-token"), (b"x-request-id", b"private-correlation")],
        )
        == 200
    )
    assert asgi_request(app, "GET", "/unmatched/private-id") == 404
    rendered = metrics.render_prometheus()
    for forbidden in [
        "private-id",
        "confidential",
        "private learner submission",
        "private-token",
        "private-correlation",
    ]:
        assert forbidden not in rendered
    assert 'route="/v1/attempts/{attempt_id}",method="POST",status_class="2xx"' in rendered
    assert 'route="__unmatched__",method="GET",status_class="4xx"' in rendered


def test_http_failures_and_invalid_values_are_counted_without_error_text():
    app = FastAPI()

    @app.get("/failure")
    async def failure():
        raise RuntimeError("private failure contents")

    metrics = Metrics(["/failure"])
    app.add_middleware(TelemetryMiddleware, metrics=metrics)
    assert asgi_request(app, "GET", "/failure") == 500
    metrics.record_request("/failure", "GET", 200, float("nan"))
    rendered = metrics.render_prometheus()
    assert 'status_class="5xx"' in rendered
    assert "private failure contents" not in rendered
    assert "ll_instrumentation_invalid_total 1" in rendered
    assert "nan" not in rendered


def test_cardinality_bound_and_histogram_cumulative_counts():
    routes = [f"/static/{index}" for index in range(128)]
    metrics = Metrics(routes)
    for route in routes:
        for method in ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "arbitrary"]:
            for code in [100, 200, 300, 400, 500, 999]:
                metrics.record_request(route, method, code, 0.1)
    assert len(metrics._requests) <= MAX_REQUEST_SERIES + 48
    small = Metrics(["/ok"])
    for duration in [0.01, 0.2, 2]:
        small.record_request("/ok", "GET", 200, duration)
    rendered = small.render_prometheus()
    assert 'le="0.01"} 1' in rendered
    assert 'le="0.3"} 2' in rendered
    assert 'le="+Inf"} 3' in rendered
    with pytest.raises(ValueError):
        Metrics(["/malicious\nlabel"])
    with pytest.raises(ValueError):
        Metrics([f"/too-many/{i}" for i in range(129)])


def test_registry_thread_safety():
    metrics = Metrics(["/ok"])
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(lambda _: metrics.record_request("/ok", "GET", 200, 0.1), range(1000)))
    assert (
        'll_http_requests_total{route="/ok",method="GET",status_class="2xx"} 1000'
        in metrics.render_prometheus()
    )
