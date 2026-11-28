import datetime,hashlib,json,pathlib,sys
R=pathlib.Path('/workspace/mandarin-release-v2-511')
C=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content')
B=C/'staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b';D=B/'V2-COORDINATOR-26f023aa'
digest=hashlib.sha256((B/'delivery-v2-007/delivery.json').read_bytes()).hexdigest()
assert digest=='11355c73352bc2bcafd1365cb0af200e47a70298b787431d9dde4f6aa68af066'
validation=json.loads((D/'validation-v2-007.json').read_text())
assert validation['valid'] and validation['manifest_sha256']==digest
sys.path.insert(0,str(R/'content/production/parallel'));import claims
identity=json.loads(pathlib.Path('/tmp/mandarin-511-identity.json').read_text());aid='range-e000511-e000515';release='mandarin-parallel-20261105-v2';entries=['e000511','e000512','e000513','e000514','e000515']
old,ledger=claims.read_snapshot(R)
claims.verify_claim(ledger,aid,release,identity['run_id'],identity['token'],'working',entries)
new,updated=claims.mutate(R,'origin','transition',expected_sha=old,release_id=release,run_id=identity['run_id'],token=identity['token'],assignment_id=aid,expected_state='working',target_state='delivered',entry_ids=entries,delivery_sha256=digest)
claims.verify_claim(updated,aid,release,identity['run_id'],identity['token'],'delivered',entries,expected_delivery_sha256=digest)
readback,remote=claims.read_snapshot(R)
claims.verify_claim(remote,aid,release,identity['run_id'],identity['token'],'delivered',entries,expected_delivery_sha256=digest)
receipt={'previous_ownership_sha':old,'transition_commit':new,'readback_ownership_sha':readback,'claim':remote['claims'][aid],'manifest_sha256':digest,'delivery_path':str((B/'delivery-v2-007/delivery.json').relative_to(C.parent)),'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'secret_exposed_or_committed':False,'owner_authorized_cas':True}
p=D/'ownership-delivered-v2-007.json'
with p.open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
l=json.loads((B/'v2-ledger.json').read_text());l.update(state='delivered',lease_state='active_delivered_no_worker_leases',delivery_manifest_sha256=digest,delivery_path=receipt['delivery_path'],last_ownership_transition={'path':str(p.relative_to(C)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(B/'v2-ledger.json').write_text(json.dumps(l,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'ownership_commit':new,'readback_sha':readback,'state':'delivered','status':'active_for_coordinator_handoff','manifest_sha256':digest},indent=2))
