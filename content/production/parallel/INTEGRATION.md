# Distributed integration preparation

`integrate.py` prepares a candidate in a **new, disposable directory**. It
never updates a remote or publishes lessons. The coordinator must first obtain
the shared CAS integration lock, confirm the package owner's active claim is
in `delivered`, materialize an immutable checkout of the release commit and an
immutable checkout of the exact fetched integration branch head, and ensure
both are clean. Both checkouts must contain the production Python dependencies
and materialized shard files. The coordinator owns the lifecycle of the lock.

Run from an environment with `content/requirements.txt` installed:

```sh
python content/production/parallel/integrate.py \
  --frozen RELEASE_CHECKOUT --current INTEGRATION_HEAD_CHECKOUT \
  --package DELIVERY_DIRECTORY --output NEW_CANDIDATE_DIRECTORY \
  --remote origin --release-id mandarin-parallel-20261105-v2 \
  --lock-identity COORDINATOR_IDENTITY.json
```

The coordinator identity contains `run_id` and `token`; keep it private and outside the repository. The worker binds the SHA-256 of delivery.json through its owner-authenticated transition to delivered. Integration verifies that exact remote digest, run, scope, token hash and initial claim commit without receiving the worker secret. Give ordered `--compatibility-receipt` paths for prior integrations
when pinned canonical inputs have changed. Receipts are read from the current
checkout and must form an unbroken before/after hash chain. They must be
reviewed as part of the committed integration history; a receipt by itself does
not establish authority. Unrelated changes are accepted only for the explicitly
supported append or regenerated aggregates. Policy, schema, source, tool and
other semantic dependency changes require fresh validation against a new
release. The original frozen hashes remain unchanged.

The helper verifies package bindings with `delivery.validate`, checks the
remote claim and integration lock before and after preparation, retains
original evidence paths, merges reserved lexical records, stages nonaccepted
assets, and adds only accepted current assets and bound model-review records to
a new canonical batch. Existing canonical asset IDs and stale lexical records
are rejected. It appends supported family edges, checks their evidence hashes,
updates active taught scope, recomputes checkpoint reports and shards inside
the candidate, rejects newly introduced mechanical errors and family
regressions, and runs the separate field-coverage check for added assets. For a
complete delivery it requires the initial family diagnostic to pass for every
taught sense. The receipt records hashes of the candidate changes and separate
initial and replacement family diagnostics. Receptive blind-review artifacts
are binding evidence and reviewer attestations, not proof of actual blindness;
independent editorial review remains required. Nothing establishes human or
publication approval.

The CLI checks that both Git checkouts have clean tracked files and that the current checkout is the exact remote integration head. Frozen hashes and the delivery's full release commit are verified. Untracked files must be only the reconstructed files described by the materialization manifest; do not place workspace outputs in either checkout. Lexical research deltas lacking matching independently reviewed frozen rows remain staging work and are refused canonical integration.

Before preparation, read the current ownership SHA and acquire the coordinator lock:

```sh
python content/production/parallel/claims.py identity --output /tmp/coordinator-identity.json
python content/production/parallel/claims.py snapshot
python content/production/parallel/claims.py update lock \
  --expected-sha OBSERVED_OWNERSHIP_SHA --release-id mandarin-parallel-20261105-v2 \
  --run-id COORDINATOR_RUN_ID --token-file /tmp/coordinator-identity.json
```

Review the candidate's receipt, diagnostics and file changes. The preparation receipt is under `content/production/parallel/receipts/<assignment>-<package-hash-prefix>.json`. Then:

```sh
python content/production/parallel/publish_candidate.py commit \
  --candidate NEW_CANDIDATE_DIRECTORY --source INTEGRATION_HEAD_CHECKOUT \
  --expected-head EXACT_FETCHED_INTEGRATION_SHA --message 'content: integrate reviewed range delivery'
python content/production/parallel/publish_candidate.py push \
  --candidate NEW_CANDIDATE_DIRECTORY --source INTEGRATION_HEAD_CHECKOUT \
  --expected-head EXACT_FETCHED_INTEGRATION_SHA \
  --branch content/mandarin-parallel-20261105 --release-id mandarin-parallel-20261105-v2 \
  --identity /tmp/coordinator-identity.json --receipt REPOSITORY_RELATIVE_RECEIPT_PATH
```

The commit excludes reconstructed untracked aggregates and commits their updated shards. The push verifies the exact changed-path set against the receipt and committed blob hashes, including reconstructed aggregate checksums. One Git `--atomic` transaction updates the integration branch and releases the coordinator lock, each with an exact old-SHA lease. A concurrent recovery rejects both updates. Unsupported atomic push is a hard stop, not permission to use separate writes. No branch-protection entitlement or per-agent server ACL is assumed; authorized writers must use this protocol.

A lost response requires reading both remote refs and comparing the candidate commit before retrying. The worker marks its claim integrated only after that commit is verified, then releases it. A failed prepare leaves the lock held for coordinator inspection; ordinary unlock requires its token. Explicit lost-token recovery requires a recorded reason and evidence, never a timeout. No learner publication or PR merge occurs.

A candidate accepts each asset ID only once into canonical storage. A
restarted package may include staged intermediate revisions with their exact
lineage before that first integration. Changing an already integrated asset
requires a new release and a reviewed revision-migration workflow; this helper
refuses the collision and does not replace canonical history.

For migrated active claims, the coordinator lock uses release v2; worker ownership verification uses the separately declared `ownership.claim_release_id` (v1 for an unchanged active v1 claim). The pinned succession manifest permits this exact allocation lineage. The initial claim commit is still checked against the original claim release. No ledger rewrite, token transfer, or implicit reacquisition occurs. Migration creates a new delivery manifest; its new hash must be bound by the owner before integration. See MIGRATION.md.
