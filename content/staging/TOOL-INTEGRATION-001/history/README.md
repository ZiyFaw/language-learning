# Proposed accepted-draft integration utility

Root must review and install this proposal; it has not been installed or run against the canonical corpus. It accepts a report, its frozen job assignment, one or more JSONL source files, and one explicit `batches/.../assets.jsonl` destination. It checks pinned inputs, verifies current validator bytes, validates the prospective combined canonical corpus in a temporary copy using the existing validator, and accepts only exact reviewed content and revision. The validator's `jsonschema` dependency must already be installed; this utility adds only standard-library code. Source and preexisting output bytes are preserved. No migration or replacement of an existing ID is supported. A matching already-integrated record is a no-op.

Review evidence must explicitly include `job_id`, the SHA-256 of the exact assignment bytes as `assignment_sha256`, the assignment's `worker_identity` as `reviewer_identity` or `reviewer`, `review_type` containing `independent` and `linguistic`, `semantic`, or `model` (and not `mechanical`), distinct `author_identity`, `independent: true`, a timezone-qualified `reviewed_at`, and `source_hashes` mapping each supplied source path to its SHA-256 (or `source` and `source_sha256`). The report's `assets`, `records`, `reviews`, or singular top-level `asset_id` must include exact `revision`, `content_sha256` (or `content_hash`), and `decision`. The assignment must be an independent review assignment, pin its inputs and validator, and allocate each accepted ID. These conservative explicit evidence requirements are stricter than some existing reports. Root must obtain genuine evidence and an appropriately bound review report; do not manufacture fields or approvals. A report with no accepted decisions is refused.

After root reviews the proposal, the install command is:

```sh
install -m 0755 staging/TOOL-INTEGRATION-001/integrate_drafts.py tools/integrate_drafts.py
```

Run from the content root with real paths and inspect the dry run before writing:

```sh
python tools/integrate_drafts.py --root . --report staging/REVIEW-ID/review.json --assignment production/jobs/REVIEW-ID.json --source staging/AUTHOR-ID/assets.jsonl --destination batches/BATCH-ID/assets.jsonl --dry-run
python tools/integrate_drafts.py --root . --report staging/REVIEW-ID/review.json --assignment production/jobs/REVIEW-ID.json --source staging/AUTHOR-ID/assets.jsonl --destination batches/BATCH-ID/assets.jsonl --write
```

Repeat `--source` for additional pinned files. After a successful write, the normal observational restart is `python tools/checkpoint.py`, followed by `python tools/refresh_shards.py --write` and `python tools/materialize.py` under root's coordination. Neither operation is run by the utility.

Writes use a cooperative integration lock, preflight the whole operation, and roll back on ordinary write errors. Two files cannot be replaced as a single crash-atomic operation. A marker at `production/reviews/.integration-incomplete` blocks subsequent runs after interruption; its before/after hashes identify the affected outputs. Root must inspect both files and restore or complete the transaction before removing it. The marker does not store backups; use version control or separately retained copies for recovery. Noncooperating writers are not locked out; root must serialize all corpus writers. Dry runs create/open the lock file but do not modify assets or the acceptance ledger. A full-corpus validation can reject the entire operation for preexisting errors, and near-duplicate checks cover the prospective combined corpus.

Test with `python -m unittest discover -s staging/TOOL-INTEGRATION-001 -p 'test_integration.py' -v`. Fixtures mock the full mechanical validator to isolate integration behavior; real-corpus validation has not been exercised. The example reports do not provide all required provenance and therefore are not assumed eligible.
