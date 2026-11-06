# Starter production checkpoint 004

Execution pin `d9ee1b4167850a3ccab9809d8e53cb36379cc7dd`, release `mandarin-starter-20261106-v2`, profile `mandarin-starter-1.0.1`, template `starter-five-v2`. Allocation/claim release `mandarin-starter-20261106-v1` is intentionally unchanged.

Run `90533a6e2fa45b74784356e32406da80`; branch `content/mandarin-starter-v2-e000601-e000700-90533a6e`; draft PR #68. PR #65/#67 historical preparation is retained unchanged.

Delivery `content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/delivery-004/delivery.json`, SHA-256 `be54c7c90c0000df71b7f04292b772204e721fa28b130d46f82274311f57d205`. This intermediate snapshot has 15 packs/75 current mechanically valid records and 45 predecessor records. All 75 current records have actual audit evidence; 65 records in 13 packs have passing whole-pack scoped audits. Across history: 120 unique asset revisions audited, 130 recorded review decisions. Full independent and human approval remain zero; initial-primary/full-reserve/publication readiness remain false.

The pinned cohort gate reports 0 starter-complete, 18 partial/in progress, 2 quarantined, 80 unstarted. e000606/e000607 retain blocking revision-2 audits after their one permitted repair, so the cohort claim stays blocked. Do not discard failing evidence or attempt a second first-pass repair. Entries 601–615 have lesson packs; objectives 616–618 are independently screened and frozen, with fresh AUTH-616-618-v2 packet ready. LEX-619-620-v2 is active at snapshot; its owned output directory and handoff are excluded to prevent races. Its complete immutable input packet is included. Inspect live workers and local ledger before restarting; later local work may have advanced beyond this snapshot.

Ownership was freshly confirmed active/working at commit `6d9c01372dd712915faef6dd7e58437cdb61ea7f`, with exact scope and private identity verified. This checkpoint does not bind final delivery or release ownership. Inspect a new remote snapshot before any transition. Private identity remains outside Git at `/tmp/starter-601-700-identity.json`; elapsed time never grants a takeover.

```sh
python content/production/starter/verify_release.py
python content/production/starter/starter.py delivery content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/delivery-004
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/status.py
```

After the active lexical author has actually supplied a stable handoff, reconcile its lease, then prepare its fresh independent screen:

```sh
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/objective_packets.py prepare 619 620
```

Dispatch a fresh gpt-6.1-sol high reviewer using that bounded packet. Once the author slot is free, dispatch fresh gpt-6.1-sol medium to the existing `packets/AUTH-616-618-v2.json`; do not rewrite the consumed packet. Use at most one author and one reviewer, and at most five active entries. Freeze 619–620 only after passing source-bound screens, then prepare its new author packet. Save blind answers before reveal and preserve exact revisions, flags and review bindings. No second repairs for 602/603/605/606/607/608/611/612/615. Unsampled records remain pending independent review.

Continue through e000700 without treating the missed 90-minute planning target as a stop. `assignment-forms.json`, `ledger.json`, `status.json`, `report.json` and `improvement-queue.json` carry exact forms, phases, provenance, open inventory and findings. The normal Git transport has recovered; bare transport path is recorded in the ledger, while the production checkout remains at the pinned release. Publish only the run-owned staging paths with normal fast-forward pushes.

Before stopping: reconcile every worker and lease, package and validate actual current output, bind its exact final manifest hash through the released ownership protocol, push/update draft PR, and release/suspend from the actual state. No merge, canonical integration, audio, publication or human approval is included.
