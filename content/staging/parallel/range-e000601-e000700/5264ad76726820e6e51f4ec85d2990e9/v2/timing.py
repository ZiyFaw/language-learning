"""Report observed coordinator timing; never infer CPU time or missing setup time."""
import datetime as dt
import json
from pathlib import Path

RUN = Path(__file__).resolve().parent
ledger = json.loads((RUN / "ledger.json").read_text())
now = dt.datetime.now(dt.UTC)
end = dt.datetime.fromisoformat(ledger["stopped_at"]) if ledger.get("stopped_at") else now


def category(job):
    for prefix, name in [("LEX-SCREEN-", "objective_screening"), ("LEX-", "lexical_preparation"),
                         ("AUTH-", "authoring"), ("REPAIR-", "repair"), ("AUD-", "audit")]:
        if job.startswith(prefix):
            return name
    return "other"


def union_seconds(intervals):
    merged = []
    for start, stop in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(stop, merged[-1][1])
        else:
            merged.append([start, stop])
    return round(sum((stop - start).total_seconds() for start, stop in merged), 3)


stages = {}
for job in ledger["jobs"]:
    if job["state"].startswith("not_dispatched"):
        continue
    start, stop = (dt.datetime.fromisoformat(job[k]) for k in ("started_at", "updated_at"))
    stages.setdefault(category(job["job_id"]), []).append((start, stop))

print(json.dumps({
    "measured_at": now.isoformat(),
    "recorded_initialization_at": ledger["started_at"],
    "stopped_at": ledger.get("stopped_at"),
    "elapsed_seconds_since_recorded_initialization": round((end - dt.datetime.fromisoformat(ledger["started_at"])).total_seconds(), 3),
    "observed_job_span_union_seconds_by_stage": {k: union_seconds(v) for k, v in stages.items()},
    "observed_union_seconds_across_all_job_spans": union_seconds([span for values in stages.values() for span in values]),
    "earlier_discovery_setup_elapsed_seconds": None,
    "one_time_engineering_elapsed_seconds": None,
    "separate_assembly_waiting_packaging_elapsed_seconds": None,
    "summed_agent_compute_seconds": None,
    "token_usage": None,
    "monetary_cost": None,
    "notes": [ledger["timing_note"],
              "Stage values are unions of coordinator-observed job spans, including waiting; overlapping stages must not be added as elapsed runtime or CPU time.",
              "Missing startup and engineering timing prevents a complete end-to-end elapsed-time claim.",
              "The 90-minute target is not an execution limit; usable-pack yield remains governed by the released audit gates."],
}, indent=2))
