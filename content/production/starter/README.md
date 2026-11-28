# Mandarin starter release v2

This central draft-production release allocates **e000601–e000700, 联系 through 声音**, exactly 100 stable entry IDs. It corrects the contradictory receptive directions reported in PR #67 while retaining the allocation introduced for PR #65. The profile is `mandarin-starter-1.0.1`; the execution release ID is `mandarin-starter-20261106-v2`. The preserved allocation/claim release ID is `mandarin-starter-20261106-v1`. Use the full commit containing this release as `RELEASE_COMMIT`, never a moving branch.

This is a patch to the central starter release under `content/production/starter/`. All previous full-bank files, allocation/reservation files, frozen lexical inputs, content, and ownership history remain byte-identical. The consumed v1 release remains available at its immutable commit and its manifest is archived under `releases/`. Existing runs continue using their own release. Do not pass starter bundles to the full-bank integrator: starter outputs remain staged draft deliveries. Learner publication, canonical full-bank acceptance, audio, human approval, and mastery remain separate gates. The user authorized central implementation; this release does not start production workers or claim their assignment.

## Resume PR #67 without discarding screened work

The consumed v1 pin is `8817996795452ceff95ad17c5be56f6708c402ff`. It is unsuitable for starter authoring because it enforces three-question directions. Use the new immutable v2 commit supplied with this release. New asset provenance uses profile `mandarin-starter-1.0.1` and new author jobs use `starter-five-v2`; never edit an already consumed job or relabel an old asset/review.

`migration-v2.json` pins the unchanged allocation, source inputs, claim bridge and old direction component, and records the exact five frozen objective hashes from checkpoint `afed3fefea5321bdbc587b8e88bb44a6dedc388e`. Retrieve that checkpoint read-only and verify its five objects before reuse:

```sh
python content/production/starter/verify_objective_migration.py \
  --directory "$OLD_RUN_PATH/objectives/frozen"
```

This checks the exact old bytes and existing independent objective screens. It does not rewrite a hash, job, review date or approval. Preserve the original author/reviewer packets and checkpoint paths; create fresh author jobs that bind those existing objective hashes and the new template. The remaining 95 objectives still require screening. No lesson assets existed in PR #67, so no lesson revision migration is authorized or needed.

The prior claim was released. Inspect a fresh ledger snapshot and claim the unchanged v1 allocation using the existing claim command/bridge below. The same run identity can be reused only with its retained token and validated remote state; otherwise use a new identity while retaining old evidence. Do not use the execution release ID v2 in the legacy claim command and do not rewrite another owner's claim. An existing active v1 claim remains a v1 claim; migration does not transfer ownership or alter its state.

The independent direction review is bound to the new component bytes under `reviews/directions-v1.json`. It covers bilingual wording and one-question reuse only, not lesson semantics, objective screening, human editorial approval, or publication. Run the focused regression before dispatch:

```sh
python -m unittest discover -s content/production/starter -p 'test_directions.py' -v
```

Empty-bundle preparation still is not a delivery package. Keep PR #67's checksum list as historical preparation evidence; never substitute it for a delivery manifest.

## Scope and concurrency

`assignments.json` and `reservations.json` are authoritative. The allocation has 20 sense IDs, 40 pattern IDs, 10 pronunciation IDs, and 20 asset/family IDs per type per entry, checked against both legacy reservation sets and canonical inventories. These are capacity reservations, not selected objectives. Preserve unresolved source candidates and whole-entry inventories. Exhaustion requires an additive central amendment; workers never calculate global next IDs.

One owner claims all 100 entries on the existing `refs/heads/content/parallel-ownership`. Six globally active assignment owners remains the limit. This release permits **one author and one independent reviewer, with up to five entries active**. It does not allocate the guide's aspirational four author slots or promise 90-minute throughput. An exception or tooling worker replaces the author slot. Record actual model identity as unknown when unavailable. Use the guide's explicit model routes only when dispatching the corresponding work; fresh independent reviewers must exclude every relevant lexical author, asset author, and repairer. No worker may allocate outside its subpool or edit central files.

## Startup and ownership

Use Python 3.12 and jsonschema 4.26.0. This release directly reads two committed lexical shards and needs no aggregate materialization. Existing tools and specifications are pinned as dependencies. The repository's broader `content/requirements.txt` remains unchanged.

```sh
git clone https://github.com/ZiyFaw/language-learning.git starter-worker
cd starter-worker
git switch --detach "$RELEASE_COMMIT"
uv venv --python 3.12 /tmp/starter-venv
uv pip install --python /tmp/starter-venv/bin/python jsonschema==4.26.0
/tmp/starter-venv/bin/python content/production/starter/verify_release.py
/tmp/starter-venv/bin/python -m unittest discover -s content/production/starter -p 'test_*.py'
```

Read `guide-1.0.md`, the pinned content specifications, this README and the exact input packet. Reconcile PR #65's preparation as historical evidence; its checksum file is not a delivery manifest. Start a new content branch from the new release, preserving the old preparation branch. Never silently repin an existing consumed job.

With working Git transport, the existing claim tool supports an explicit manifest:

```sh
python content/production/parallel/claims.py identity --output /tmp/starter-identity.json
python content/production/parallel/claims.py --repo . snapshot
python content/production/parallel/claims.py --repo . update claim \
  --expected-sha "$OWNERSHIP_SHA" \
  --release-id mandarin-starter-20261106-v1 --run-id "$RUN_ID" \
  --token-file /tmp/starter-identity.json \
  --assignments content/production/starter/assignments.json \
  --assignment-id range-e000601-e000700
```

`RUN_ID` comes from the private identity file and `OWNERSHIP_SHA` from the just-read snapshot. Read back the claim and save its commit. All subsequent transitions use a fresh observed SHA. Transition `claimed → working`; deliver only after binding the exact final `delivery.json` SHA-256. A changed manifest requires `delivered → working → delivered`. Do not transition to integrated for staged output. A stopped incomplete/staged run may release from its actual state after durable handoff, following the existing protocol. Tokens never enter source, reports, or PRs.

### GitHub connector transport

At setup, shell Git failed to connect to the configured proxy while the authenticated GitHub connector worked. This is a transport issue, not a missing allocation. Do not disable the proxy or invent shell credentials. `claim_bridge.py` uses the unchanged `claims.apply` and snapshot validation to prepare the same transition for connector transport:

1. Fetch `git/ref/heads/content/parallel-ownership` with the GitHub connector. Fetch `ledger.json` **at that exact commit**, save its JSON locally, and preserve the SHA. Inspect conflicts; time does not confer ownership.
2. Create the private identity with the existing identity command above. Run:

```sh
python content/production/starter/claim_bridge.py claim \
  --snapshot /tmp/ownership-ledger.json --expected-sha "$OWNERSHIP_SHA" \
  --identity /tmp/starter-identity.json --output /tmp/claim-candidate.json
```

3. The candidate is **not a claim**. Through `github_create_blob`, store the candidate's `ledger` as JSON plus a newline. Use `github_create_tree` to create the single-file ownership tree (`100644`, blob, `ledger.json`). Use `github_create_commit` with `parent_sha` exactly equal to the candidate's `parent`.
4. Use `github_update_ref` for `content/parallel-ownership`, with `expected_sha` equal to the candidate's exact `expected_sha`, `sha` equal to the new commit, and `force=false`. The parented fast-forward plus expected-SHA check rejects a competing writer. Never use force or independent raw rewrites. A rejection requires inspecting a new snapshot and preparing a new candidate.
5. Fetch the ref and ledger again. Confirm run, scope, token hash, and state before dispatch. Preserve the returned claim commit. A lost response requires readback, not a replay. The same bridge accepts `transition` with `--expected-state`, `--target-state`, optional `--delivery-sha256`, and `release` with `--expected-state`. It intentionally does not expose recovery or integration-lock operations.

If shell checkout is unavailable, a connector-capable agent can retrieve the pinned Git tree and blobs and materialize only the files in `release.json.input_hashes` plus `release.json`. Preserve exact bytes; `github_fetch_blob` handles the large legacy reservation file. Save the responses from `GET /repos/ZiyFaw/language-learning/git/commits/RELEASE_COMMIT` and `GET /repos/ZiyFaw/language-learning/git/trees/TREE_SHA?recursive=1` as their decoded GitHub JSON objects. Run:

```sh
python content/production/starter/bootstrap_git.py --repo . \
  --commit-json /tmp/release-commit.json --tree-json /tmp/release-tree.json
python content/production/starter/verify_release.py
```

Use a new directory without `.git`. The helper verifies every tree, selected blob and commit hash, then creates a shallow sparse Git snapshot containing the exact immutable commit. Unknown commit serializations fail closed. `git show RELEASE_COMMIT:content/production/starter/release.json` then works for packaging. This is not a full checkout; missing historical files stay unmaterialized. The helper performs no network call and grants no remote ownership. A branch can be published with connector-created Git objects using the verified base tree; preserve all historical paths and publish only the run-owned staging path.

## Authoring inputs and assembly

Use `starter.py --help` and each subcommand's help. `test_starter.py` is a complete **synthetic engineering example**, not a Mandarin exemplar or actual approval. Never include those fixtures in production counts or source evidence. The assembler and validator are deterministic; they cannot judge Mandarin meaning or bilingual equivalence.

Each objective document records `entry_id`, a reserved `sense` with `id`, `entry_id` and `source_refs`, a reserved `pronunciation` with `id` and source-exact `pinyin_numbered`, reserved `patterns` with `id` and `sense_id`, `meaning_en`, `usage_constraints`, `remaining_inventory: unresolved`, exact `source_evidence` rows and hashes, and lexical `author` provenance. A separate high-reasoning reviewer supplies `review`, binding `starter.objective_hash(objective)` with decision `screened_for_starter`, identity, requested/actual model, reasoning, timestamp and an empty blocking-findings list. This limited screen is not a full sense inventory. The helper checks source and identity bindings; signed human editorial approval is not claimed.

An author job records job ID, author identity, requested/actual model, reasoning effort, objective hash, `template_id: starter-five-v2`, and all five `allocations` (`asset_id`, `family_id`). Listening and reading share one reserved listening family. The other situations must be independent or use the same family where materially adapted. Additional cross-entry family reuse requires central reconciliation.

Semantic input is a mapping of the five types to `text`, `instructions`, `payload`, `grammar_prerequisites`, `segments`, and `field_segments`. Payloads follow `asset.schema.json`. Receptive instructions must reuse the exact independently reviewed `value` of the profile-selected component in `content/production/starter/receptive-directions-v1.json`. Both modalities explicitly address one question. `directions.py` verifies the profile, modality/count reuse boundary and exact review hash; release verification additionally checks template/schema consistency. The original `content/production/components/receptive-directions-v1.json` remains unchanged and is for the older three-question format. Other prompts are self-contained bilingual fields; they are audited with the pack.

Authors provide contextual segmentation, pinyin, and glosses. Each segment has `surface`, nullable `entry_id`, `gloss`, and `pinyin`; only the frozen target may carry an entry mapping in this profile. Other tokens use explicit contextual scaffolds. Field segments contain `path` arrays and segments for every Chinese payload/instruction field discovered by `field_coverage.discover_fields`. The assembler computes exact UTF-16 offsets, evidence spans, duration estimates, counts and provenance. It does not select dictionary senses. Uncertain readings or semantic annotations become explicit flags for independent review.

```sh
python content/production/starter/starter.py objective /tmp/objective.json
python content/production/starter/starter.py assemble /tmp/objective.json \
  --job /tmp/author-job.json --semantic /tmp/semantic.json \
  --output "$RUN_PATH/bundles/e000601-r1.json"
python content/production/starter/starter.py validate "$RUN_PATH/bundles/e000601-r1.json"
```

Choose `RUN_PATH=content/staging/parallel/range-e000601-e000700/$RUN_ID`. Files are immutable: every output path must be new. Maintain a `current/` directory containing exactly one current bundle per entry; retain predecessor bundles, source packets, review files, flagged findings, and restart evidence in run history. Each current bundle embeds its complete revision history and audits. The assembly resets full-model and human review to pending, including after sampled audits. This is intentional.

The profile requires five records, a 50–70 Han receptive passage, exactly one A/B/C question, identical listening/reading passage and question with an explicit adaptation link, speaking rehearsal with hidden example and error/correction, and hidden writing references/feedback with separate 0–2 dimensions. Missing required reason scores content 0; a thin stated reason may score 1. Introductory examples must not reveal practice answers; linguistic auditors check that semantic condition.

## Sampling, blind audit and revisions

Record a seed before authoring. `report` uses all 100 assigned IDs for the reproducible ten-entry base sample, retains unavailable selections, fills from valid packs deterministically, and adds author/template coverage and flagged cases. If fewer than ten packs are valid, audit all available packs. Quality does not choose the base sample. Missing required audit evidence blocks the cohort's usable-pack claim; unknown/blocked IDs remain in the denominator.

```sh
python content/production/starter/starter.py report "$RUN_PATH/current" --seed "$AUDIT_SEED"
python content/production/starter/starter.py blind "$BUNDLE" \
  --reviewer "$REVIEWER_ID" --output /tmp/blind.json
```

Provide only the blind packet to the fresh reviewer. Save its answers as `{reviewer_identity, blind_sha256, recorded_at, answers:[{asset_id, question_id, answer}]}` **before** reveal. Then:

```sh
python content/production/starter/starter.py reveal "$BUNDLE" \
  --blind /tmp/blind.json --answers /tmp/answers.json --output /tmp/reveal.json
```

The reviewer checks all five records, target meaning, naturalness, bilingual equivalence, answer validity/evidence, independent module usability, annotation uncertainties, and intro leakage. Its report uses `scope: starter_sample`, identity and model provenance, high reasoning, timestamp, `reveal_sha256`, exact `bindings`, `flags_sha256: starter.digest(bundle.flags)`, five `decisions` with `asset_id`, `decision: pass` or blocking outcome and `blocking_findings`, plus `resolved_flag_ids`. An audit artifact embeds `blind`, `answers`, `reveal`, `report`. The author cannot supply independent approval for its own work. These artifacts attest procedural order; tooling cannot prove what a reviewer actually saw.

```sh
python content/production/starter/starter.py record-audit "$BUNDLE" \
  --audit /tmp/audit.json --output "$RUN_PATH/audited/e000601-r1.json"
```

Keep flags visible with stable issue IDs, asset ID/revision/hash, field, severity, evidence and next action. A current blocking audit quarantines the pack; unsampled records retain pending review. Do not delete a failing report to increase yield. The production lead must reconcile semantic concerns beyond what code can discover.

For a repair, a new job pins `predecessor_sha256 = starter.digest({objective, job, assets})` from the current bundle. Supply repaired semantic input and use `revise` with the same flags as `assemble`. This increments all five pack revisions, retains their exact predecessor bytes as structured records, regenerates annotations, and invalidates old audit bindings. A fresh audit covers the new pack. The same meaning and stable IDs remain; a changed objective needs explicit central reconciliation. Prior exposure remains attached to families and learner attempts to their original revisions.

## Delivery and restart

```sh
python content/production/starter/starter.py package "$RUN_PATH/current" \
  --output "$RUN_PATH/delivery-001" --seed "$AUDIT_SEED" \
  --ownership /tmp/public-ownership-binding.json --release-commit "$RELEASE_COMMIT"
python content/production/starter/starter.py delivery "$RUN_PATH/delivery-001"
sha256sum "$RUN_PATH/delivery-001/delivery.json"
```

The public ownership binding contains exactly `assignment_id`, `release_id`, `run_id`, and `claim_commit`, never the token. Its `release_id` is the preserved allocation release `mandarin-starter-20261106-v1`; the delivery manifest’s top-level `release_id` is the execution release `mandarin-starter-20261106-v2`. These identities deliberately differ and are validated separately. The new `starter-1.0` manifest carries exact file hashes, immutable release commit, all 100 states, audit coverage and honest quantities. Incomplete checkpoints are permitted and explicitly counted. Validation of files does not establish remote ownership: before delivering, verify the active run/scope and bind the exact manifest hash through the normal owner-authenticated transition. The coordinator independently verifies the delivered ledger hash before accepting staged output.

Retain PR #65's historical preparation, new draft PR/branch and commit, manifest path/hash, elapsed timings, open findings, ownership state, and exact next commands. Initial-primary and full-reserve readiness remain false; sampled audits are not full independent approvals. Stop/release or continue only within authorized scope. No unattended workers exist after this setup conversation ends.
