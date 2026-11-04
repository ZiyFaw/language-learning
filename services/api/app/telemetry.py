"""Bounded, content-free operational metrics for API and worker processes.

Only router templates and fixed vocabularies become labels. No request body, URL query,
authorization value, correlation value, learner text, or resource ID is accepted.
"""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from math import isfinite
from re import fullmatch
from threading import Lock
from time import perf_counter

METHODS = frozenset({"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"})
CAPABILITIES = frozenset({"recognition", "synthesis", "speaking", "writing", "tutor", "generation"})
PROVIDER_OUTCOMES = frozenset(
    {"success", "failure", "timeout", "unavailable", "invalid", "uncertain", "pending"}
)
JOB_KINDS = frozenset({"writing", "content_generation", "privacy_deletion", "retention", "sync"})
JOB_STATES = frozenset(
    {
        "queued",
        "running",
        "pending",
        "completed",
        "failed",
        "cancelled",
        "needs_review",
        "validation_failed",
        "lease_expired",
    }
)
BUCKETS = (0.005, 0.01, 0.025, 0.05, 0.1, 0.3, 0.5, 1.0, 3.0, 10.0)
MAX_ROUTES = 128
MAX_REQUEST_SERIES = 1024


@dataclass
class Histogram:
    count: int = 0
    total: float = 0.0
    buckets: list[int] = field(default_factory=lambda: [0] * len(BUCKETS))

    def observe(self, duration: float) -> None:
        self.count += 1
        self.total += duration
        for index, bound in enumerate(BUCKETS):
            if duration <= bound:
                self.buckets[index] += 1


class Metrics:
    """Thread-safe process registry with explicitly bounded label cardinality."""

    def __init__(self, allowed_routes: Iterable[str] = ()):
        routes = frozenset(allowed_routes)
        if len(routes) > MAX_ROUTES:
            raise ValueError("too many static route templates for telemetry")
        if any(
            not isinstance(route, str) or len(route) > 160 or not fullmatch(r"/[A-Za-z0-9_{}:/.-]*", route)
            for route in routes
        ):
            raise ValueError("telemetry requires safe, static router templates")
        self.allowed_routes = routes
        self._lock = Lock()
        self._requests: dict[tuple[str, str, str], Histogram] = {}
        self._correlation = Counter()
        self._providers = Counter()
        self._jobs = Counter()
        self._invalid_observations = 0

    def record_request(
        self,
        route_template: str | None,
        method: str,
        status_code: int,
        elapsed_seconds: float,
        correlation_present: bool = False,
    ) -> None:
        route = route_template if route_template in self.allowed_routes else "__unmatched__"
        normalized_method = method if method in METHODS else "OTHER"
        status_class = (
            f"{status_code // 100}xx" if type(status_code) is int and 100 <= status_code < 600 else "other"
        )
        valid_duration = (
            isinstance(elapsed_seconds, (int, float)) and isfinite(elapsed_seconds) and elapsed_seconds >= 0
        )
        duration = float(elapsed_seconds) if valid_duration else 0.0
        with self._lock:
            key = (route, normalized_method, status_class)
            if key not in self._requests and len(self._requests) >= MAX_REQUEST_SERIES:
                # At most 8 methods × 6 status classes can enter this overflow namespace.
                key = ("__overflow__", normalized_method, status_class)
            histogram = self._requests.setdefault(key, Histogram())
            histogram.observe(duration)
            self._correlation["supplied" if correlation_present is True else "generated"] += 1
            if not valid_duration:
                self._invalid_observations += 1

    def record_provider(self, capability: str, outcome: str) -> None:
        capability = capability if capability in CAPABILITIES else "other"
        outcome = outcome if outcome in PROVIDER_OUTCOMES else "other"
        with self._lock:
            self._providers[capability, outcome] += 1

    def record_job(self, kind: str, state: str) -> None:
        """Count transitions, not a queue depth gauge; callers must not label these as backlog."""
        kind = kind if kind in JOB_KINDS else "other"
        state = state if state in JOB_STATES else "other"
        with self._lock:
            self._jobs[kind, state] += 1

    def render_prometheus(self) -> str:
        """Prometheus text exposition. Mount only behind an authorized operations boundary."""
        lines = [
            "# HELP ll_http_requests_total Completed HTTP requests by static route, method and status class.",
            "# TYPE ll_http_requests_total counter",
            "# HELP ll_http_request_duration_seconds Full HTTP response duration including streaming.",
            "# TYPE ll_http_request_duration_seconds histogram",
        ]
        with self._lock:
            for (route, method, status), histogram in sorted(self._requests.items()):
                labels = f'route="{route}",method="{method}",status_class="{status}"'
                lines.append(f"ll_http_requests_total{{{labels}}} {histogram.count}")
                for bound, count in zip(BUCKETS, histogram.buckets):
                    lines.append(
                        f'll_http_request_duration_seconds_bucket{{{labels},le="{bound:g}"}} {count}'
                    )
                lines.append(
                    f'll_http_request_duration_seconds_bucket{{{labels},le="+Inf"}} {histogram.count}'
                )
                lines.append(f"ll_http_request_duration_seconds_count{{{labels}}} {histogram.count}")
                lines.append(f"ll_http_request_duration_seconds_sum{{{labels}}} {histogram.total:.9f}")
            lines.extend(
                [
                    "# HELP ll_request_correlation_total Requests with supplied versus generated correlation identifiers.",
                    "# TYPE ll_request_correlation_total counter",
                ]
            )
            for source in ("supplied", "generated"):
                lines.append(f'll_request_correlation_total{{source="{source}"}} {self._correlation[source]}')
            lines.extend(
                [
                    "# HELP ll_provider_outcomes_total Structured provider capability outcomes.",
                    "# TYPE ll_provider_outcomes_total counter",
                ]
            )
            for (capability, outcome), count in sorted(self._providers.items()):
                lines.append(
                    f'll_provider_outcomes_total{{capability="{capability}",outcome="{outcome}"}} {count}'
                )
            lines.extend(
                [
                    "# HELP ll_job_transitions_total Durable job transition events, not queue depth.",
                    "# TYPE ll_job_transitions_total counter",
                ]
            )
            for (kind, state), count in sorted(self._jobs.items()):
                lines.append(f'll_job_transitions_total{{kind="{kind}",state="{state}"}} {count}')
            lines.extend(
                [
                    "# HELP ll_instrumentation_invalid_total Invalid metric values safely replaced with zero.",
                    "# TYPE ll_instrumentation_invalid_total counter",
                    f"ll_instrumentation_invalid_total {self._invalid_observations}",
                ]
            )
        return "\n".join(lines) + "\n"


class TelemetryMiddleware:
    """ASGI instrumentation that never reads request bodies, query strings or header values."""

    def __init__(self, app, metrics: Metrics, clock=perf_counter):
        self.app, self.metrics, self.clock = app, metrics, clock

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return
        started = self.clock()
        status = 500
        # Only header names are considered. Correlation IDs themselves never enter the registry.
        has_correlation = any(name.lower() == b"x-request-id" for name, _ in scope.get("headers", ()))

        async def observe_send(message):
            nonlocal status
            if message.get("type") == "http.response.start":
                status = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, observe_send)
        finally:
            route = getattr(scope.get("route"), "path", None)
            self.metrics.record_request(
                route, scope.get("method", "OTHER"), status, self.clock() - started, has_correlation
            )
