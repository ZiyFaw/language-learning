# Incomplete range checkpoint: e000516–e000520

Initial written-content production is blocked by the pinned delivery protocol's single-author identity restriction. No lesson assets or frozen lexical objectives are delivered. This checkpoint preserves evidence and precise restart work; it is not a substitute content bank.

Release: `4b74a99aa07b5ddd8ff6ea357b440bb352835ad8` (`mandarin-parallel-20261105-v1`). Integration branch: `content/mandarin-parallel-20261105`. Range branch: `content/mandarin-parallel-e000516-e000520-ee29b614`. Run: `ee29b614cbf61a7b3188ae02b9097cd5`. Initial claim commit: `121ef6749dd993f4b4553564f07eb299b6d45770`. The private ownership token is outside Git; only its hash is recorded.

| Stable entry ID | Form | Source rank | Teaching-order rank | Initial written assets still missing, lower bound |
|---|---|---:|---:|---:|
| e000516 | 回 | 537 | 515 | 13 |
| e000517 | 如此 | 538 | 516 | 13 |
| e000518 | 媒体 | 539 | 517 | 13 |
| e000519 | 才能 | 540 | 518 | 13 |
| e000520 | 整个 | 541 | 519 | 13 |

At least 65 assets remain: 15 listening, 15 reading, 15 speaking, 15 writing and 5 introductions. These are lower bounds before sense adjudication, not a one-sense decision. The unreviewed 回 proposal would require additional coverage if its three proposed taught objectives are retained. No reserved sense, pronunciation, pattern, asset or family ID has been used. All five inventories remain unresolved. Existing canonical target assets: zero for every assigned entry.

## Verified baseline

GitHub repository ID 1445234196 is owned by ZiyFaw and private; the connected principal is ZiyFaw with pull/push access. The isolated checkout uses the exact supplied release. Other runs claimed disjoint ranges; the first claim attempt correctly rejected a stale ownership snapshot, followed by an inspected fresh snapshot and successful CAS. The release tree has no AGENTS.md; current main's engineering instructions and relevant implemented contracts were read without changing them. Both current full specification Pages are byte-identical to the committed snapshots. Application adapter gaps remain unchanged.

Reconstruction/source checksums and all release hashes passed. Startup suites: 43 protocol tests and 118 content-tool tests passed. The original specification, schema, source, tool, global manifest and canonical aggregate bytes remain unchanged. No application code, root configuration, migrations, shared tools or global reports were edited.

## Confirmed dependency and separate helper limitation

`delivery.py:157` requires every frozen author envelope's actual `worker_identity` to equal one `author_identity` in the package. The required bounded multi-author workflow cannot be represented truthfully. The synthetic single-author control passes; adding a second author fails with `author assignment identity or input pins missing`. Choosing the other identity merely reverses which job fails. Reviewer-independence checks also use the single value. Relabeling distinct authors as one identity is not an acceptable repair.

The existing packet helper also generates flat `staging/<job_id>/` evidence that delivery rejects outside the run-owned nested prefix. Slashes in job IDs, moving an original assignment, and nested writes fail the helper's actual guards. This proves a helper-integration limitation, not that same-format manual nested packet assembly is impossible. The tooling addendum preserves that qualification. The independent single-author restriction remains sufficient to block complete delivery under the requested distinct-worker rules.

See `TOOL-PROTOCOL-ee29b614/findings.json`, `addendum.json`, `regression.py` and `regression-output.json`. The requested Terra/high worker produced the investigation; the lead reran its regression against the unchanged release. Synthetic answers are fixture data, not linguistic reviews. Proposals are textual and isolated; no validator was modified or bypassed.

Required integration-owner action: issue a reviewed, versioned central amendment that binds each asset to its actual author assignment, checks reviewer independence against the relevant actual author(s), and preserves existing single-author compatibility. Include distinct-author/disjoint-allocation and conflicting-identity negative tests. Reconcile the nested review workflow through tested helper support or an explicitly documented same-format procedure. Preserve this release and consumed hashes; a successor release requires an explicit restart/migration decision, not silent repinning in this run.

## Preserved research and readiness

`LEX-e000516-ee29b614/proposal.json` is a source-backed editorial proposal, pending independent lexical review. It distinguishes return/turn-back, reply and occurrence-counting candidates; retains literary-section, Hui-ethnonym and curve/revolve dispositions; and qualifies 迴/逥 mappings. Its 56 evidence rows, four headword rows and input hashes were checked. Its grouping, deferrals and nine proposed patterns are not frozen or approved. The lead has not allocated stable IDs or adopted its sense inventory. Exact remaining linguistic questions are in the worker handoff.

Source excerpts for 如此 and 媒体 are preserved as evidence only. 才能 and 整个 remain at their pinned candidate records. The next lexical work must distinguish 才能 as a noun from the separate 才 + 能 construction and examine citation versus contextual pronunciation for 整个.

| Stage | Written assets |
|---|---:|
| Generated | 0 |
| Mechanically validated | 0 |
| Independently linguistically reviewed | 0 |
| Accepted draft in package | 0 |
| Integrated canonical coverage | 0 |
| Human-approved | 0 |

Initial-primary readiness: false. Full-reserve readiness: false. No taught objective is ready for any of the 15 module subsets; the unallocated objectives are not vacuous passes. No family plan has been frozen. No audio was generated; no duration was measured. Nothing was merged or published. Model routing requests are recorded; exact runtime model identifiers and usage/cost are unavailable, so they are not asserted.

The delivery schema's `progress.required: 0` counts only frozen taught senses; none exist. It does **not** mean this range has no work remaining. The separate lower-bound quantities and all five unfinished IDs are explicitly preserved in `checkpoint-state.json` and `delivery/delivery.json`.

## Restart inspection

From a fresh isolated checkout of this branch, using Python 3.12 and the pinned requirements:

```sh
python content/tools/materialize.py
python content/production/parallel/verify_release.py
python content/production/parallel/delivery.py content/staging/parallel/range-e000516-e000520/ee29b614cbf61a7b3188ae02b9097cd5/delivery --repo .
python content/staging/parallel/range-e000516-e000520/ee29b614cbf61a7b3188ae02b9097cd5/TOOL-PROTOCOL-ee29b614/regression.py
python content/production/parallel/claims.py --repo . snapshot
```

Then read `ownership-final.json`, `ledger.json`, the delivery inventory and the integration owner's amendment. The stopped run's claim is explicitly released after this checkpoint is pushed; do not assume it remains active or reuse ownership without a documented claim/recovery step. Never print or commit the identity token. If it is unavailable, follow the documented coordinator recovery procedure rather than inventing an owner.

After the central dependency is resolved and the next release is explicitly authorized, recheck scope, current ownership, reservations, canonical state and historical input compatibility. Resume with independent lexical review of the preserved 回 proposal after lead ID allocation; research and review every selected sense of the remaining entries; freeze objective/family plans; then author and validate bounded modality jobs with fresh reviews. Do not treat this research proposal as a cleared author packet.

Execution stops at this checkpoint. Worker handoffs are preserved and no background production is scheduled. Final remote ownership closure is recorded separately in `ownership-final.json` so the exact delivered package hash remains immutable.
