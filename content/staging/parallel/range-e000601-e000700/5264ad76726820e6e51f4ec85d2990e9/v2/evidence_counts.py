"""Count preserved authored and reviewed revisions without changing release gates."""
import json
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[5]
sys.path.insert(0, str(ROOT / "content/production/starter"))
import starter as s


def counts(bundles):
    authored, audited, decisions = set(), set(), set()
    raw_decisions = 0
    for bundle in bundles:
        for version in [bundle] + bundle["history"]:
            for asset in version["assets"]:
                authored.add((asset["id"], asset["revision"], s.digest(asset)))
        for audit in bundle["audits"]:
            report = audit["report"]
            for decision in report.get("decisions", []):
                binding = report["bindings"][decision["asset_id"]]
                key = (decision["asset_id"], binding["revision"], binding["content_sha256"])
                audited.add(key)
                raw_decisions += 1
                # A serialization correction preserves the same review event.
                decisions.add((report["reviewer_identity"], report["reviewed_at"],
                               *key, decision["decision"]))
    return {
        "current_records": sum(len(b["assets"]) for b in bundles),
        "contracted_authored_revisions": len(authored),
        "distinct_audited_asset_revisions": len(audited),
        "recorded_review_decisions": len(decisions),
        "raw_preserved_decisions_including_format_corrections": raw_decisions,
    }


bundles = [s.read(p) for p in sorted((RUN / "current").glob("*.json"))]
retained = [b for b in bundles if int(b["objective"]["entry_id"][1:]) <= 650]
new = [b for b in bundles if int(b["objective"]["entry_id"][1:]) >= 651]
result = {"retained": counts(retained), "new": counts(new), "combined": counts(bundles)}
result["notes"] = [
    "Counts include current bundles and their contracted predecessor histories; unassembled candidates are excluded.",
    "Reviewed revisions include blocking decisions and superseded content; these are not approval counts.",
    "Review decisions are deduplicated by reviewer, review timestamp, exact asset binding and decision.",
    "Use progress.py for current passing evidence, quarantines and readiness gates.",
]
print(json.dumps(result, ensure_ascii=False, indent=2))
