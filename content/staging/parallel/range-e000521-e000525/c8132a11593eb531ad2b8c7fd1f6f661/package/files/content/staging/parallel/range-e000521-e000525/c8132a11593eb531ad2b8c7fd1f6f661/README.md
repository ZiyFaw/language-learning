# e000521–e000525: incomplete production checkpoint

The release's delivery contract blocks the requested lesson workflow. This checkpoint preserves completed lexical research, actual independent reviews and repaired predecessors for exactly five entries. It does not claim completion of their initial written assets, canonical integration, human approval or publication.

| Entry | Form | Source rank | Teaching-order rank |
|---|---|---:|---:|
| e000521 | 来自 | 542 | 520 |
| e000522 | 经过 | 543 | 521 |
| e000523 | 群众 | 544 | 522 |
| e000524 | 选举 | 545 | 523 |
| e000525 | 以下 | 547 | 524 |

The immutable base is `4b74a99aa07b5ddd8ff6ea357b440bb352835ad8`. The branch is `content/range-e000521-e000525-c8132a11593e`, targeting `content/mandarin-parallel-20261105`. Repository owner/private visibility, credentials, concurrent claims, current activity, application contracts and current Pages were inspected. The current Pages differ from committed specification snapshots only in final-newline serialization. No semantic specification drift was found. Startup reconstruction/source checksums, release verification, 43 parallel-protocol tests and 118 existing content-tool tests passed; evidence is retained under `evidence/`.

## Why lesson production stopped

The independently reproduced findings are in [tooling-review/findings.json](tooling-review/findings.json), with [regression.py](tooling-review/regression.py). They require a central, reviewed, versioned amendment:

1. New review packets must live at direct `staging/<job_id>/` paths under the pinned tools, but the delivery validator permits new payloads only under `content/staging/parallel/<assignment>/<run>/`. Nested packet jobs fail. Direct packets cannot be packaged at their original paths as nonexistent immutable dependencies. Changing the validation checkout to make them appear pinned is invalid.
2. Every frozen author assignment must equal the manifest's single `author_identity`, so a package cannot preserve distinct actual author workers required by the routed, bounded workflow. Relabeling workers would falsify provenance. A reviewed per-asset author binding and compatible schema/validator/integration changes are needed.

No shared validator, schema, reusable component, canonical lexical aggregate, coverage ledger, materialization shard or application contract was changed. The isolated proposal includes regression controls, not a local standards fork. Other ranges reported the same defects in disjoint draft PRs; this range was not reassigned or rebased.

## Reading this checkpoint

[checkpoint.json](checkpoint.json) is the lead's current entry/objective accounting. [package/delivery.json](package/delivery.json) uses the release's exact delivery schema and original repository-relative evidence paths. Its `files/` directory holds immutable byte-identical copies. Lexical authors and independent reviewers are recorded in their original envelopes and reports; the manifest's coordinator identity does not claim authorship of their linguistic work. No lesson author envelopes or asset-review approvals exist.

There are nine selected scoped or frozen objectives, requiring **117 currently identified initial assets**: 27 listening, 27 reading, 27 speaking, 27 writing and nine introductions. Every lesson stage is zero: authored, mechanically valid, independently model-reviewed, accepted draft, human-approved and integrated. Known missing quantity is 117. Whole-entry evidence gaps in 来自 and 群众 remain open and may expand the inventory; 117 is not a claim that all common-use requirements are finalized.

Current lexical rows under `current/` are an assembly of exact reviewed records, without rewriting author bytes or claiming every row is approved for teaching. `frozen/` contains only objectives actually approved by independent review and frozen by the lead. Superseded lexical proposals and their reviews remain alongside v2 repairs. `s000708` was retired into `s000706` before freeze and must never be reused. `id-uses.json` accounts for historical reserved-ID uses. No asset or family IDs have been consumed.

Both initial-primary and full-reserve readiness are false. The pinned family checker tests all 15 nonempty modality subsets for each of the nine selected objectives, separately for the two gates: 135 checks per gate, zero passes with zero assets. These diagnostics are structural only; no learner history, human approval, audio or application readiness is implied.

The two remaining source gaps are not hidden as rare senses: 来自's non-geographical source/origin extension, and 群众's political-status use plus important individual/classifier and modifier constructions. Exact findings and next actions are in the latest review reports. Supplemental evidence needs the integration owner's versioned source-manifest process; this run did not introduce sources or infer HSK levels.

## Ownership and restart

Run: `c8132a11593eb531ad2b8c7fd1f6f661`. The token is outside Git. `ledger-at-delivery.json` is an immutable stage snapshot; `ledger.json` and `final-receipts/ownership-final.json` record the final lifecycle after package hashing. The package deliberately excludes these later mutable receipts. Always treat the remote ownership branch as authoritative. A stopped incomplete run may release after preserving its handoff; a released claim does not authorize automatic resumption. Inspect existing work and acquire a new documented claim, or use the documented coordinator recovery procedure when applicable. Never overwrite this run's evidence.

These exact commands reproduce checkpoint validation in the current workspace; they do not authorize authoring while the blockers persist:

```bash
cd /workspace/mandarin-e000521-e000525
/tmp/mandarin-521-venv/bin/python content/production/parallel/delivery.py content/staging/parallel/range-e000521-e000525/c8132a11593eb531ad2b8c7fd1f6f661/package --repo /tmp/mandarin-521-frozen-clean
cd content
/tmp/mandarin-521-venv/bin/python staging/parallel/range-e000521-e000525/c8132a11593eb531ad2b8c7fd1f6f661/tooling-review/regression.py
cd ..
/tmp/mandarin-521-venv/bin/python content/production/parallel/claims.py --repo . snapshot
```

If the disposable checkout is unavailable, rebuild an isolated copy of the exact release, materialize only its clean canonical files, and use it as the `--repo` target:

```bash
cd /workspace/mandarin-e000521-e000525
P521_VERIFY_ROOT=$(mktemp -d /tmp/p521-verify-XXXXXX)
git clone --local --no-hardlinks . "$P521_VERIFY_ROOT"
git -C "$P521_VERIFY_ROOT" switch --detach 4b74a99aa07b5ddd8ff6ea357b440bb352835ad8
(cd "$P521_VERIFY_ROOT/content" && /tmp/mandarin-521-venv/bin/python tools/materialize.py)
(cd "$P521_VERIFY_ROOT" && /tmp/mandarin-521-venv/bin/python content/production/parallel/verify_release.py)
/tmp/mandarin-521-venv/bin/python content/production/parallel/delivery.py content/staging/parallel/range-e000521-e000525/c8132a11593eb531ad2b8c7fd1f6f661/package --repo "$P521_VERIFY_ROOT"
```

After the integration owner supplies the central delivery amendment and required source decisions, preserve historical release hashes, record explicit compatibility/reconciliation, and revalidate affected objectives before continuing the 3/3/3/3/1 loop. Do not silently move this assignment to another release or rerun builders over repaired source records. `assemble_checkpoint.py` only assembles this checkpoint and refuses to rebuild after its final ownership receipt exists. It is not a replacement for shared validation or linguistic review.

No content production continues in the background after this run stops. The final receipt and draft PR preserve the exact stop state and commit.
