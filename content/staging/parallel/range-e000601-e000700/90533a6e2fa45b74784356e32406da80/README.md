# e000601–e000700: verified starter release, blocked directions checkpoint

The release verifies and the allocation was claimed correctly. A newly identified shared listening-direction conflict blocks lesson authoring for all 100 entries. This is a pre-authoring checkpoint, not a usable starter delivery. PR #65 and its preparation commit `01d2abe8ebe618dc3f011c5be2ab92e1594d827c` remain unchanged.

## Pin, allocation and provenance

- Repository `ZiyFaw/language-learning`, ID 1445234196, verified private, connected actor ZiyFaw with push permission.
- Immutable release `8817996795452ceff95ad17c5be56f6708c402ff`; release ID `mandarin-starter-20261106-v1`; protocol `starter-1.0`; profile `mandarin-starter-1.0.0`.
- New branch `content/mandarin-starter-e000601-e000700-90533a6e`, based on the exact release; integration destination `content/mandarin-starter-release-20261106`.
- Run `90533a6e2fa45b74784356e32406da80`; assignment `range-e000601-e000700`; exactly 100 stable IDs. [entries.tsv](entries.tsv) contains every actual form, source rank and teaching-order rank.
- Isolated sparse checkout `/workspace/mandarin-starter-601-700-88179967`, reconstructed by the release's own bootstrap from connector-fetched objects. All 38 selected files, tree and exact commit were verified. Shell proxy transport remained unavailable; no credentials or proxy settings were changed.
- Release verification passed; 41 starter unit tests passed with Python 3.12.14/jsonschema 4.26.0. These engineering tests do not establish linguistic correctness.
- Requested lead `gpt-6-astra/high`; actual parent route is not exposed and remains null. Lexical author, compatibility reviewer and objective reviewer were fresh explicitly routed `gpt-6.1-sol/high` workers, with actual route null where not exposed. No routine lesson-author worker ran. One author/one reviewer release limit was observed.

## Precise dependency

The profile and schema require exactly one receptive question. But `starter.py:203` demands exact instructions equal to the old listening component:

> 听录音，回答三个问题。  
> Listen to the recording and answer the three questions.

The component's reuse boundary explicitly permits only the three-question format. The sole starter template repeats that wording. Correcting it locally would fail the unchanged validator and alter a shared dependency outside this run's authority.

The independent high-reasoning [compatibility report](reviews/DIRECTIONS-REVIEW-001.json) binds seven exact release source hashes and records no supported workaround. It is not a lesson audit. The run-local [regression](direction_regression.py) shows the released synthetic one-question fixture passes with inaccurate directions, while a structurally valid correction to one-question directions fails **only** the exact-component requirement. The [r2 result](direction-regression-result-r2.json) is the current reproduction; the initial result is retained as history. Synthetic fixtures are excluded from all production quantities.

Central owner next action: independently review and version truthful one-question bilingual listening directions with an explicit one-question reuse boundary; update starter template and component selection consistently; publish an amended immutable release and migration guidance. Preserve the old component and provenance. No shared validator/profile/component was changed here.

## Work preserved and quantities

Five narrow lexical objectives were proposed for 联系, 警察, 记录, 不仅 and 人物. All five passed independent screening with no blocking or minor findings. Their exact frozen copies and reviews are recorded under `reviews/LEX-REVIEW-601-605-001/` and `objectives/frozen/`. Original proposals remain byte-for-byte under `objectives/LEX-601-605-001/`. All five frozen objectives also passed the released objective checker. An objective screen is not a whole-entry inventory or lesson approval.

All additional known senses, readings, constructions and unresolved alternate-form mappings remain outstanding. The other 95 entries retain their pinned source evidence in the release packet and historical PR #65 inventory. No neighboring IDs were substituted.

Final vocabulary categories: **0 starter-complete; 0 in progress; 100 blocked; 0 deferred; 0 not yet started**. Partial lesson packs: 0. Existing completed packs retained: 0. Lesson assets generated: 0; mechanically validated: 0; sampled/flagged lesson assets audited: 0; full model approvals: 0; human approvals: 0; quarantined asset revisions: 0. At least 500 starter assets remain. All whole-entry inventories and full-bank requirements remain unfinished.

Initial-primary readiness: false. Full-reserve readiness: false. Starter usability: false. No audio, family allocations for authored assets, blind/reveal lesson audit, repair revisions, canonical imports, human approvals or publication occurred. The deterministic audit seed was frozen before authoring: `starter-601-700-90533a6e-20261106`.

## Ownership and delivery

The release's actual bridge prepared the standard claims.apply transition. Connector publication used the exact parent, expected-SHA fast-forward, and readback. Claim commit: `40c688fac42fda95accd19901cee70ceadd3d4da`; transition to working: `f3f753cdec70394acb957bb28bb34fe3091f73d3`. The private identity remains outside Git at `/tmp/starter-601-700-identity.json`; no token is in these files.

After durable push 44afeb0448a7f79da50bb8ed86076246f7181acd and draft PR #67, ownership was released from working at 8253e68d3c157c5e7227da9a3c746e4610f14eaf. Exact readback confirmed status released, last state working. The receipt is in `ownership-final.json`. No claim of delivered/integrated state is made. All three workers have completed and all local leases are released. Execution has stopped on the documented central dependency.

No release-defined delivery.json exists: the package helper rejects an empty current-bundle directory with `bundle directory is empty` (receipt: empty-delivery-attempt.txt). Creating fake assets or a private delivery manifest would be incorrect. Therefore no delivery-manifest hash can be bound. CHECKPOINT-SHA256SUMS identifies preparation files only and is not a delivery manifest. Canonical integration remains with the central owner.

## Restart commands

Reproduce the unchanged release and exact blocker in this checkout:

```sh
cd /workspace/mandarin-starter-601-700-88179967
python content/production/starter/verify_release.py
python -m unittest discover -s content/production/starter -p 'test_*.py'
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/direction_regression.py
```

After a centrally authorized corrected release, follow its README/bootstrap and verify its exact hash. Inspect fresh ownership at `refs/heads/content/parallel-ownership`, preserve this run's history and token, and obtain a documented claim/migration before authoring. Do not repin consumed objective jobs in place. A fresh claim against this release, only if still appropriate under the central migration, uses:

```sh
python content/production/starter/claim_bridge.py claim \
  --snapshot /tmp/starter-601-700-resume-snapshot.json \
  --expected-sha "$OWNERSHIP_SHA" \
  --identity /tmp/starter-601-700-identity.json \
  --output /tmp/starter-601-700-resume-candidate.json
```

Here OWNERSHIP_SHA must be the newly retrieved exact commit, and the snapshot must be fetched at that commit. Publish the candidate with the documented parented connector CAS and verify readback; the local candidate alone grants no ownership. Resume from exact screened-objective hashes only after the new release's compatibility procedure accepts them.

## Improvement queue

1. P0 central owner: corrected reviewed single-question component and consistent starter release pins/migration.
2. P1 lead after compatibility/ownership verification: retain or reconcile five independently screened objectives; prepare and screen the remaining 95 without completing their sense inventories by assertion.
3. P1 author/reviewer lanes: generate 500 missing assets in bounded batches, all mechanical gates, reproducible sample plus flagged review, blind-before-reveal, at most one repair with independent recheck.
4. P2 editorial owners: expanded sense/construction research, full bank and reserve families, full annotation review, qualified human review, later application compatibility and authorized publication.

Observable timing, exact outputs and contributors are in ledger.json and the final PR. Token usage and monetary cost are unavailable. This run did not perform one-time shared engineering. No application files, canonical aggregates, schemas, global registries, visibility or spending settings changed. No merge or learner publication.
