Production stopped after the current noun-sense round at the user's explicit request. No further authoring, review, audio, integration or publication is scheduled by this run.

Assignment: e000506 控制 (source rank526), e000507 根本 (527), e000508 男人 (528), e000509 结束 (529), e000510 非 (530). Stable IDs, not ranks, define ownership.

Pinned release: ab5620589f0480211f6684fb8f068981c5f4a1d6, mandarin-parallel-20261105-v2. Content branch: content/mandarin-e000506-e000510-5dbb0394. Integration branch: content/mandarin-parallel-20261105. Draft PR: https://github.com/ZiyFaw/language-learning/pull/63.

Completed local initial objectives: s000385 control, s000405 fundamental/basic adjective, s000406 abstract root/basis noun. Each has 3 listening,3 reading,3 speaking,3 writing,1 introduction. Total 39 authored, mechanically valid, independently model-reviewed and accepted drafts. Human-approved 0; canonical integrated by this package 0; published 0. Only e000506 is a complete entry. e000507 retains its full three-sense inventory and is not complete.

Remaining known frozen scope: 26 assets. s000407 emphatic adverb and s000425 adult man each need the full 13-asset initial bank. e000509 and e000510 still need lexical research, independent lexical review, sense/pattern freeze and all resulting assets; their final quantities are unknown. e000508's possible husband sense/neutral-tone distribution requires centrally versioned source evidence; the permitted dictionary does not establish its absence or rarity. Do not hide this unresolved whole-entry inventory or create a local source-manifest fork.

Initial-primary structural availability is checked across all 15 nonempty modality combinations per sense. Completed objectives have their initial primary families. Full reserve is not ready: completed objectives have 3 listening/3 reading families, not 5/5. Introduction exclusions are applied; empty prior history is only a diagnostic assumption. Runtime exposure, application adapters, human approval and publication remain later gates.

Final package: package-v2-006/delivery.json in this run directory. Verify its exact manifest SHA256 from the final ownership submission receipt. Historical migration/package 002/package 004, original assignments, rejected predecessors and actual reviews remain immutable. Current revisions alone are accepted. The final local owner state is delivered awaiting coordinator verification; all author/reviewer execution leases are released. The protocol requires an active delivered claim for secret-free exact-hash verification, so the reservation is retained for serial integration. No worker continues in the background.

Resume only after an explicit new instruction. Start by reading current-state.json, ledger.jsonl, allocations-v2.json and the delivery. Inspect the current remote owner; do not rely on elapsed time. The ownership secret remains outside committed files at /tmp/mandarin-e000506-e000510-identity.json. If it is unavailable, stop and follow the documented evidence-based recovery procedure; never invent a replacement token or overwrite another owner.

Validate the frozen delivery:

```sh
/tmp/mandarin-506-venv/bin/python /workspace/mandarin-release-v2-506/content/production/parallel/delivery.py /workspace/mandarin-e000506-e000510/content/staging/parallel/range-e000506-e000510/5dbb03946b9e6cf573bd845b257d938b/package-v2-006 --repo /workspace/mandarin-release-v2-506
```

For the same active delivered owner, the following exact command takes a fresh snapshot, verifies scope/run/release and the currently bound manifest hash, then performs the documented delivered-to-working CAS. It does not reclaim a released claim or retry a conflict. Run it only when resumption is authorized:

```sh
/tmp/mandarin-506-venv/bin/python - <<'PY_RESTART'
import hashlib,json,subprocess
from pathlib import Path
repo=Path('/workspace/mandarin-release-v2-506')
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()=='ab5620589f0480211f6684fb8f068981c5f4a1d6'
base=['/tmp/mandarin-506-venv/bin/python',str(repo/'content/production/parallel/claims.py'),'--repo',str(repo)]
snapshot=json.loads(subprocess.check_output(base+['snapshot'],text=True))
claim=snapshot['ledger']['claims']['range-e000506-e000510']
manifest=Path('/workspace/mandarin-e000506-e000510/content/staging/parallel/range-e000506-e000510/5dbb03946b9e6cf573bd845b257d938b/package-v2-006/delivery.json')
assert claim['run_id']=='5dbb03946b9e6cf573bd845b257d938b'
assert claim['release_id']=='mandarin-parallel-20261105-v2'
assert claim['entry_ids']==['e000506','e000507','e000508','e000509','e000510']
assert claim['status']=='active' and claim['state']=='delivered'
assert claim['delivery_sha256']==hashlib.sha256(manifest.read_bytes()).hexdigest()
subprocess.run(base+['update','transition','--expected-sha',snapshot['sha'],'--release-id',claim['release_id'],'--run-id',claim['run_id'],'--token-file','/tmp/mandarin-e000506-e000510-identity.json','--assignment-id','range-e000506-e000510','--expected-state','delivered','--target-state','working'],check=True)
PY_RESTART
```

If the current claim is already working, independently inspect the intervening history and durable job state before proceeding; do not replay this transition. If it is released, use MIGRATION.md's explicit CAS reclaim procedure. If another run owns it, do not start a competing run. If integrated, reconcile against the actual integration commit before any new delivery.

The next prepared job is V2-AUTH-507-000407-RECEPTIVE-5dbb0394. Its assignment SHA256 is 3c537ccc7ca1bd8feabdf777bb38c66d76fa981229e57dfda32a606a9789f80c. It was never dispatched; attempts 0 and lease not_started. Start one fresh gpt-6.1-sol/high author with fork_turns none, its complete frozen packet and exact input pins. Keep one author and one independent reviewer active; never expand this range. Complete s000407 and s000425, then research the later cohort. Use exact-release tools with the physical /workspace/mandarin-overlay-v2-506 validation overlay; never symlink back to another checkout or run aggregate writers in the content branch.

Shared-protocol finding V2-PROPOSAL-RECHECK-5dbb0394 remains an integration-owner proposal. A genuine fresh blind review supplies the current accepted receptive workaround; no validator was changed. Optional nonblocking linguistic recommendations remain in actual review reports, and any future content changes require new revisions/hashes and affected review.
