"""Quality reports with denominators, Wilson intervals and explicit release eligibility."""

from dataclasses import dataclass, asdict
import math
from collections import defaultdict


@dataclass(frozen=True)
class Rate:
    numerator: int
    denominator: int
    rate: float | None
    lower_95: float | None
    upper_95: float | None


def rate(successes: int, total: int) -> Rate:
    if not 0 <= successes <= total:
        raise ValueError("Invalid rate components")
    if not total:
        return Rate(successes, total, None, None, None)
    z = 1.959963984540054
    p = successes / total
    denominator = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denominator
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    return Rate(successes, total, p, max(0, center - half), min(1, center + half))


def _group(rows: list[dict]) -> dict:
    assessed = [r for r in rows if not r.get("abstained", False)]
    failures = [r for r in rows if r.get("expected_usage") == 0]

    def agreement(axis):
        eligible = [r for r in assessed if r.get("expected_" + axis) is not None]
        return asdict(
            rate(sum(r.get("predicted_" + axis) == r["expected_" + axis] for r in eligible), len(eligible))
        )

    double_reviewed = [r for r in rows if "reviewer_disagreement" in r]
    latencies = sorted(float(r["latency_ms"]) for r in rows if "latency_ms" in r)
    return {
        "n": len(rows),
        "assessed": len(assessed),
        "content_agreement": agreement("content"),
        "usage_agreement": agreement("usage"),
        "false_acceptance": asdict(
            rate(
                sum(not r.get("abstained", False) and r.get("predicted_usage", 0) > 0 for r in failures),
                len(failures),
            )
        ),
        "abstention": asdict(rate(len(rows) - len(assessed), len(rows))),
        "reviewer_disagreement": asdict(
            rate(sum(r["reviewer_disagreement"] for r in double_reviewed), len(double_reviewed))
        ),
        "p95_latency_ms": latencies[max(0, math.ceil(0.95 * len(latencies)) - 1)] if latencies else None,
    }


def report(rows: list[dict], *, manifest: dict) -> dict:
    for row in rows:
        for axis in ("expected_content", "expected_usage", "predicted_content", "predicted_usage"):
            if row.get(axis) is not None and (type(row[axis]) is not int or row[axis] not in {0, 1, 2}):
                raise ValueError("Rubric scores must be 0, 1 or 2")
    groups = defaultdict(list)
    for row in rows:
        groups[row.get("subgroup", "unspecified")].append(row)
    metrics = _group(rows)
    content = metrics["content_agreement"]["rate"]
    usage = metrics["usage_agreement"]["rate"]
    false = metrics["false_acceptance"]["rate"]
    eligible = (
        bool(rows)
        and manifest.get("human_reviewed") is True
        and manifest.get("held_out") is True
        and manifest.get("live_provider") is True
    )
    passed = (
        eligible
        and content is not None
        and usage is not None
        and false is not None
        and content >= 0.85
        and usage >= 0.85
        and false < 0.05
    )
    return {
        "metrics": metrics,
        "subgroups": {k: _group(v) for k, v in groups.items()},
        "manifest": manifest,
        "release_evidence_eligible": eligible,
        "provisional_point_estimate_gate_passed": passed,
        "requires_human_release_review": True,
        "note": "Intervals and subgroup coverage must be reviewed; point estimates alone do not authorize a pilot.",
    }
