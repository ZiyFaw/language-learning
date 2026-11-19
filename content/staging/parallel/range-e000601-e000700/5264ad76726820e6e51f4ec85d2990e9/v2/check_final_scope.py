"""Check final resumed scope and immutable input preservation; no review approval."""
import json
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[5]
sys.path.insert(0, str(ROOT / "content/production/starter"))
import starter as s

ledger = s.read(RUN / "ledger.json")
prior = ROOT / ledger["prior_run"]
expected = {f"e{n:06}" for n in range(601, 701)}
actual = {p.stem for p in (RUN / "current").glob("*.json")}
s.require(actual == expected, "current entry set differs from the exact 100-entry assignment")
for n in range(601, 651):
    name = f"e{n:06}.json"
    s.require((RUN / "current" / name).read_bytes() == (prior / "current" / name).read_bytes(),
              f"retained original bundle changed: {name}")

sources = {}
for receipt_path in sorted((RUN / "validation").glob("AUTH-*-e*.json")):
    result = s.read(receipt_path)["result"]
    source = ROOT / result["semantic_source"]
    s.require(s.file_hash(source) == result["semantic_sha256"], f"consumed source changed: {source}")
    s.require(result["entry_id"] not in sources, "multiple initial sources selected for one entry")
    sources[result["entry_id"]] = result["semantic_source"]
s.require(set(sources) == set(ledger["new_scope"]), "selected source receipts do not cover the new scope")

repaired = []
for entry in ledger["new_scope"]:
    bundle = s.read(RUN / "current" / f"{entry}.json")
    s.require(bundle["objective"] == s.read(RUN / "objectives/frozen" / f"{entry}.json"),
              f"current objective differs from frozen screen: {entry}")
    s.require(len(bundle["history"]) <= 1, f"more than one first-pass repair: {entry}")
    s.require(len(bundle["assets"]) == 5, f"incomplete five-record pack: {entry}")
    s.require(bundle["job"]["actual_model"] is None, "unexposed author model identity was asserted")
    if bundle["history"]:
        repaired.append(entry)

print(json.dumps({
    "valid": True,
    "assigned_entries": len(expected),
    "retained_original_bundles_byte_identical": 50,
    "new_selected_sources_hash_verified": len(sources),
    "new_objectives_match_independent_freezes": len(ledger["new_scope"]),
    "entries_with_one_formal_repair": repaired,
    "notes": ["This verifies scope and preservation, not semantic approval or readiness.",
              "Use the pinned release verifier and final delivery validator for release/schema/gate checks."],
}, indent=2))
