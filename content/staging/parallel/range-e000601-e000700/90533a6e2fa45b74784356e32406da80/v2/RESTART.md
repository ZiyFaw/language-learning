# Staged starter production checkpoint

Execution pin `d9ee1b4167850a3ccab9809d8e53cb36379cc7dd`, release `mandarin-starter-20261106-v2`, profile `mandarin-starter-1.0.1`, template `starter-five-v2`. Allocation/claim release remains `mandarin-starter-20261106-v1`.
Run `90533a6e2fa45b74784356e32406da80`, branch `content/mandarin-starter-v2-e000601-e000700-90533a6e`, draft PR #68. PR #65/#67 preparation and their exact historical evidence remain unchanged.

Intermediate delivery: `delivery-003/delivery.json`, SHA-256 `cd28deb61601bf5c12147849a6254c9b3bbf1ea24c5a560603f81108802c5d8b`. Snapshot includes 15 current packs/75 mechanically valid records. Categories: 0 starter-complete, 13 partial/in progress, 2 quarantined, 85 unstarted. Quarantined e000606/e000607 exhausted one repair. The pinned required-audit cohort gate keeps usable-pack count zero; failures remain present. Nine packs pass their individual checks (45 current records with passing scoped audit evidence). Fifty-five current records have actually been audited; history covers 90 distinct asset revisions/100 review decisions. There are 35 predecessor revisions alongside 75 current records. Full independent/human/publication approvals and initial-primary/full-reserve readiness remain false.

Current pending work: full flagged-case audit `AUD-611-613-v2` is active; revised e000615 awaits fresh audit `AUD-615-r2-v2` (blind packet prepared but not dispatched at snapshot). e000615's one repair is consumed. Its source, handoff and exact revision are included. No second first-pass repair is allowed. Final worker results may have advanced locally after this snapshot: inspect live agents and ledger before resuming.

Ownership remains active/working. This is not final owner-authenticated delivery and no ownership is released by this checkpoint. Inspect a fresh remote ownership ref and exact ledger, using the release README's connector/claim bridge protocol and private identity `/tmp/starter-601-700-identity.json` outside Git. An active claim cannot be taken over merely because time elapsed.

The active AUD-611-613-v2 output directory is excluded from this snapshot. Its ten immutable packet/blind/answer/reveal inputs are preserved under `checkpoint-handoffs/push-003/`; hashes and original paths are in `inputs.json`. The restore command below refuses to overwrite a differing artifact. It restores inputs only, never asserts a completed review or grants a lease.

```sh
python content/production/starter/verify_release.py
python content/production/starter/starter.py delivery content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/delivery-003
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/restore_inputs.py content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/checkpoint-handoffs/push-003/inputs.json
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/status.py
```

Reconcile existing worker leases before dispatch. After the active audit actually provides stable reports, record them once:

```sh
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/coordinate.py record e000611,e000612,e000613 AUD-611-613-v2
```

Use one fresh gpt-6.1-sol high reviewer for the queued e000615 revision-2 blind packet. Save its own answers before creating its reveal; then require complete five-record audit and decisions on the retained flag. New blocking cases in 611–613 may receive one bounded high-reasoning repair and fresh recheck; preserve all predecessors and exact IDs. Never replay a consumed immutable output path. Continue with 616–620 only within the five-active-entry limit, then through e000700. The 90-minute target was missed and is not a stopping rule.

Current source, objective, job and review provenance is retained; actual model identities remain unknown when not exposed. `status.json`, `report.json`, `assignment-forms.json`, `ledger.json` and `improvement-queue.json` provide exact counts, forms, flags, leases, open scope and restart evidence. No canonical integration, publication, merge, audio or human approval is included. Before stopping, reconcile every worker, create/validate a new final delivery, bind its exact hash through ownership, push/update PR and release/suspend ownership as documented.
