# Portable review packet proposal

This tool is installed from the reviewed TOOL-PACKETS-001 proposal. It imports `tools/production_queue.py` from the supplied content root, using its blind allowlist, content hash, hash verification, and envelope validation. No queue or review ledger is written. The coordinator is responsible for independently selecting the reviewer, reserving the job/lease, checking mechanical validation and preserving the printed assignment hash in a trusted location. The tool does not judge content or establish that a person actually worked independently. All file paths in specs are relative to the content root. Source files must already exist and their provided SHA-256 hashes must be current; author envelopes and all their pinned inputs are verified. The current validator must match every author's pinned validator.

`prepare` accepts a JSON spec with `job_id`, `worker_identity`, `model`, `reasoning_effort`, `author_jobs` and `sources`. An optional `product_policy` string is added to reviewer instructions. The last two are objects mapping paths to SHA-256 hashes; each source is JSONL containing all assets allocated to the author jobs. Asset IDs and targets must match. All author jobs' target lists and frozen input pins are carried into the assignment. The reviewer must not have the same identity as a named author. Different author inputs with the same path but different hashes are rejected. Receptive review packets accept 1–6 assets and use the same queue blind allowlist. Ordinary production batches remain 3–6; a focused single-asset repair does not require filler assets. Empty packets are rejected. Reviewers should not open author/source paths listed for audit; they contain keys. Productive packets preserve learner/assistant prose, Chinese payload, grammar and difficulty assumptions, identity, and lineage. Each field path addresses its semantic text (or carries fallback text), with a stream of indexes into a unique per-record binding table. The table distinguishes all retained token metadata, including surface, entry, gloss and annotation status. Repeated token IDs, offsets, candidate rows, derived support data, annotation overrides and `payload.author_support_glosses` are omitted; consult the pinned exact source for those. The semantic projection is not a reconstruction of the full source. Packet size depends on the material and is not a token measurement.

Example (replace paths and digests with real values):

```sh
python tools/production_packets.py --root . prepare staging/spec.json
python tools/production_packets.py --root . --write prepare staging/spec.json
```

Spec shape:

```json
{"job_id":"REVIEW-example", "worker_identity":"reviewer-id", "model":"model-id", "reasoning_effort":"high", "author_jobs":{"production/jobs/AUTH-example.json":"<sha256>"}, "sources":{"staging/AUTH-example/assets.jsonl":"<sha256>"}}
```

The default is a dry run printing output paths and SHA-256 hashes; `--write` exclusively creates the inputs and assignment under `staging/<job_id>/`. It refuses to replace files. The coordinator installs or submits the complete assignment as a review job separately; it reserves no content IDs. Output directories and paths cannot be symlinks. Reviewer-owned answers, reports and handoffs are never written by this tool.

For reveal, the reviewer writes `answers_A.json` with `job_id`, `worker_identity`, `blind_input_sha256`, and an `assets` array. Each asset must have `asset_id`, `input_revision`, `input_content_sha256`, and one answer per question with `question_id`, option `answer`, and nonempty `reasoning`. Additional concerns may be included. Then supply the trusted hash of the original assignment:

```sh
python tools/production_packets.py --root . --write reveal staging/REVIEW-example/assignment.json <assignment-sha256>
```

The operation checks all original pins, exact blind packet reconstruction, complete answers, and identity; writes full key records, a compact `phase-B-inputs.json`, and a Phase B assignment pinned to the original assignment, answers, keys, compact input and sources. Both outputs are exclusive, so a second reveal fails. Retain all outputs and hashes. The answer checks establish structure and binding, not the truthfulness or independence of the answers.

For a repair, create new immutable source files, preserving earlier files, with exact predecessor `lineage.supersedes` and revision incremented by one. The recheck spec contains `previous` and `sources`, both path/hash maps. `previous` must exactly equal the current source map of the supplied assignment. A subset of previously reviewed assets may be rechecked. Call with the original or latest recheck assignment and its trusted hash:

```sh
python tools/production_packets.py --root . --write recheck staging/REVIEW-example/assignment.json <assignment-sha256> staging/recheck-spec.json
```

The next available numbered input and assignment are created exclusively. Inputs contain original and new revision/content hashes, full lineage, and compact semantic records; the assignment explicitly identifies the review as nonblinded. The prior review assignment and all its pins remain in the chain. Review reports remain the reviewer's responsibility. This proposal expects local, non-adversarial coordination: exclusive creation prevents overwrites, but multi-file creation is not crash-atomic and simultaneous writers may fail; inspect and resolve partial files manually after a crash. Inputs must remain immutable during a call. It does not perform mechanical validation itself.

Run tests with `python -m unittest discover -s tools -p 'test_production_packets.py' -v` from the content root. Fixtures exercise the real queue module in a temporary root and never write production assets.

Measured UTF-8 serialized packet sizes using three real records each: speaking productive 51,276 bytes (source 306,508); reading Phase B compact input 48,201 bytes (source 221,218); reading repair recheck 53,665 bytes (source 230,047). Sizes are bytes, not token counts. The full key file remains separate.
