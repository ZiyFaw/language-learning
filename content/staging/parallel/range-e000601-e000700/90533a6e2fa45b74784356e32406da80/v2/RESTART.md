# Staged starter production checkpoint

Exact execution pin `d9ee1b4167850a3ccab9809d8e53cb36379cc7dd`; execution release `mandarin-starter-20261106-v2`; profile `mandarin-starter-1.0.1`; template `starter-five-v2`. Allocation/claim release intentionally remains `mandarin-starter-20261106-v1`.
Run `90533a6e2fa45b74784356e32406da80`, branch `content/mandarin-starter-v2-e000601-e000700-90533a6e`, draft PR #68. PR #65/#67 historical preparation is preserved unchanged.

Current intermediate delivery: `delivery-002/delivery.json`, SHA-256 `38d702da7b26e235197613024bb228c74fd57efc66f18a49fb5bb1ab5e098e18`. It contains 10 mechanically valid packs/50 records. The expanded cohort has 0 usable starter packs pending required successful audits: 10 in progress, 90 unstarted. Three packs (606–608) have current blocking target-dependency audits and one repair in progress; 603/605 have fresh flagged-case reviews pending. All current asset revisions have been audited at least once, but only 25 current records have passing evidence that matches all current flags. Actual audit history covers 55 asset revisions, including the repaired predecessor for 602. Initial-primary/full-reserve/human/publication readiness remain false. The earlier delivery-001 records the previously accepted five-pack checkpoint; it is not the current cohort claim.

Ownership remains active/working. This is an intermediate checkpoint, not final owner-authenticated delivery. Worker jobs and observations are in `ledger.json`. Unhanded outputs in active worker-owned paths are excluded from this checkpoint; their immutable input packets and safe blind/answer/reveal handoffs are preserved. Inspect live workers and local state before retrying any job. Never race an existing worker or overwrite consumed packets/reviews/objectives.

## Exact restart checks

```sh
python content/production/starter/verify_release.py
python content/production/starter/starter.py delivery content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/delivery-002
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/status.py
```

Read a fresh ownership ref and exact ledger using the release README's connector/claim bridge protocol. The private identity remains outside Git at `/tmp/starter-601-700-identity.json`. An active claim cannot be taken by another conversation merely because time elapsed. Reconcile every live worker/lease first.

Pending jobs: `packets/REPAIR-606-608-v2-1.json` (high-reasoning repair author) and `audits/AUD-TARGET-603-605-v2/packet.json` (fresh high-reasoning independent audit; blind answers already saved and reveal authorized). Complete stable handoffs before running:

```sh
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/apply_repairs.py REPAIR-606-608-v2-1
# Then prepare fresh blind audits of all three revised packs; reveal only after saved answers.
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/coordinate.py record e000603,e000605 AUD-TARGET-603-605-v2
```

Each command writes immutable outputs; inspect existing files and receipts before rerunning. One repair attempt per affected pack; unresolved failures must remain quarantined. Investigate every concrete flag. Once active cases are reconciled, continue with the unconsumed lexical packet for e000611–615, then all entries through e000700. Keep at most one author, one independent reviewer and five active entries. Preserve exact stable IDs, revisions, family links and provenance. See `improvement-queue.json` for all findings and unfinished scope.

Do not merge, integrate canonical content, publish, generate audio or claim full editorial/human approval. The 90-minute target is not a stop instruction. Final stopping requires new delivery validation, exact manifest binding through the ownership protocol, final push/PR update, reconciled workers and documented ownership release/suspension.
