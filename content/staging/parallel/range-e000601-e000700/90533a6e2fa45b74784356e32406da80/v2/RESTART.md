# Starter checkpoint 005

Execution pin `d9ee1b4167850a3ccab9809d8e53cb36379cc7dd`, release `mandarin-starter-20261106-v2`, profile `mandarin-starter-1.0.1`, template `starter-five-v2`. Allocation/claim release intentionally remains `mandarin-starter-20261106-v1`.
Run `90533a6e2fa45b74784356e32406da80`; branch `content/mandarin-starter-v2-e000601-e000700-90533a6e`; draft PR #68. PR #65/#67 historical preparation and migrated objective evidence remain unchanged.

Delivery `content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/delivery-005/delivery.json`; SHA-256 `3c3f0143299556abb804e1edbc8aea25450613deb2a9baeb992176c9bd07cc82`. At snapshot: 21 packs, 105 current mechanically valid records, 45 predecessor records; 95 current records actually audited and 85 current records in 17 passing scoped-audit packs. Across history: 140 distinct revisions audited and 155 review decisions. e000617 is an unsampled draft with independent review pending; e000621 is actively audited. Full independent/human approvals are zero; initial-primary, full-reserve and publication readiness remain false.

Mutually exclusive categories: 0 starter-complete, 23 partial/in progress, 2 quarantined, 75 not started. The released required-audit cohort gate remains closed by e000606/e000607 revision-2 blocking reports after their sole repair attempt. Never erase those failures or attempt a second first-pass repair. Objectives 601–623 are frozen; 624–625 are in lexical preparation. Elapsed at status snapshot: 199.5 minutes; the missed 90-minute target is not a stop instruction.

User subsequently explicitly authorized multiple authors/reviewers. The runtime scheduling decision is two author slots and two fresh independent reviewer slots, with at most five active entries and no nested workers. This supersedes the prior single-slot scheduling limit only; shared release files, ownership allocation, model routes and all gates remain unchanged. The exact authorization is in ledger.runtime_concurrency_authorization.

The e000618 family disagreement was resolved without content changes: original AUD-618-v2 report remains intact, Astra high adjudication ADJ-618-family-v2 found the block unsupported at exact hashes, then fresh AUD-618-adjudicated-v2 performed blind-before-reveal review and all-five pass. The queue binds both evidence files and the exact rechecked bundle; no fabricated approval or rewritten report. Minor findings remain open.

Current active jobs at snapshot:

- LEX-624-625-v2: lexical_preparation; packet `content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/packets/READY-LEX-624-625-v2.json`.
- AUD-621-v2: reveal_review; packet `content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/audits/AUD-621-v2/packet.json`.
- AUTH-622-623-v2: authoring; packet `content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/packets/AUTH-622-623-v2.json`.

Their output prefixes are excluded from the snapshot to avoid races. Immutable input packets are retained; the active audit's four safe packet/blind/answer/reveal inputs are copied under checkpoint-handoffs/push-005 with exact hashes and original paths. Reports must not be inferred from these inputs. Later local work may be newer than this snapshot: reconcile live agents, leases and exact saved handoffs before restarting or dispatching replacements.

Ownership remains active/working; last readback `6d9c01372dd712915faef6dd7e58437cdb61ea7f` verified exact scope and retained private identity. This checkpoint is neither final manifest binding nor ownership release. Fetch a fresh remote snapshot before transitions. Private identity `/tmp/starter-601-700-identity.json` is outside Git; elapsed time never grants a takeover.

```sh
python content/production/starter/verify_release.py
python content/production/starter/starter.py delivery content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/delivery-005
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/restore_inputs.py content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/checkpoint-handoffs/push-005/inputs.json
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/status.py
```

After actual stable report/handoff confirmation and lease reconciliation, use the applicable next command exactly once:

```sh
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/coordinate.py record e000621 AUD-621-v2
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/objective_packets.py prepare 624 625
```

Assemble AUTH-622-623-v2 only after saved semantic handoffs are sealed; use assemble_one with explicit job if streaming and never replay an already assembled entry. Future objective screens may use ENTRY-screen.json filenames; the freeze helper preserves exact report bytes. The e000621 author selected semantic-r2.json as an unconsumed preflight source iteration; its contracted assets are revision1, not repaired assets. The immutable handoff and assembly receipt bind this distinction.

No second first-pass repairs for 602/603/605/606/607/608/611/612/615. Other first-pass failures receive at most one bounded revision and fresh recheck. Unsampled records stay pending; all selected/flagged cases require actual review. Continue through e000700 within slot/entry caps. Before stopping reconcile every worker/lease, package and validate actual output, bind final manifest hash through the released protocol, push/update PR and release/suspend ownership. No canonical import, merge, audio, publication or human approval.
