"""Run-owned packaging only; immutable release validators are never modified."""
import argparse,copy,datetime,hashlib,importlib.util,json,pathlib,re,runpy,shutil,sys
C=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content')
R=pathlib.Path('/workspace/mandarin-release-v2-511/content')
O=pathlib.Path('/tmp/mandarin-v2-overlay-511/content')
B=C/'staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b'
def read(p):return json.loads(p.read_text())
def rows(p):return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def write_rows(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in x))
def repo(p):return p.relative_to(C.parent).as_posix()
def embed(s):
    if not isinstance(s,str):return None
    if s.startswith(str(C.parent)+'/'):return pathlib.Path(s).relative_to(C.parent).as_posix()
    if s.startswith(str(R.parent)+'/'):return pathlib.Path(s).relative_to(R.parent).as_posix()
    if s.startswith('/') or '..' in pathlib.PurePosixPath(s).parts or '#' in s:return None
    return s if s.startswith('content/') else 'content/'+s
p=argparse.ArgumentParser();p.add_argument('--tag',required=True);p.add_argument('--scope',required=True);a=p.parse_args()
assert re.fullmatch(r'[A-Za-z0-9_-]+',a.tag)
cfg=read(pathlib.Path(a.scope));D=B/'deliverables'/a.tag;P=B/('delivery-'+a.tag)
D.mkdir(parents=True,exist_ok=False);P.mkdir(exist_ok=False)
state=runpy.run_path('/tmp/reconcile_511_v2.py');latest=state['latest'];versions=state['versions'];ledger=read(B/'v2-ledger.json')
write(D/'ledger-snapshot.json',ledger);write(D/'scope-snapshot.json',cfg)
sys.path.insert(0,str(R/'tools'));import batch_check,validate,validate_sequences
sys.path.insert(0,str(R/'production/parallel'));import delivery
release=read(R/'production/parallel/release.json');template=read(B/'migration-wrapper-v2/delivery.json')
m={k:copy.deepcopy(v) for k,v in template.items() if k not in ['files','sense_inventory','dependencies']}
m.update(author_identity='26f023aa-coordinator-package-not-one-author',status='incomplete',assets=repo(D/'assets.jsonl'),reviews=[],lineage=[],mechanical_checks=[repo(D/'mechanical.json')],annotations=[],frozen_author_assignments=[],asset_provenance=[],lexical_provenance=[],quantities=[],blocked=cfg['blocked'],remaining=cfg['remaining'],restart=cfg['restart'],sense_inventory=cfg['sense_inventory'])
deps=copy.deepcopy(template['dependencies']);payload={};queue=[];scanning=None;historical_resolutions=[]
prefix=repo(B)+'/'
def add(raw,sha=None,kind='evidence'):
    name=embed(raw)
    if not name:return
    path=C.parent/name
    if not path.is_file():
        path=R.parent/name
    if not path.is_file() and scanning and '/' not in raw:
        local=C.parent/pathlib.PurePosixPath(scanning).parent/raw
        if local.is_file():path=local;name=repo(local)
    if not path.is_file():raise ValueError('missing bound file '+name+' referenced by '+str(scanning))
    actual=h(path)
    if sha is not None and actual!=sha:
        # Initial annotation reports predate the first frozen asset review. Their
        # immutable log names retain the then-current path, while its bytes are
        # preserved in a named pre-context snapshot. Never remap a job input pin.
        if scanning and pathlib.PurePosixPath(scanning).name.startswith(('mechanical-','assembly-')) and name.startswith(prefix):
            candidates=[p for p in path.parent.glob('*') if p.is_file() and h(p)==sha]
            if candidates:
                alias=sorted(candidates)[0];add(repo(alias),sha)
                historical_resolutions.append({'report_path':scanning,'original_source_path':name,'original_source_sha256':sha,'preserved_source_path':repo(alias),'status':'historical_pre_review_analysis; not current acceptance evidence'})
                return
        raise ValueError('stale original pin '+name+' referenced by '+str(scanning))
    if name.startswith(prefix):
        if name not in payload:payload[name]={'path':path,'sha256':actual,'kind':kind};queue.append(name)
        elif kind!='evidence':
            assert payload[name]['kind'] in ['evidence',kind],(name,payload[name]['kind'],kind)
            payload[name]['kind']=kind
    else:
        assert (R.parent/name).is_file() and h(R.parent/name)==actual,'nonrelease dependency '+name
        if name in deps:assert deps[name]==actual,'conflicting dependency '+name
        deps[name]=actual
def scan(x):
    if isinstance(x,list):
        for v in x:scan(v)
    elif isinstance(x,dict):
        for k,v in x.items():
            if isinstance(k,str) and '/' in k and isinstance(v,str) and re.fullmatch('[0-9a-f]{64}',v):add(k,v)
        for pk,hk in [('path','sha256'),('source','source_sha256'),('review_report','review_sha256'),('original_assignment','original_assignment_sha256'),('assignment','assignment_sha256')]:
            if isinstance(x.get(pk),str) and isinstance(x.get(hk),str) and re.fullmatch('[0-9a-f]{64}',x[hk]):add(x[pk],x[hk])
        for k,v in x.items():
            if k.endswith('_path') and isinstance(v,str):
                hk=k[:-5]+'_sha256'
                if isinstance(x.get(hk),str) and re.fullmatch('[0-9a-f]{64}',x[hk]):add(v,x[hk])
        for v in x.values():scan(v)
sys.path.insert(0,str(B/'V2-COORDINATOR-26f023aa'))
import lexical_resolution_s488
lexical_resolution_s488.verified_pair()
tables={k:{} for k in ['lexicon','senses','patterns','pronunciations']}
for lr in cfg['lexical_reviews']:
    rp=C.parent/embed(lr);r=read(rp);add(repo(rp))
    author_key='repair_assignment' if r.get('repair_job_id') else 'author_assignment'
    ap=C.parent/embed(r[author_key+'_path']);add(repo(ap),r[author_key+'_sha256'])
    m['lexical_provenance'].append({'review_path':repo(rp),'assignment_path':repo(ap),'assignment_sha256':h(ap)})
    for raw,sha in r['reviewed_output_hashes'].items():
        path=C.parent/embed(raw);add(raw,sha);key=path.stem
        if key in tables:
            for row in rows(path):
                tables[key][row['id']]=lexical_resolution_s488.select(tables[key].get(row['id']),row)
m['lexical_deltas']={k:repo(D/(k+'.jsonl')) for k in tables}
for k,v in tables.items():
    write_rows(D/(k+'.jsonl'),[v[id] for id in sorted(v)]);add(repo(D/(k+'.jsonl')),kind='lexical')
    baseline=rows(R/'data'/(k+'.jsonl'));known={x['id'] for x in baseline}
    write_rows(O/'data'/(k+'.jsonl'),[v.get(x['id'],x) for x in baseline]+[x for id,x in v.items() if id not in known])
current=[]
for aid,x in sorted(latest.items()):
    row=copy.deepcopy(x['asset']);row['status'].update(mechanical='passed' if x['mechanical_passed'] else 'failed',model_review='passed' if x['accepted_draft'] else ('changes_required' if x['review_decisions'] else 'pending'),human_review='pending',publication='draft');assert validate.content_hash(row)==x['content_sha256'];current.append(row)
    for revision in range(1,row['revision']+1):
        v=versions[(aid,revision)];source=C/v['source'];job=B/v['job_id']/'assignment.json';add(repo(source));add(repo(job))
        m['asset_provenance'].append({'asset_id':aid,'revision':revision,'content_sha256':v['content_sha256'],'assignment_path':repo(job),'assignment_sha256':h(job),'source_path':repo(source),'source_sha256':h(source)})
        if revision==1:m['frozen_author_assignments'].append(repo(job))
        if revision<row['revision']:m['lineage'].append(repo(source))
m['frozen_author_assignments']=sorted(set(m['frozen_author_assignments']));m['lineage']=sorted(set(m['lineage']))
for path in m['lineage']:add(path,kind='lineage')
write_rows(D/'assets.jsonl',current);add(m['assets'],kind='asset')
report=batch_check.check(O,D/'assets.jsonl');write(D/'mechanical-full.json',report);add(repo(D/'mechanical-full.json'))
mechanical=[]
for row in current:
    issues=[x for x in report['validator']['issues'] if x.get('severity')=='error' and x.get('asset_id') in [None,row['id']]]
    issues += [x for key in ['field_issues','contextual_findings'] for x in report[key] if x.get('asset_id') in [None,row['id']]]
    mechanical.append({'asset_id':row['id'],'revision':row['revision'],'content_sha256':validate.content_hash(row),'passed':not issues,'issues':issues})
write(D/'mechanical.json',{'validator_sha256':h(R/'tools/validate.py'),'command':'Immutable v2 tools.batch_check.check(disposable real-file overlay, this exact aggregate); original full logs at mechanical-full.json','source':m['assets'],'source_sha256':h(D/'assets.jsonl'),'records':mechanical});add(repo(D/'mechanical.json'),kind='mechanical')
mechanical_ids={r['asset_id'] for r in mechanical if r['passed']};reviewed=set();accepted=set()
for jid,j in ledger['jobs'].items():
    paths=[]
    if j.get('review_path'):paths.append(j['review_path'])
    paths += j.get('retained_review_paths',[])
    for raw in paths:
        rp=C/raw;r=read(rp)
        if not r.get('assets'):continue
        m['reviews'].append(repo(rp));add(repo(rp),kind='review')
        for d in r['assets']:
            aid=d['asset_id']
            if aid not in latest:continue
            v=latest[aid]
            if d.get('revision',d.get('input_revision'))==v['asset']['revision'] and d.get('input_content_sha256',d.get('content_sha256'))==v['content_sha256']:
                reviewed.add(aid)
                if d['decision']=='accepted_draft':accepted.add(aid)
        jobdir=rp.parent
        for p in jobdir.glob('*.json'):add(repo(p))
        for p in (B/'V2-COORDINATOR-26f023aa').glob('*'+jid+'*.json'):add(repo(p))
m['reviews']=sorted(set(m['reviews']))
assert accepted<=mechanical_ids,'aggregate mechanical regression in accepted assets'
for j in ledger['jobs'].values():
    if not j.get('assembled_source'):continue
    jobdir=(C/j['assembled_source']).parent.parent
    for p in jobdir.glob('*'):
        if p.is_file():add(repo(p))
    for p in (jobdir/'assembled').glob('*'):
        if p.is_file():add(repo(p))
families=cfg.get('family_links',{'edges':[]});write(D/'family-links.json',families);m['family_links']=repo(D/'family-links.json');add(m['family_links'],kind='family')
for p in cfg.get('extra_evidence',[]):add(p)
for item in m['sense_inventory']:
    for ref in item['source_evidence']+item['review_evidence']:add(ref['path'],ref['sha256'])
    for sid in item['taught_sense_ids']:
        for kind,required in [('listening',3),('reading',3),('speaking',3),('writing',3),('introduction',1)]:
            required += sum(x['quantity'] for x in release['extra_requirements'] if x.get('entry_id')==item['entry_id'] and x.get('sense_id')==sid and x.get('type')==kind)
            ids={x['id'] for x in current if x['entry_id']==item['entry_id'] and x['sense_id']==sid and x['type']==kind}
            m['quantities'].append({'entry_id':item['entry_id'],'sense_id':sid,'type':kind,'required':required,'authored':len(ids),'mechanically_valid':len(ids&mechanical_ids),'model_reviewed':len(ids&reviewed),'accepted_draft':len(ids&accepted),'remaining':max(0,required-len(ids&accepted))})
taught={s for i in m['sense_inventory'] for s in i['taught_sense_ids']};sels=[tables['senses'][s] for s in sorted(taught) if s in tables['senses']];good=[x for x in current if x['id'] in accepted]
for primary in [True,False]:
    r=validate_sequences.check(sels,good,families,primary_only=primary);name='initial-primary.json' if primary else 'full-reserve.json';write(D/name,r);add(repo(D/name))
m['progress']={'required':sum(x['required'] for x in m['quantities']),'authored':len(current),'mechanically_valid':len(mechanical_ids),'model_reviewed':len(reviewed),'accepted_draft':len(accepted),'initial_primary_ready':False,'full_reserve_ready':False}
rootmap,issues=validate_sequences.resolve_families(current,families);assert not issues
m['family_readiness']={key:{'structurally_ready':delivery.structurally_ready(taught,m['sense_inventory'],current,accepted,n,lambda f:rootmap.get(f,f)),'ready':False} for key,n in [('initial_primary',3),('full_reserve',5)]}
if cfg.get('complete'):
    assert all(i['finalized'] for i in m['sense_inventory']) and not any(q['remaining'] for q in m['quantities']) and not m['blocked'] and not m['remaining'] and not m['restart']
    m['status']='complete'
write(D/'package-limits.json',{'canonical_coverage':0,'human_approved':0,'published':0,'audio_produced':0,'out_of_scope_changes':[],'cost':None,'usage':None,'lead_identity':'26f023aa-lead','initial_annotation_contributor':'26f023aa-lead; exact initial contextual decisions retained; all reviewers distinct from lead and actual authors','actual_stage_evidence':repo(D/'ledger-snapshot.json'),'scope_limit':'Only finalized or explicitly pending selected inventories in this manifest; blocked/unopened entries remain unfinished. No local count increases canonical coverage.','created_at':datetime.datetime.now(datetime.timezone.utc).isoformat()})
for p in D.iterdir():
    if p.is_file():add(repo(p))
while queue:
    name=queue.pop();scanning=name;path=payload[name]['path']
    if name==repo(B/'ledger.json'):
        # Historical run ledger is retained byte-for-byte, not executed under v2.
        # Its v1 tooling is preserved in migration-v2/historical-protocol and old commit.
        continue
    if path.suffix=='.json':scan(read(path))
    elif path.suffix=='.jsonl':
        for row in rows(path):scan(row)
write(D/'historical-source-resolutions.json',historical_resolutions);add(repo(D/'historical-source-resolutions.json'))
m['dependencies']=dict(sorted(deps.items()));m['files']=[]
for name,item in sorted(payload.items()):
    target=P/'files'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(item['path'],target);m['files'].append({'path':name,'sha256':item['sha256'],'kind':item['kind']})
write(P/'delivery.json',m)
errors=delivery.validate(P,R.parent);receipt={'package':repo(P),'manifest_sha256':h(P/'delivery.json'),'execution_release_commit':'ab5620589f0480211f6684fb8f068981c5f4a1d6','validator_source':str(R/'production/parallel/delivery.py'),'errors':errors,'valid':not errors,'progress':m['progress'],'created_at':datetime.datetime.now(datetime.timezone.utc).isoformat()};write(B/'V2-COORDINATOR-26f023aa'/('validation-'+a.tag+'.json'),receipt);print(json.dumps(receipt,ensure_ascii=False,indent=2))
sys.exit(bool(errors))
