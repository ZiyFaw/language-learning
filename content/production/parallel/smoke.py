#!/usr/bin/env python3
"""Real corpus / empty package integration rehearsal; local bare remotes only.

Retains a disposable directory and prints its path. No vocabulary is generated;
all source, materialized corpus and Git mutations stay in the temporary copy.
"""
import hashlib, importlib.util, json, pathlib, shutil, subprocess, tempfile, sys
src=pathlib.Path(__file__).resolve().parents[3]
work=pathlib.Path(tempfile.mkdtemp(prefix='mandarin-real-smoke-'))
repo=work/'repo'; shutil.copytree(src,repo,ignore=shutil.ignore_patterns('.git','__pycache__','.pytest_cache'))
def git(*args):
 p=subprocess.run(['git','-C',str(repo),*args],capture_output=True,text=True,check=True);return p.stdout.strip()
git('init','--quiet'); git('add','-A'); git('-c','user.name=Smoke','-c','user.email=smoke@invalid','commit','-qm','Isolated smoke release'); head=git('rev-parse','HEAD')
remote=work/'remote.git'; subprocess.run(['git','init','--bare','--quiet',str(remote)],check=True);git('remote','add','local',str(remote))
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path); mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
claims=load('claims',src/'content/production/parallel/claims.py')
delivery=load('delivery',src/'content/production/parallel/delivery.py')
integrate=load('integrate',src/'content/production/parallel/integrate.py')
control=repo/'content/production/parallel'; release=json.loads((control/'release.json').read_bytes()); assignment=json.loads((control/'assignments.json').read_bytes())['assignments'][0]; aid=assignment['assignment_id']; rid=release['release_id']
run='smoke-run'; token='a'*64; lockrun='smoke-lock'; locktoken='b'*64
sha,_=claims.mutate(repo,'local','claim',expected_sha=None,release_id=rid,run_id=run,token=token,assignment_id=aid,entry_ids=assignment['entry_ids']); claim_sha=sha
paths=['content/tools/validate.py','content/schemas/asset.schema.json',assignment['frozen_assignment']]+['content/production/parallel/'+p for p in ('release.json','assignments.json','reservations.json')]
deps={p:hashlib.sha256((repo/p).read_bytes()).hexdigest() for p in paths}
manifest={'version':'1.0','assignment_id':aid,'author_identity':'smoke','status':'incomplete','dependencies':deps,'files':[],'lexical_deltas':dict.fromkeys(['lexicon','senses','patterns','pronunciations']),'assets':None,'annotations':[],'family_links':None,'reviews':[],'lineage':[],'mechanical_checks':[],'sense_inventory':[{'entry_id':e,'supported_sense_ids':[],'taught_sense_ids':[],'deferred_senses':[],'finalized':False,'source_evidence':[],'review_evidence':[]} for e in assignment['entry_ids']],'progress':{'required':0,'authored':0,'mechanically_valid':0,'model_reviewed':0,'accepted_draft':0,'initial_primary_ready':False,'full_reserve_ready':False},'blocked':[{'id':e,'severity':'blocking','finding':'Research pending','next_action':'Research'} for e in assignment['entry_ids']],'remaining':['Research'],'restart':['Resume research'],'ownership':{'release_id':rid,'release_commit':head,'run_id':run,'claim_commit':claim_sha,'token_sha256':claims.token_hash(token)},'frozen_author_assignments':[],'quantities':[],'canonical_coverage':0,'family_readiness':{'initial_primary':{'structurally_ready':False,'ready':False},'full_reserve':{'structurally_ready':False,'ready':False}}}
pkg=work/'package';pkg.mkdir();(pkg/'delivery.json').write_text(json.dumps(manifest))
sha,_=claims.mutate(repo,'local','transition',expected_sha=sha,release_id=rid,run_id=run,token=token,assignment_id=aid,expected_state='claimed',target_state='delivered',delivery_sha256=hashlib.sha256((pkg/'delivery.json').read_bytes()).hexdigest())
sha,_=claims.mutate(repo,'local','lock',expected_sha=sha,release_id=rid,run_id=lockrun,token=locktoken)
git('push','-q','local','HEAD:refs/heads/'+release['integration_branch'])
errors=delivery.validate(pkg,repo);print('delivery errors:',errors,flush=True)
if errors:raise SystemExit(1)
before=hashlib.sha256((repo/'content/reports/mechanical.json').read_bytes()).hexdigest()
identity=work/'coordinator.json';identity.write_text(json.dumps({'run_id':lockrun,'token':locktoken}));identity.chmod(0o600)
proc=subprocess.run([sys.executable,str(repo/'content/production/parallel/integrate.py'),'--frozen',str(repo),'--current',str(repo),'--package',str(pkg),'--output',str(work/'candidate'),'--remote','local','--release-id',rid,'--lock-identity',str(identity)],text=True,capture_output=True)
if proc.returncode:raise RuntimeError(proc.stderr)
receipt=json.loads(proc.stdout)
after=hashlib.sha256((repo/'content/reports/mechanical.json').read_bytes()).hexdigest()
assert before==after
print('success',work,'candidate files',len(receipt['candidate_hashes']),'coverage',receipt['coverage_sha256'],'source report unchanged',before==after)

import sys
sys.path.insert(0,str(src/'content/production/parallel'))
import publish_candidate as pc
candidate=work/'candidate'
receipt_path=next((candidate/'content/production/parallel/receipts').glob('*.json')).relative_to(candidate).as_posix()
new_head=pc.commit_candidate(candidate,repo,head,'Synthetic no-op integration test; no authoring')
pc.publish(candidate,repo,'local',head,rid,lockrun,locktoken,release['integration_branch'],receipt_path=receipt_path)
assert pc.remote_head(repo,'local',release['integration_branch'])==new_head
assert claims.read_snapshot(repo,'local')[1]['integration_lock']['status']=='released'
result={'scope':'real canonical corpus, empty incomplete package, local bare Git remote only','delivery_valid':True,'remote_claim_and_delivery_digest_verified':True,'worker_secret_transferred':False,'source_report_unchanged':before==after,'canonical_coverage_sha256':receipt['coverage_sha256'],'atomic_candidate_push_and_lock_release':True,'authored_assets':0,'new_accepted_assets':len(receipt['accepted_asset_ids']),'limitations':['No new linguistic content authored or reviewed; accepted-asset and failure gates tested with synthetic unit fixtures.'],'candidate':str(candidate)}
(work/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
