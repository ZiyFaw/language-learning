# Revision integration proposal

These files are a staging proposal for root inspection, not an authorization to change canonical content. `revision_integrate.py` loads the existing `tools/integrate_drafts.py` from the target root and calls its actual `run` gate in a private copy. It removes only the reviewed predecessors and their old ledger rows in that copy. Frozen hashes are checked against the locked original root, because the private copy intentionally differs. The actual validator and original helper are not modified.

Each accepted source revision must contain `predecessor_content_sha256` at the top level, equal to the existing helper's `content_hash` of the current canonical predecessor, and `lineage.supersedes` equal to `id@old_revision`. It must increase the revision by exactly one. The predecessor must have matching prior independent acceptance evidence. The report must bind the exact review assignment with `assignment_sha256`, and assignment or report pins must include every source, the destination, each author assignment and `tools/integrate_drafts.py`. All author and review assignment input pins must remain valid. The helper applies the existing actual-reviewer, independence, decision, author allocation, mechanical and field-coverage gates. The destination pin binds the entire predecessor file, including unrelated records. A report's optional `author_identity`, when present, must agree with each supplied author assignment.

Example, after a real independent report and all frozen pins exist:

```sh
python tools/revision_integrate.py --root . --report path/review.json --assignment path/review-assignment.json --source path/assets.jsonl --author-assignment path/author-assignment.json --destination batches/name/assets.jsonl --dry-run
```

Omitting a mode also means dry-run; `--write` is explicit. Successful write stores the exact original full file at `production/history/canonical/<sha256>.jsonl` without overwriting a different snapshot, replaces only validated IDs at their original locations, preserves other bytes and all prior ledger bytes, and appends the new actual acceptance evidence. A marker and rollback protect the destination and ledger; an interrupted transaction or rollback failure leaves a marker for root inspection. The lock serializes cooperating integration writers only; callers must ensure other writers respect it. Filesystem power-loss durability across directories is not promised. A retained history snapshot following a failed transaction is harmless and can be reused if its bytes match.

`validate_sequences.py` adds the keyword-only `primary_only=True` to `check`. It diagnoses three receptive and one productive slots across all 15 combinations and applies the existing family equivalence, introduction and prior-exposure exclusions. Its output explicitly disclaims replacement readiness and publication approval. Existing default behavior and CLI remain the five receptive slot reserve gate.

Run staged tests with `python -m unittest discover -s staging/TOOL-REVISION-INTEGRATION-001 -p 'test_*.py' -v`. Integration tests use a private synthetic root and mock mechanics except for the real-validator rejection test; they do not establish semantic acceptance. Root must inspect/install the proposal, construct a real frozen review packet, and independently validate any real revision before considering a write.
