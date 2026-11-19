# Continuation instructions

Branch `content/mandarin-starter-resume-20261119`, draft PR #74. Repository `ZiyFaw/language-learning`. Run ID `5264ad76726820e6e51f4ec85d2990e9`; execution pin `d9ee1b4167850a3ccab9809d8e53cb36379cc7dd`; profile `mandarin-starter-1.0.1`; allocation release remains `mandarin-starter-20261106-v1`.

Read ledger.json, the latest immutable delivery/progress receipt under validation/, README.md and improvement-queue.json. Inspect live workers before dispatching duplicates. One author plus one fresh independent reviewer; at most five active entries and at most two waiting audit packets. Workers cannot spawn workers. Use the explicit routes from the pinned guide. Starter generation remains staged written content only.

The new run began with all 50 previous packs copied byte-for-byte (receipt: validation/retained-first-50.json). Do not edit the original run or replay consumed jobs/builders. New content is e000651–e000700. Every first-pass repair is limited to one; preserve failed reviews and predecessor revisions. Unsampled records remain pending independent review. Historical e000606/e000607 failures and e000618 report-precedence dependency remain untouched.

In the selected workspace, private identity is `/tmp/starter-resume-identity.json`; never print or commit its token. `ownership.json` is the public claim binding. Read a fresh ownership snapshot through the released claim tool before resuming state transitions. Verify exact active run/scope/state with the private identity; do not reclaim another owner or infer ownership from time. Current ownership state is tracked in the ledger/receipts; do not assume this document proves it.

From repository root, standard pinned commands:

```sh
python content/production/starter/verify_release.py
python content/production/parallel/claims.py --repo . snapshot
python content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2/progress.py
```

Run-local tools: coordinate.py prepares lexical/blind/reveal packets and assembles exact selected sources; objective_packets.py prepares independent screens/freezes; prepare_author.py creates fresh author packets; apply_repairs.py JOB [ENTRY] applies exactly one bound revision; refresh_queue.py collects immutable findings. See each existing consumed packet and pinned starter README for schemas. For author source alternatives, use coordinate.py assemble_one with exact source path and SHA256; a source already consumed into a bundle cannot be silently replaced.

Pack the current directory using released starter.py package with ownership.json, the original audit seed `starter-601-700-90533a6e-20261106`, and immutable execution pin. Use a new delivery directory every time. Verify it, durably push, then bind the exact manifest hash through the ownership transition. A changed delivery needs delivered → working → delivered. Final stop must reconcile all workers and release ownership through the released tool; no unattended work is implied.
