# Closed-run handoff and future editorial work

Branch `content/mandarin-starter-resume-20261119`, draft PR #74. Repository `ZiyFaw/language-learning`. Run ID `5264ad76726820e6e51f4ec85d2990e9`; execution pin `d9ee1b4167850a3ccab9809d8e53cb36379cc7dd`; profile `mandarin-starter-1.0.1`; allocation release remains `mandarin-starter-20261106-v1`.

Generation is complete: all missing e000651–e000700 have drafts, and the combined 100-entry scope has 500 mechanically valid current records. No entries remain unstarted. Read FINAL-HANDOFF.md, validation/ownership-closure.json, ledger.json, validation/delivery-final-100-progress.json and improvement-queue.json. This run is stopped, all workers are reconciled, and its ownership claim is released in delivered state. No unattended work continues. The exact final manifest is bound to durable content commit `5047b2b72d28242d94cb4bde9247e738f9d2b037`.

Remaining work is a future editorial and independent-review cycle. Quarantines e000606/e000607/e000618/e000662 still block cohort approval; unreviewed packs and minor findings remain explicit. Do not regenerate the missing range or overwrite this closed run. Follow the applicable pinned guide in any future cycle; this run used one author plus one fresh independent reviewer, at most five active entries and two waiting audit packets. Workers could not spawn workers. Starter generation remains staged written content only.

The new run began with all 50 previous packs copied byte-for-byte (receipt: validation/retained-first-50.json). Do not edit the original run or replay consumed jobs/builders. New content is e000651–e000700. Every first-pass repair is limited to one; preserve failed reviews and predecessor revisions. Unsampled records remain pending independent review. Historical e000606/e000607 failures and e000618 report-precedence dependency remain untouched.

The private identity at `/tmp/starter-resume-identity.json` and public ownership.json now identify a historical released claim. Never print or commit the token. A future authorized cycle needs a fresh private identity and a fresh ownership snapshot through the released claim tool for the exact allocation. Do not reuse the historical token, reclaim another owner, or infer ownership from time. Verify the actual remote run/scope/state before any mutation; this document is not proof of current ownership.

From repository root, standard pinned commands:

```sh
python content/production/starter/verify_release.py
python content/production/parallel/claims.py --repo . snapshot
python content/production/starter/starter.py delivery content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2/delivery-final-100
python content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2/progress.py
```

Run-local tools are retained as provenance: coordinate.py prepared lexical/blind/reveal packets and assembled exact selected sources; objective_packets.py prepared independent screens/freezes; prepare_author.py created fresh author packets; apply_repairs.py applied exactly one bound revision; refresh_queue.py collected immutable findings. See each consumed packet and pinned starter README for schemas. Do not replay builders over repaired bundles, replace consumed sources, refresh the closed queue, or attempt a second first-pass repair. Preserve all predecessor revisions and failed reviews.

The immutable final delivery uses the original audit seed `starter-601-700-90533a6e-20261106` and execution pin. Its manifest SHA-256 is `306a97400d3b35f2b59450de0b8920685356a28b60cb02b8887417f5a4fb10d3`. Delivery and release readbacks are saved under validation/. Future packages must use a new run/delivery location and the released ownership workflow; preserve this package. Canonical integration remains the integration owner's responsibility.
