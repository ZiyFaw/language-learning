# Proposed accepted-draft integration utility

Root must review and install this proposal. It accepts a real review report, frozen review assignment, one or more author assignments and source files, and an explicit `batches/.../assets.jsonl` destination. It checks reviewer identity against the independent review assignment, author identities against the author assignments, assignment input hashes, any report source hashes, and every accepted ID, revision and content hash. It accepts `assets`, `records`, `reviews`, `asset_reviews`, and single top-level `asset_id` reports; ambiguous containers and reports with no accepted decisions are refused. Original reports need no edits. If no reviewer timestamp is recorded, the ledger records the report file mtime as an explicitly labeled proxy.

Validation uses the current `tools/validate.py` and its existing `jsonschema` dependency against a temporary copy of the prospective corpus. Errors concerning incoming assets and global errors block integration; errors specific to prior assets are not attributed to incoming assets. If installed, `tools/field_coverage.py` checks only incoming assets. It is optional and is not pinned by the original frozen jobs; root should decide how to version it. Only actual `accepted_draft` decisions produce draft statuses and evidence. New content is appended without altering earlier bytes. Changed content or revisions for existing IDs need a separate migration; a matching repeated integration is a no-op.

After root reviews the proposal, install with:

```sh
install -m 0755 staging/TOOL-INTEGRATION-001/integrate_drafts.py tools/integrate_drafts.py
```

From the content root, substitute real paths and inspect the dry run before writing:

```sh
python tools/integrate_drafts.py --root . --report staging/REVIEW-ID/review.json --assignment production/jobs/REVIEW-ID.json --author-assignment production/jobs/AUTHOR-ID.json --source staging/AUTHOR-ID/assets.jsonl --destination batches/BATCH-ID/assets.jsonl --dry-run
python tools/integrate_drafts.py --root . --report staging/REVIEW-ID/review.json --assignment production/jobs/REVIEW-ID.json --author-assignment production/jobs/AUTHOR-ID.json --source staging/AUTHOR-ID/assets.jsonl --destination batches/BATCH-ID/assets.jsonl --write
```

Repeat `--source` and `--author-assignment` as needed. After a successful write, the normal observational restart is `python tools/checkpoint.py`, then `python tools/refresh_shards.py --write` and `python tools/materialize.py` under root's coordination. None is run by this utility.

Writes use a cooperative lock and roll back ordinary write errors. Replacing two files cannot be crash-atomic. A marker at `production/reviews/.integration-incomplete` blocks subsequent runs after interruption and records before/after hashes. Root must inspect and restore or complete the transaction before removing it; the marker does not store backups. Other writers must be serialized externally. CLI dry runs create/open a lock file, but do not change assets or the acceptance ledger.

Run `python -m unittest discover -s staging/TOOL-INTEGRATION-001 -p 'test_integration.py' -v`. Fixture tests mock full mechanical validation. The existing writing recheck was dry-run through the actual validator and installed field checker without canonical writes; see handoff. The previous proposal is preserved in `history/`.
