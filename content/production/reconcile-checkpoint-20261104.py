"""Coordinator checkpoint reconciliation after confirming no workers are running.
This is a one-shot audit script for this checkpoint, not an unattended dispatcher.
"""
import collections,datetime,hashlib,json,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'tools'));import production_queue as q
now=datetime.datetime.now(datetime.timezone.utc).isoformat();ledger=R/'production/ledger.jsonl';jobs=q.load_ledger(ledger)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
assets={a['id']:a for p in (R/'batches').rglob('assets.jsonl') for a in map(json.loads,p.read_text().splitlines())}
accepted={(a['asset_id'],a['revision'],a['content_sha256']):a for a in map(json.loads,(R/'production/reviews/model-acceptance.jsonl').read_text().splitlines())}
protected={p:sha(p) for p in (R/'batches').rglob('assets.jsonl')};events=[];restart=[];mismatches=[]
for jid,j in jobs.items():
 d=R/'staging'/jid;files=[p for p in d.glob('*') if p.is_file() and not any(t in p.name for t in ['inputs','assignment','keys_B','author-raw','pre-'])];hashes={str(p.relative_to(R)):sha(p) for p in files};state=j['state'];next_action='No worker running; preserved completed output';blocking=[]
 refs=[str(p.relative_to(R)) for p in files if p.name in ['review.json','recheck.json','hsk-recheck.json','family-review.json'] or (p.name.startswith('recheck-') and p.suffix=='.json')]
 matches=[];own=[];source=d/'assets.jsonl';ids=j.get('allocated_asset_ids',[])
 if source.exists():
  own=list(map(json.loads,source.read_text().splitlines()))
  matches=[a for a in own if (a['id'],a['revision'],q.content_hash(a)) in accepted]
 if jid.startswith('REVIEW'):
  state='review_complete' if refs else 'blocked';next_action='Consume preserved independent report; no acceptance is inferred by this audit'
  if jid=='REVIEW-AUTH-e000027-reading-001':next_action='Recheck revision2 from REPAIR-e000027-reading-001 after assembly/mechanics'
 elif jid.startswith('TOOL-'):
  state='integrated_tooling';next_action='Installed tooling retains proposal, tests and coordinator decisions; current tool hash may be a reviewed successor'
 elif jid.startswith('ESC-'):
  state='adjudicated';next_action='Decision consumed by contextual annotation repair; keep limitations and evidence'
 elif jid.startswith('LEX-'):
  frozen=sorted((R/'production/frozen').glob(jid+'-v*.json'))
  state='frozen' if frozen else 'lexical_review';next_action=('Continue bounded authoring from latest approved frozen projection; deferred scopes remain unresolved' if frozen else 'Dispatch fresh independent lexical review; do not author unfrozen meanings')
 elif jid.startswith('REPAIR-LEX-'):
  state='frozen';next_action='Exact repaired lexical outputs bound in independent recheck and coordinator frozen projection'
 elif own:
  if len(matches)==len(own):
   state='accepted_draft';next_action='Integrated exact revisions; human approval and publication remain pending'
  elif ids and all(x in assets and (x,assets[x]['revision'],q.content_hash(assets[x])) in accepted for x in ids):
   state='superseded';next_action='Original revisions preserved; accepted descendants integrated. No approval assigned to rejected predecessor bytes.'
  else:
   state='mechanical_validation';next_action='Assemble/annotate current semantic output, run base and field checks, then independent review/recheck'
   if jid=='AUTH-e000027-reading-001':state='superseded';next_action='Revision2 semantic repair exists under REPAIR-e000027-reading-001; assemble that successor'
 elif jid.startswith('COORD-'):
  state='repair_complete';next_action='Coordinator repair artifacts retained; exact accepted descendants in acceptance ledger'
 else:
  state='blocked';next_action='Inspect existing handoff and outputs before resuming; no current worker'
 changes={'state':state,'lease':None,'output_hashes':hashes,'review_references':refs or j.get('review_references',[]),'blocking_findings':blocking,'next_action':next_action,'last_reconciled_at':now,'worker_execution':'completed_or_not_running_verified_by_collaboration_list','accepted_output_ids':[a['id'] for a in matches]}
 if ids:changes['canonical_descendants']=[{'asset_id':x,'revision':assets[x]['revision'],'content_sha256':q.content_hash(assets[x])} for x in ids if x in assets]
 events.append({'event_version':1,'job_id':jid,'actor':'root','action':'checkpoint_reconcile','at':now,'changes':changes,'reason':'Reconcile actual durable outputs and exact acceptance records after worker completion; does not create any review or approval'})
 if state in ['mechanical_validation','lexical_review','blocked']:restart.append({'job_id':jid,'state':state,'next_action':next_action,'handoff':j['handoff_path'],'allocated_asset_ids':ids})
 for p,h in j['input_hashes'].items():
  if not (R/p).is_file() or sha(R/p)!=h:
   candidate=next((str(z.relative_to(R)) for z in (R/'production/tool-history').glob('*') if z.is_file() and sha(z)==h),None)
   if not candidate:
    git=subprocess.run(['git','show','HEAD:content/'+p],cwd=R,capture_output=True)
    if git.returncode==0 and hashlib.sha256(git.stdout).hexdigest()==h:candidate='git:0100af680f52f43ef87e4e896d5f07c81294f362:content/'+p
   mismatches.append({'job_id':jid,'path':p,'frozen_hash':h,'current_hash':sha(R/p) if (R/p).exists() else None,'archive_reference':candidate,'meaning':'Historical consumed input differs from its successor; original envelope was not repinned. If needed, recover original hash before reusing job.'})
with ledger.open('a') as f:
 for e in events:f.write(json.dumps(e,ensure_ascii=False)+'\n')
q.check_overlap([json.loads(p.read_text()) for p in (R/'production/jobs').glob('*.json')]);q.load_ledger(ledger)
assert protected=={p:sha(p) for p in protected}
save(R/'production/restart-state.json',{'recorded_at':now,'active_workers':[],'root_execution_active':True,'jobs':restart,'input_version_transitions':mismatches,'restart_commands':['python tools/materialize.py','python tools/checkpoint.py','python tools/production_queue.py validate production/jobs/<selected-job>.json --verify-inputs'],'materialization_rule':'Only materialize after checkout or after refresh_shards has captured current modified canonical files; never overwrite newer local canonical work','release_blockers':['Unfinalized sense inventories','Remaining authored slots in reports/checkpoint.json','Legacy15 speaking assets fail strict Chinese field checks','Qualified human approvals and audio absent','Rights/application-integration/publication gates still pending']})
# Count reported first-pass outcomes, not measured linguistic accuracy.
origins={aid:j for j in jobs.values() if j['role'].endswith('_author') for aid in j['allocated_asset_ids']};obs=[]
for p in (R/'staging').glob('REVIEW-*/review.json'):
 data=json.load(open(p));rows=next((data[k] for k in ['assets','reviews','records','asset_reviews'] if isinstance(data.get(k),list)),[])
 if not rows and data.get('asset_id'):rows=[data]
 for row in rows:
  aid=row.get('asset_id',row.get('id'));a=origins.get(aid)
  if not a:continue
  obs.append({'author_job':a['job_id'],'author_model':a['model'],'author_reasoning_effort':a['reasoning_effort'],'asset_id':aid,'reviewed_revision':row.get('revision'),'decision':row.get('decision'),'report':str(p.relative_to(R)),'reviewer_identity':data.get('reviewer_identity'),'finding_count':len(row.get('issues',row.get('findings',[])))})
save(R/'production/metrics/development-review-observations.json',{'recorded_at':now,'observations':obs,'decision_counts':dict(collections.Counter(x['decision'] for x in obs)),'interpretation':'Reported development-review dispositions. Not a gold evaluation, model-superiority measurement or empirical accuracy. Author versus assembler causality is not inferred from model IDs.','repair_rounds':'Exact staged revision histories and recheck files; coordinator corrections retain separate provenance','latency':'Worker wall time combines tool waits and reasoning. Two earlier handoffs experienced ~20 and ~24 minute tool/orchestration waits; not model-inference latency. No comparable latency measurement available.','usage':None,'cost':None})
print(json.dumps({'jobs_reconciled':len(events),'ready_restart_jobs':len(restart),'historical_input_transitions':len(mismatches),'first_review_observations':len(obs)}))
