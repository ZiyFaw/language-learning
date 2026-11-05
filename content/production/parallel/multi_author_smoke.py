#!/usr/bin/env python3
"""Synthetic multi-author delivery rehearsal; only a temporary local bare remote.

Reuses example records, with mock reviewers: this is not linguistic approval.
The temporary workspace is retained for inspection; never publish its contents.
"""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

SRC = Path(__file__).resolve().parents[3]
WORK = Path(tempfile.mkdtemp(prefix='mandarin-multi-author-'))
REPO = WORK / 'repo'
shutil.copytree(SRC, REPO, ignore=shutil.ignore_patterns('.git', '__pycache__', '.pytest_cache'))
CONTENT = REPO / 'content'
subprocess.run([sys.executable, str(CONTENT / 'tools/materialize.py')], check=True, capture_output=True)
CONTROL = CONTENT / 'production/parallel'
sys.path.insert(0, str(CONTROL))
import claims, delivery, integrate, production_packets as packets, publish_candidate

def enc(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()
def sha(data):
    return hashlib.sha256(data).hexdigest()
def put(root, name, data):
    p = root / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return sha(data)
def read(root, name):
    return (root / name).read_bytes()
def git(*args):
    return subprocess.run(['git', '-C', str(REPO), *args], check=True, capture_output=True, text=True).stdout.strip()
def load(name):
    return json.loads((CONTROL / name).read_bytes())

# Retain two example records; change only IDs/families in the disposable copy.
assets = [json.loads(x) for x in (CONTENT / 'staging/AUTH-e000012-reading-010/assets.jsonl').read_bytes().splitlines()][:2]
for i, a in enumerate(assets):
    a['id'] = f'a-999999-reading-00{i+1}'
    # Keep the exemplar family so the real duplicate check recognizes the reuse.
    a['status'] = {'generation':'authored', 'mechanical':'pending', 'model_review':'pending', 'human_review':'pending', 'publication':'draft'}
    a['review_refs'] = []
entry, sense = assets[0]['entry_id'], assets[0]['sense_id']
patterns = sorted({p for a in assets for p in a['pattern_ids']})
# Restore the exact lexical rows through integration; the baseline is deliberately
# incomplete and the checkpoint compares only newly introduced errors.
lexical = {}
for table, ids in [('senses', [sense]), ('patterns', patterns)]:
    file = CONTENT / f'data/{table}.jsonl'
    lines = file.read_bytes().splitlines(keepends=True)
    lexical[table] = [json.loads(line) for line in lines if json.loads(line)['id'] in ids]
    assert {x['id'] for x in lexical[table]} == set(ids)
    file.write_bytes(b''.join(line for line in lines if json.loads(line)['id'] not in ids))
release, assignments, reservations = (load(x) for x in ('release.json','assignments.json','reservations.json'))
aid, run, rid = 'synthetic-multi-author', 'smoke-run', 'synthetic-multi-author-release'
release.update(protocol_version='1.0.0', release_id=rid, integration_branch='synthetic-integration', extra_requirements=[])
assignments['protocol_version']=reservations['protocol_version']='1.0.0'
# Pin the modified temporary baseline and retain every actual release dependency.
release['input_hashes'] = {p: sha(read(REPO, p)) for p in release['input_hashes']}
release['input_hashes']['content/production/parallel/production_packets.py'] = sha(read(REPO, 'content/production/parallel/production_packets.py'))
frozen_name = 'content/production/parallel/frozen/synthetic.json'
frozen = {'assignment_id':aid, 'entry_ids':[entry]}
put(REPO, frozen_name, enc(frozen))
assignment = {'assignment_id':aid, 'entry_ids':[entry], 'frozen_assignment':frozen_name, 'input_hashes':{}}
reservation = {'assignment_id':aid, 'entry_ids':[entry], 'sense_ids':[sense], 'pattern_ids':patterns, 'pronunciation_ids':[], 'asset_ids':[a['id'] for a in assets], 'family_ids':[a['content_family_id'] for a in assets]}
assignments.update(release_id=rid, assignments=[assignment])
reservations.update(release_id=rid, reservations=[reservation])
for n,v in [('assignments.json',assignments),('reservations.json',reservations)]: put(CONTROL,n,enc(v))
for n in ('assignments.json','reservations.json'):
    path='content/production/parallel/'+n
    if path in release['input_hashes']: release['input_hashes'][path]=sha(read(REPO,path))
put(CONTROL,'release.json',enc(release))
git('init','--quiet'); git('add','-A'); git('-c','user.name=Smoke','-c','user.email=smoke@invalid','commit','-qm','Disposable synthetic release')
head=git('rev-parse','HEAD')
remote=WORK/'remote.git'; subprocess.run(['git','init','--bare','--quiet',str(remote)],check=True); git('remote','add','local',str(remote))
sha_claim,_=claims.mutate(REPO,'local','claim',expected_sha=None,release_id=rid,run_id=run,token='a'*64,assignment_id=aid,entry_ids=[entry])
base=f'staging/parallel/{aid}/{run}'
full=lambda name: 'content/'+name
# One retained revision is repaired by a third author. The text itself is unchanged.
predecessor=f'{base}/author0/assets.jsonl'
old=copy.deepcopy(assets[0])
put(CONTENT,predecessor,enc(old).replace(b'\n',b'')+b'\n')
assets[0]['revision']=2
assets[0]['lineage'].update(supersedes=old['id']+'@1', predecessor_source=full(predecessor), predecessor_content_sha256=delivery.content_hash(old), repair_job_id='repair-author')
repair_job=f'{base}/repair/assignment.json'
sources={}; jobs={}
# Lexical reviewer is a mock; records are copied exemplars, not new authoring.
sense_name=f'{base}/lexical/senses.jsonl'; pattern_name=f'{base}/lexical/patterns.jsonl'
for table,name in [('senses',sense_name),('patterns',pattern_name)]: put(CONTENT,name,b''.join(enc(x) .replace(b'\n',b'')+b'\n' for x in lexical[table]))
lex_job=f'{base}/lexical/author.json'; put(CONTENT,lex_job,enc({'job_id':'lexical-author','worker_identity':'lexical-author','entry_ids':[entry],'sense_ids':[sense],'pattern_ids':patterns,'pronunciation_ids':[],'owned_paths':[f'{base}/lexical/'],'input_hashes':{'tools/validate.py':sha(read(CONTENT,'tools/validate.py'))}}))
lex_review=f'{base}/lexical/review.json'
review={'author_job':'lexical-author','procedural_independence':{'reviewer':'lexical-reviewer'},'all_reviewed_output_hashes_match_envelope':True,'reviewed_output_hashes':{sense_name:sha(read(CONTENT,sense_name)),pattern_name:sha(read(CONTENT,pattern_name))},'entry_decisions':[{'entry_id':entry,'decision':'frozen_for_draft','frozen_sense_ids':[sense]}]}
put(CONTENT,lex_review,enc(review))
freeze=f'{base}/frozen/lexical.json'
put(CONTENT,freeze,enc({'ready_sense_ids':[sense],'senses.jsonl':lexical['senses'],'patterns.jsonl':lexical['patterns'],'review_report':lex_review,'review_sha256':sha(read(CONTENT,lex_review))}))
validator=sha(read(CONTENT,'tools/validate.py'))
for i,a in enumerate(assets):
    source=f'{base}/repair/assets.jsonl' if i == 0 else f'{base}/author1/assets.jsonl'
    put(CONTENT,source,enc(a).replace(b'\n',b'')+b'\n'); sources[source]=sha(read(CONTENT,source))
    job=f'{base}/author{i}/assignment.json'
    env={'job_id':f'author{i}','batch_id':f'author{i}','role':'author','worker_identity':f'asset-author-{i}','model':'synthetic','reasoning_effort':'high','dataset_version':a['dataset_version'],'source_manifest_version':'synthetic','schema_version':'synthetic','prompt_version':'synthetic','validator_version':validator,'input_hashes':{freeze:sha(read(CONTENT,freeze)),'tools/validate.py':validator},'entry_ids':[entry],'sense_ids':[sense],'pattern_ids':patterns,'pronunciation_ids':[],'allocated_asset_ids':[a['id']],'required_outputs':{'assets.jsonl':1},'lexical_packet':freeze,'evidence_excerpts':[],'allowed_vocabulary_reference':'synthetic','grammar_prerequisites':[],'scaffold_rules':'synthetic','development_examples':[],'owned_paths':[f'{base}/author{i}/'],'validation_commands':['synthetic'],'explicit_exclusions':['none'],'handoff_path':f'{base}/author{i}/handoff.json','unresolved_issue_format':dict.fromkeys(['id','severity','affected_ids','evidence','next_action'],'x'),'task':'synthetic fixture'}
    put(CONTENT,job,enc(env)); jobs[job]=sha(read(CONTENT,job))
repair_env=json.loads(read(CONTENT,list(jobs)[0]))
repair_env.update(job_id='repair-author', batch_id='repair-author', role='author', worker_identity='repair-author', owned_paths=[f'{base}/repair/'], handoff_path=f'{base}/repair/handoff.json')
repair_env['input_hashes'][predecessor]=sha(read(CONTENT,predecessor))
put(CONTENT,repair_job,enc(repair_env))
current_jobs={repair_job:sha(read(CONTENT,repair_job)),list(jobs)[1]:list(jobs.values())[1]}
packet_spec={'job_id':'mock-review','worker_identity':'mock-reviewer','model':'mock','reasoning_effort':'high','author_jobs':current_jobs,'sources':sources,'parallel_scope':{'assignment_id':aid,'run_id':run}}
packets.prepare(CONTENT,packet_spec,True)
prefix=f'{base}/mock-review'; job=f'{prefix}/assignment.json'; blind=f'{prefix}/inputs.json'; answer=f'{prefix}/answers_A.json'
blind_data=json.loads(read(CONTENT,blind))
responses={'job_id':'mock-review','worker_identity':'mock-reviewer','blind_input_sha256':sha(read(CONTENT,blind)),'assets':[{'asset_id':a['asset_id'],'input_revision':a['input_revision'],'input_content_sha256':a['input_content_sha256'],'answers':[{'question_id':q['id'],'answer':q['options'][0]['id'],'reasoning':'Synthetic response for protocol test.'} for q in a['questions']]} for a in blind_data['assets']]}
put(CONTENT,answer,enc(responses)); packets.reveal(CONTENT,job,sha(read(CONTENT,job)),True,sha(read(CONTENT,answer)))
keys=f'{prefix}/keys_B.json'; bjob=f'{prefix}/phase-B-assignment.json'; report=f'{prefix}/review.json'
review={'job_id':'mock-review','reviewer_identity':'mock-reviewer','reviewer_model':'mock','reasoning_effort':'high','reviewed_at':'2026-01-01T00:00:00Z','assignment_path':full(job),'assignment_sha256':sha(read(CONTENT,job)),'phase_A_path':full(answer),'phase_A_sha256':sha(read(CONTENT,answer)),'phase_A_unchanged':True,'keys_B_path':full(keys),'keys_B_sha256':sha(read(CONTENT,keys)),'phase_B_assignment_path':full(bjob),'phase_B_assignment_sha256':sha(read(CONTENT,bjob)),'assets':[{'asset_id':a['id'],'revision':a['revision'],'input_content_sha256':delivery.content_hash(a),'decision':'accepted_draft','findings':[]} for a in assets]}
put(CONTENT,report,enc(review))
# Execute the real batch validator in a separate lexical-materialized checkout.
validation_root=WORK/'validation'; shutil.copytree(CONTENT,validation_root)
for table,rows in lexical.items():
    with (validation_root/f'data/{table}.jsonl').open('ab') as f:
        for row in rows: f.write(enc(row).replace(b'\n',b'')+b'\n')
source=f'{base}/assets.jsonl'; put(CONTENT,source,b''.join(enc(a).replace(b'\n',b'')+b'\n' for a in assets)); put(validation_root,source,read(CONTENT,source))
result=subprocess.run([sys.executable,str(CONTENT/'tools/batch_check.py'),'--root',str(validation_root),'--batch',str(validation_root/source)],check=True,capture_output=True,text=True)
checks=json.loads(result.stdout)
errors=[x for x in checks['validator']['issues'] if x.get('severity')=='error']
if errors or checks['field_issues']: raise ValueError('real batch validation failed: '+json.dumps((errors+checks['field_issues'])[:5],ensure_ascii=False))
mechanical=f'{base}/mechanical.json'; put(CONTENT,mechanical,enc({'validator_sha256':validator,'command':'python tools/batch_check.py','source':full(source),'source_sha256':sha(read(CONTENT,source)),'records':[{'asset_id':a['id'],'revision':a['revision'],'content_sha256':delivery.content_hash(a),'passed':True,'issues':[]} for a in assets],'raw_batch_check':checks}))
# Package only exact evidence; no claims of real review.
pkg=WORK/'package'; pkg.mkdir(); paths={}
def add(name,kind):
    data=read(CONTENT,name); put(pkg/'files',full(name),data); paths[full(name)]={'path':full(name),'kind':kind,'sha256':sha(data)}
for n in (sense_name,pattern_name): add(n,'lexical')
for n in (lex_job,lex_review,freeze,*jobs, *sources,blind,job,answer,keys,bjob,f'{prefix}/phase-B-inputs.json'): add(n,'evidence')
add(source,'asset');add(report,'review');add(mechanical,'mechanical');add(predecessor,'lineage');add(repair_job,'evidence')
deps={p:sha(read(REPO,p)) for p in [frozen_name,'content/tools/validate.py','content/tools/production_queue.py','content/schemas/asset.schema.json']+['content/production/parallel/'+p for p in ('release.json','assignments.json','reservations.json')]}
quantities=[]
for kind,n in [('listening',3),('reading',3),('speaking',3),('writing',3),('introduction',1)]:
    count=2 if kind=='reading' else 0
    quantities.append(dict(entry_id=entry,sense_id=sense,type=kind,required=n,authored=count,mechanically_valid=count,model_reviewed=count,accepted_draft=count,remaining=n-count))
manifest={'version':'1.1','assignment_id':aid,'author_identity':'synthetic-coordinator','status':'incomplete','dependencies':deps,'files':list(paths.values()),'lexical_deltas':{'lexicon':None,'senses':full(sense_name),'patterns':full(pattern_name),'pronunciations':None},'assets':full(source),'annotations':[],'family_links':None,'reviews':[full(report)],'lineage':[full(predecessor)],'mechanical_checks':[full(mechanical)],'sense_inventory':[{'entry_id':entry,'supported_sense_ids':[sense],'taught_sense_ids':[sense],'deferred_senses':[],'finalized':False,'source_evidence':[],'review_evidence':[]}],'progress':{'required':13,'authored':2,'mechanically_valid':2,'model_reviewed':2,'accepted_draft':2,'initial_primary_ready':False,'full_reserve_ready':False},'blocked':[{'id':entry,'severity':'blocking','finding':'Synthetic fixture incomplete','next_action':'None'}],'remaining':['Synthetic fixture incomplete'],'restart':['Do not use as content'],'ownership':{'release_id':rid,'release_commit':head,'run_id':run,'claim_commit':sha_claim,'token_sha256':claims.token_hash('a'*64)},'frozen_author_assignments':[full(x) for x in jobs],'quantities':quantities,'canonical_coverage':0,'family_readiness':{'initial_primary':{'structurally_ready':False,'ready':False},'full_reserve':{'structurally_ready':False,'ready':False}},'lexical_provenance':[{'review_path':full(lex_review),'assignment_path':full(lex_job),'assignment_sha256':sha(read(CONTENT,lex_job))}],'asset_provenance':[{'asset_id':old['id'],'revision':1,'content_sha256':delivery.content_hash(old),'assignment_path':full(list(jobs)[0]),'assignment_sha256':list(jobs.values())[0],'source_path':full(predecessor),'source_sha256':sha(read(CONTENT,predecessor))}, {'asset_id':assets[0]['id'],'revision':2,'content_sha256':delivery.content_hash(assets[0]),'assignment_path':full(repair_job),'assignment_sha256':sha(read(CONTENT,repair_job)),'source_path':full(list(sources)[0]),'source_sha256':list(sources.values())[0]}, {'asset_id':assets[1]['id'],'revision':1,'content_sha256':delivery.content_hash(assets[1]),'assignment_path':full(list(jobs)[1]),'assignment_sha256':list(jobs.values())[1],'source_path':full(list(sources)[1]),'source_sha256':list(sources.values())[1]}]}
put(pkg,'delivery.json',enc(manifest))
errors=delivery.validate(pkg,REPO)
if errors: raise ValueError('delivery validation failed: '+json.dumps(errors,ensure_ascii=False))
# Exercise rejection against the same complete package, then restore exact bytes.
original_manifest=read(pkg,'delivery.json')
tampered=copy.deepcopy(manifest)
tampered['asset_provenance'][0]['assignment_path']=tampered['asset_provenance'][2]['assignment_path']
tampered['asset_provenance'][0]['assignment_sha256']=tampered['asset_provenance'][2]['assignment_sha256']
put(pkg,'delivery.json',enc(tampered))
assert any('provenance' in e or 'allocation' in e for e in delivery.validate(pkg,REPO)), 'wrong author binding was accepted'
put(pkg,'delivery.json',original_manifest)
ledger,_=claims.mutate(REPO,'local','transition',expected_sha=sha_claim,release_id=rid,run_id=run,token='a'*64,assignment_id=aid,expected_state='claimed',target_state='delivered',delivery_sha256=sha(read(pkg,'delivery.json')))
ledger,_=claims.mutate(REPO,'local','lock',expected_sha=ledger,release_id=rid,run_id='smoke-lock',token='b'*64)
git('push','-q','local','HEAD:refs/heads/'+release['integration_branch'])
shutil.rmtree(CONTENT / 'staging/parallel' / aid)
identity=WORK/'identity.json'; identity.write_bytes(enc({'run_id':'smoke-lock','token':'b'*64})); identity.chmod(0o600)
p=subprocess.run([sys.executable,str(CONTROL/'integrate.py'),'--frozen',str(REPO),'--current',str(REPO),'--package',str(pkg),'--output',str(WORK/'candidate'),'--remote','local','--release-id',rid,'--lock-identity',str(identity)],capture_output=True,text=True)
if p.returncode: raise RuntimeError(p.stderr)
receipt=json.loads(p.stdout); assert set(receipt['accepted_asset_ids']) == {a['id'] for a in assets}
candidate=WORK/'candidate'; receipt_path=next((candidate/'content/production/parallel/receipts').glob('*.json')).relative_to(candidate).as_posix()
new=publish_candidate.commit_candidate(candidate,REPO,head,'Disposable synthetic multi-author integration')
publish_candidate.publish(candidate,REPO,'local',head,rid,'smoke-lock','b'*64,release['integration_branch'],receipt_path=receipt_path)
assert publish_candidate.remote_head(REPO,'local',release['integration_branch'])==new
assert claims.read_snapshot(REPO,'local')[1]['integration_lock']['status']=='released'
print(json.dumps({'workspace':str(WORK),'synthetic_mock_review':True,'accepted_asset_ids':receipt['accepted_asset_ids'],'local_atomic_push':True,'publication_approved':False},indent=2))
