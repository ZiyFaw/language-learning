"""Run only after a new user request to resume this stopped assignment."""
import datetime,hashlib,json,pathlib,subprocess,sys
RELEASE='ab5620589f0480211f6684fb8f068981c5f4a1d6'
R=pathlib.Path('/workspace/mandarin-release-v2-511')
C=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content')
B=C/'staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b'
D=B/'V2-COORDINATOR-26f023aa'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==RELEASE
sys.path.insert(0,str(R/'content/production/parallel'));import claims,delivery
package=B/'delivery-v2-007';m=json.loads((package/'delivery.json').read_text());digest=hashlib.sha256((package/'delivery.json').read_bytes()).hexdigest()
receipt=json.loads((D/'final-handoff-v2-007.json').read_text())
assert receipt['manifest_sha256']==digest and receipt['execution_release_commit']==RELEASE
errors=delivery.validate(package,R)
assert not errors,errors
identity=json.loads(pathlib.Path('/tmp/mandarin-511-identity.json').read_text())
owner=m['ownership'];assert identity['run_id']==owner['run_id']
release=owner.get('claim_release_id',owner['release_id']);entries=['e000511','e000512','e000513','e000514','e000515'];aid='range-e000511-e000515'
old,ledger=claims.read_snapshot(R)
claims.verify_claim(ledger,aid,release,identity['run_id'],identity['token'],'delivered',entries,expected_delivery_sha256=digest)
new,updated=claims.mutate(R,'origin','transition',expected_sha=old,release_id=release,run_id=identity['run_id'],token=identity['token'],assignment_id=aid,expected_state='delivered',target_state='working',entry_ids=entries)
claims.verify_claim(updated,aid,release,identity['run_id'],identity['token'],'working',entries)
result={'previous_ownership_sha':old,'ownership_sha':new,'state':'working','run_id':identity['run_id'],'resumed_from_manifest_sha256':digest,'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}
p=D/('resume-after-v2-007-'+new[:12]+'.json')
with p.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
local=json.loads((B/'v2-ledger.json').read_text());local.update(state='working',lease_state='active',last_ownership_transition=result)
(B/'v2-ledger.json').write_text(json.dumps(local,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,indent=2))
