# Mandarin parallel production release v2

This is protocol 1.1.0, the independently reviewed correction for PR #62. It is a draft coordination release, not a learner publication. See [MIGRATION.md](MIGRATION.md) before resuming an existing run. The source release is `4b74a99aa07b5ddd8ff6ea357b440bb352835ad8`; original allocation manifests, reservations and frozen inputs remain byte-identical. No vocabulary is authored by setup. Use **one exact full `RELEASE_COMMIT`** for every worker, not the moving integration branch. `release.json` pins sources, specifications, policies, validators, tooling, components and exemplar revisions. `inspection.json` records current Pages verification, repository authority, branch heads and application contract gaps. The setup baseline is PR #58 at `601501d7b36c56d27f71d05b78fbf75d38d139ba`; PR #57 is historical only.

## Allocated scope

| Assignment ID | Inclusive stable entry IDs | Bounded cohorts |
| --- | --- | --- |
| wave-e000028-e000036 | e000028..e000036 | 28–30, 31–33, 34–36 |
| range-e000501-e000505 | e000501..e000505 | 501–503, 504–505 |
| range-e000506-e000510 | e000506..e000510 | 506–508, 509–510 |
| range-e000511-e000515 | e000511..e000515 | 511–513, 514–515 |
| range-e000516-e000520 | e000516..e000520 | 516–518, 519–520 |
| range-e000521-e000525 | e000521..e000525 | 521–523, 524–525 |

These are IDs, not frequency ranks. All 34 entries exist in the selected 3,000-entry corpus, with source evidence and unresolved whole-entry inventories. At the original allocation inspection, none had canonical taught senses, pronunciations, patterns or target assets. Subsequent worker checkpoints and active ownership are preserved; the remote ledger is authoritative now. The old queue's leases are released. Allocated means eligible to claim for lexical research; it does **not** mean a sense has been approved for authoring.

Each entry has explicit disjoint pools of 20 sense IDs, 40 pattern IDs, 10 pronunciation IDs, and 100 asset/family IDs per type. The exact lists and entry subpools in `reservations.json` are authoritative. Existing reservations, including unused ones, remain reserved. A local worker may choose only within its entry subpool. It must never compute a global next ID. Pool exhaustion is an **allocation dependency**: retain every supported sense, record blocked IDs and requested capacity, and wait for a coordinator's additive versioned amendment. Old assignment hashes remain historical evidence; never repin a consumed job.

## Scope and concurrency

Initial scope remains **3 listening + 3 reading + 3 speaking + 3 writing + 1 introduction per taught sense**, with all existing additional requirements and surplus assets retained. Complete the selected common senses and important constructions; source glosses need explicit dispositions, not automatic one-gloss-one-sense conversion. Whole-entry finalization requires independent evidence. An authored objective does not finalize the entry.

Full runtime reserves remain **three primary plus two replacement families per enabled receptive modality**. Report initial-primary and full-reserve results separately across all 15 nonempty module subsets. Family aliases, translations/adaptations, introductions and actual previous exposure matter. Structural checks with no learner history do not establish runtime suitability.

At most six assignment owners may be active globally, one assignment per unique run. Each conversation keeps at most three entries active, one author and one independent reviewer role, within existing account limits. Complete a cohort's initial draft objectives before opening another. Review may be sequential; concurrency is permission, not a demand to run more agents. User-specified identity, lineage, gate and reservation tooling delegation uses `gpt-6.1-terra` at high reasoning. Local author subworkers follow the existing bounded policies and cannot allocate IDs or mutate shared files. The coordinator alone owns integration and global registries.

## Start a separate conversation

Give it the full `RELEASE_COMMIT`, this repository, one assignment ID and this README. Its first steps are:

```sh
git clone https://github.com/ZiyFaw/language-learning.git WORKER_CHECKOUT
cd WORKER_CHECKOUT
git switch --detach RELEASE_COMMIT
python -m venv /tmp/mandarin-worker-venv
. /tmp/mandarin-worker-venv/bin/activate
python -m pip install -r content/requirements.txt
python content/tools/materialize.py
python content/production/parallel/verify_release.py
```

Use Python 3.12; see the pinned toolchain manifest. Keep materialized large files untracked; their committed shards are authoritative. `verify_release.py` verifies the original immutable release checkout. After integrations change canonical aggregates, create a separate checkout of the original release for this check; do not rewrite release hashes to fit the moving branch.

Read both full specifications, the content contract and `author-policy-0.4.md`, your `frozen/<assignment>.json`, and `inputs/<assignment>.json`. The latter contains exact existing lexical/source records, not newly authored senses. Perform lexical research and independent review, then freeze objective and family plans before lesson authoring. Review only development exemplars; no held-out evaluation material enters author prompts.

## Distributed ownership

The shared branch `refs/heads/content/parallel-ownership` holds `ledger.json`. All conversations, releases and coordinators use **this same branch**. Atomic Git compare-and-set updates detect overlapping entry ownership and reject stale snapshots. This is not a local flock and has no elapsed-time takeover.

Create a private identity file **outside** the repository, then read the remote ledger:

```sh
python content/production/parallel/claims.py identity --output /tmp/WORKER-identity.json
python content/production/parallel/claims.py --repo . snapshot
```

Copy `run_id` from your identity and `sha` from the snapshot. Keep the token private and preserve it securely for restart; it is never committed or put in a delivery. Claim the complete frozen assignment:

```sh
python content/production/parallel/claims.py --repo . update claim \
  --expected-sha OBSERVED_OWNERSHIP_SHA \
  --release-id mandarin-parallel-20261105-v2 --run-id YOUR_RUN_ID \
  --token-file /tmp/WORKER-identity.json --assignment-id ASSIGNMENT_ID
```

The tool derives the full entries from the unchanged v1 `assignments.json`, with v2 authorization through the pinned `migration.json`. Existing active claims retain their original release ID and must continue to use that ID for transitions; see MIGRATION.md. Read back the ledger and retain the returned claim commit. A rejected CAS is a conflict: read again and inspect the owner; never blindly retry or overwrite. A token proves a cooperating run's ownership; every writer still shares the existing GitHub account. The repository's protection entitlement is unresolved (issue #5); no per-agent server ACL or independent GitHub approval is claimed. Do not use raw branch rewrites, delete the ownership branch, or bypass the protocol.

For every transition first take a fresh snapshot and pass its exact SHA. Use `update transition --expected-state claimed --target-state working`, then `working → delivered --delivery-sha256 DELIVERY_JSON_SHA256`; the other arguments remain identical. Hash the exact final delivery.json before that transition. The remote owner binds this hash with its token; the coordinator verifies it without receiving the secret. `delivered → working` is allowed for a requested repair and clears the old delivered hash. Any package change requires a fresh owner-authorized delivered transition. `delivered → integrated` occurs only after the coordinator verifies the actual integration commit. `update release --expected-state integrated` relinquishes ownership. A stopped incomplete run may release from its actual state only after preserving handoff evidence. Stopping does not clear ownership automatically.

After a crash, verify the remote ledger, exact run/token/scope and output hashes; resume the same run when valid. If the token is lost or the owner cannot resume, only the coordinator may use `recover` with the exact old run/state/ref, `--reason`, and `--recovery-evidence` pointing to a committed repository-relative recovery record. Inspect the old outputs and contact/stop the old owner first; absence or elapsed time alone is insufficient. Recovery releases the old claim but never authorizes content replacement; claim anew with a new identity and preserve the former claim commit. Commit history retains every ownership state.

## Delivery and isolated validation

The exact format is [FORMAT.md](FORMAT.md) and [delivery.schema.json](delivery.schema.json). A package is `delivery.json` plus `files/<original-repository-relative-path>`. Own only `content/staging/parallel/<assignment>/<run>/`. Use manifest version `1.1` for new or migrated multi-author work. Preserve immutable input packets, actual author/reviewer identities, independent review reports, blind answers and subsequent key reveal, predecessor revisions, local annotations and contextual decisions. Bind every asset revision to its actual frozen author or repair assignment, and lexical review history to its actual lexical author and repair assignments. The package `author_identity` is a compatibility label, not the source of v1.1 review independence. See FORMAT.md. Use the versioned nested packet helper documented in [PACKETS.md](PACKETS.md); the historical helper remains untouched. All dependencies and file bytes are hashed. Review acceptance always binds the current revision and content hash. A corrected annotation is a revision, not a reason to reuse stale acceptance.

Do not edit aggregate lexicons, the global ID registry, acceptance ledger, family manifest, scope, shards or corpus reports. Supply lexical JSONL deltas and asset JSONL using the existing schemas. Historical embedded content-relative references stay byte-identical; the package inventory addresses their repository-relative locations.

```sh
python content/production/parallel/delivery.py PACKAGE_DIRECTORY --repo IMMUTABLE_RELEASE_CHECKOUT
```

A package records required, authored, mechanically valid, model-reviewed and accepted-draft quantities per sense/type; unresolved whole-entry inventories; blocked IDs, findings, remaining quantities and concrete restart commands. Its canonical coverage is zero until integrated. An incomplete checkpoint is valid when honest; a complete initial bank does not imply full replacement reserves or publication.

For tools that need aggregate lexicons, copy the materialized release into a disposable validation directory, merge only that assignment's deltas there, and run the existing annotation/validation tools in that copy. Keep all evidence at its original relative path when copying it back to the package. `batch_check.py` isolates report writes for local asset checks; it still needs the correct aggregate context. Corpus checkpoints and shard writes belong only in disposable integration candidates. See [INTEGRATION.md](INTEGRATION.md) for the tested prepare procedure and limitations.

## Integration and readiness

One coordinator acquires the remote integration lock, verifies the frozen release and the worker's delivered claim, and prepares an isolated candidate against the fetched integration head. Explicit prior reconciliation receipts are required for unrelated canonical additions. They retain both historical and new hashes; semantic dependencies never silently drift. The integrator checks current compatibility, preserves historical evidence, rejects collisions/stale revisions, imports only accepted current assets, reruns canonical coverage and family checks, and refreshes committed shards.

`publish_candidate.py` commits only content changes. Its push uses **one atomic two-ref transaction**, with exact leases on the integration head and the ownership ledger; success also releases the coordinator lock. A recovery racing the push rejects the entire transaction. If the server cannot support atomic pushes, stop integration; do not fall back to independent writes. No application files, contracts, root settings or migrations change. This operation integrates drafts; it never merges a PR or publishes learner content.

After a lost push response, compare the candidate commit to the remote integration head and ownership history before retrying. Never replay an already integrated package. Preserve pre-integration revisions and rejected reviews; post-integration semantic revisions require an explicitly reviewed new release/migration, not ID reuse or silent replacement.

Setup readiness means these manifests, tools and tests are prepared and pinned. Draft acceptance is mechanical validity plus independent nonblocking exact-revision review. Publication remains blocked by qualified Mandarin review, audio, final sense/HSK/source-rights decisions, application adapters, actual learner-knowledge and exposure checks, and held-out empirical grading evaluation. No model review closes those gates.

Setup stops after the common release is pushed. Workers must be started explicitly in their separate conversations; this setup starts no authoring and leaves no background production running.
