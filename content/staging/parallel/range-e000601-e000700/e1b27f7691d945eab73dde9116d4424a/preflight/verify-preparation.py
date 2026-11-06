"""Verify preparation records only; this is not a lesson validator."""
import csv
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
for line in (root / "SHA256SUMS").read_text().splitlines():
    expected, name = line.split("  ", 1)
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected, name
wanted = [f"e{i:06}" for i in range(601, 701)]
with (root / "entries.tsv").open() as f:
    entries = list(csv.DictReader(f, delimiter="\t"))
assert [x["entry_id"] for x in entries] == wanted
raw = []
for name in ["lexical-evidence-1.jsonl", "lexical-evidence-2.jsonl"]:
    raw.extend(json.loads(line) for line in (root / name).read_text().splitlines())
assert [x["id"] for x in raw] == wanted
for item, lexical in zip(entries, raw):
    assert item["form"] == lexical["canonical_form"]
    assert int(item["source_rank"]) == lexical["frequency"]["source_rank"]
    assert int(item["teaching_order_rank"]) == lexical["frequency"]["teaching_order_rank"]
    assert item["state"] == "blocked" and item["starter_complete"] == "false"
    for candidate in lexical["lexical_candidates"]:
        assert hashlib.sha256(candidate["source_row"].encode()).hexdigest() == candidate["row_sha256"]
print("PASS: preparation checksums, exactly 100 stable IDs/forms/ranks, source-row hashes, and 100 blocked states.")
print("Lesson asset mechanical validation: 0; audited: 0; human approvals: 0. This is not a delivery gate.")
