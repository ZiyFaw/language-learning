# Staged starter production checkpoint

Pinned execution release: `d9ee1b4167850a3ccab9809d8e53cb36379cc7dd`, `mandarin-starter-20261106-v2`, profile `mandarin-starter-1.0.1`, template `starter-five-v2`.
Allocation/claim release remains `mandarin-starter-20261106-v1`.
Run `90533a6e2fa45b74784356e32406da80`; branch `content/mandarin-starter-v2-e000601-e000700-90533a6e`.
PR #65 and #67 historical preparation and the five screened objective bytes are preserved. New artifacts are in this `v2/` directory. Actual model identities are unknown where the runtime does not expose them; requested routes are recorded.

`status.json` and `report.json` distinguish current starter output from prior revisions, pending independent review, and full-bank/human gates. `improvement-queue.json` preserves failures, sampled minor findings, outstanding objective scope and missing work. This is draft staging only; no audio, canonical integration, publication, human approval, or mastery claim.

Current interim delivery: `delivery-001/delivery.json`, SHA-256 `59b6e5cd89efa2bfbde81a0a965c6a134b3a0c303ae265ae565ac22da1aa4186`. Five usable starter packs, 95 unstarted. It is an incomplete checkpoint, not the final ownership-bound delivery. Ownership remains active/working. All completed batch worker leases are released.

## Resume

From the isolated checkout rooted at this exact release:

```sh
python content/production/starter/verify_release.py
python content/production/starter/starter.py delivery content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/delivery-001
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/status.py
```

Inspect a fresh ownership ref and its exact ledger before continuing. Use the README's released `claim_bridge.py` connector protocol and retained private identity `/tmp/starter-601-700-identity.json`; never commit it. An active claim is not permission for a different conversation to take over. Reconcile the current ledger and workers before dispatch. The next unconsumed lexical batch is e000606–e000610, followed by independent objective screening, new starter-five-v2 author jobs, mechanical validation and required audits. Keep one author and one reviewer and at most five active entries. Do not rewrite consumed packets, hashes, reports or predecessor bundles.

After the next lexical handoff:

```sh
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/objective_packets.py prepare 606
# Dispatch the fresh high-reasoning independent screen described by the packet.
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/objective_packets.py freeze 606
python content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/prepare_author.py 606
# Dispatch a fresh gpt-6.1-sol medium author, then assemble, audit and reconcile.
```

Continue through e000700. The 90-minute target is not a stopping rule. Final stopping requires a new validated delivery, exact manifest binding through ownership, durable push/PR update, reconciled workers and documented claim release/suspension.
