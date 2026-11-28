import argparse,datetime,hashlib,importlib.util,json,pathlib,sys
C=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content')
R=pathlib.Path('/workspace/mandarin-release-v2-511/content')
B=C/'staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b'
D=B/'V2-COORDINATOR-26f023aa'
def read(p):return json.loads(p.read_text())
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.relative_to(C).as_posix()
def repo(p):return p.relative_to(C.parent).as_posix()
def write(p,obj):
    with p.open('x') as f:f.write(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def update(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
spec=importlib.util.spec_from_file_location('nested_packets',R/'production/parallel/production_packets.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
sys.path.insert(0,str(R/'tools'));import production_queue as q
p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','reveal','ingest']);p.add_argument('job');p.add_argument('--authors',nargs='+');p.add_argument('--report',default='review.json');p.add_argument('--assignment',default='assignment.json');a=p.parse_args();d=B/a.job
l=read(B/'v2-ledger.json')
if a.action=='prepare':
    assert a.authors
    authors={rel(B/j/'assignment.json'):h(B/j/'assignment.json') for j in a.authors}
    sources={rel(B/j/'assembled/assets.jsonl'):h(B/j/'assembled/assets.jsonl') for j in a.authors}
    for j in a.authors:assert l['jobs'][j]['mechanical_passed']
    s={'job_id':a.job,'worker_identity':a.job.lower()+'-sol-high','model':'gpt-6.1-sol','reasoning_effort':'high','parallel_scope':{'assignment_id':'range-e000511-e000515','run_id':'26f023aa625b84ba115f20aca477866b'},'author_jobs':authors,'sources':sources,'product_policy':'Draft model review only. Verify every semantic Chinese/English field, target-dependent assessment, contextual segmentations/readings and exact author_support_glosses from full source (after reveal for receptive). Check cross-modal family independence. No human, audio or publication approval. Preserve blind-before-reveal. Report metadata must include reviewer_model and repository-relative content/ evidence paths, exactly as coordinator report-header.json; do not copy any nonexistent verdict. Write actual decisions per exact revision/content hash, findings severity/field/explanation/proposed repair. Receptive Phase A must read only blind inputs and assignment, never source assets or sibling answer-bearing files.'}
    actual=[json.loads(line) for raw in sources for line in (C/raw).read_text().splitlines() if line.strip()]
    extra_inputs={}
    if all(x['type'] in ['listening','reading'] for x in actual):
        allowed=[]
        for asset in actual:
            visible={('instructions','zh'),('payload','scenario','zh')}
            for ix,question in enumerate(asset['payload']['questions']):
                visible.add(('payload','questions',ix,'prompt','zh'))
                for oi in range(len(question['options'])):visible.add(('payload','questions',ix,'options',oi,'text','zh'))
            surfaces={t['surface'] for t in asset.get('tokens',[])}
            for field in asset.get('field_annotations',[]):
                if tuple(field['path']) in visible:surfaces.update(t['surface'] for t in field['tokens'])
            support={'asset_id':asset['id'],'glosses':[x for x in asset['payload'].get('author_support_glosses',[]) if x['surface'] in surfaces]}
            if asset['payload'].get('target_word_support'):
                support['component_support_en']=asset['payload']['target_word_support'].get('component_support_en')
                support['boundary_instruction_en']=asset['payload']['target_word_support'].get('boundary_instruction_en')
            allowed.append(support)
        support_path=D/('blind-support-'+a.job+'.json')
        write(support_path,{'policy':'Exact authored local support for token surfaces in the standard key-free assessment fields; no answer keys, explanations or author answer arguments. Full support and contextual semantics must still be audited after reveal.','assets':allowed})
        extra_inputs={rel(support_path):h(support_path)}
        s['product_policy']+=' Phase A additionally read only the key-free support file '+rel(support_path)+' SHA256 '+h(support_path)+'. Record this actual input hash in answers_A and final review. Its exact hash is frozen in this assignment policy. Do not open other source files before reveal. After reveal inspect all local supports from full sources, not just compact bindings. For bound objectives test target dependence retaining non-target component support; do not mask the entire word or assume general morphemic approval.'
    write(D/('spec-'+a.job+'.json'),s)
    files=m.prepare(C,s,write=True);trust={k:hashlib.sha256(v).hexdigest() for k,v in files.items()};write(D/('trusted-'+a.job+'.json'),trust)
    env=read(d/'assignment.json')
    header={'job_id':a.job,'reviewer_identity':env['worker_identity'],'reviewer_model':env['model'],'reasoning_effort':env['reasoning_effort'],'assignment_path':repo(d/'assignment.json'),'assignment_sha256':h(d/'assignment.json')}
    if read(d/'inputs.json').get('phase')!='blind_solve':write(d/'report-header.json',header)
    l['jobs'][a.job]={'state':'independent_review','phase':'A' if read(d/'inputs.json').get('phase')=='blind_solve' else 'productive','attempts':1,'repair_count':0,'started_at':now(),'worker_identity':env['worker_identity'],'model':env['model'],'reasoning_effort':env['reasoning_effort'],'trusted_prepare_hashes':trust,'author_jobs':a.authors,'extra_actual_inputs':extra_inputs}
    for j in a.authors:l['jobs'][j]['state']='independent_review'
    print(json.dumps({'assignment':str(d/'assignment.json'),'assignment_sha256':h(d/'assignment.json'),'worker_identity':env['worker_identity'],'phase':l['jobs'][a.job]['phase']}))
elif a.action=='reveal':
    trust=read(D/('trusted-'+a.job+'.json'));assignment=rel(d/'assignment.json');sha=trust[assignment];ans=h(d/'answers_A.json')
    write(D/('reveal-custody-'+a.job+'.json'),{'assignment':assignment,'assignment_sha256':sha,'phase_A_sha256':ans,'persisted_at':now(),'phase_A_precedes_reveal':not(d/'keys_B.json').exists()})
    files=m.reveal(C,assignment,sha,write=True,answers_sha256=ans);trustb={k:hashlib.sha256(v).hexdigest() for k,v in files.items()};write(D/('trusted-reveal-'+a.job+'.json'),trustb)
    env=read(d/'assignment.json');header={'job_id':a.job,'reviewer_identity':env['worker_identity'],'reviewer_model':env['model'],'reasoning_effort':env['reasoning_effort'],'assignment_path':repo(d/'assignment.json'),'assignment_sha256':sha,'phase_A_path':repo(d/'answers_A.json'),'phase_A_sha256':ans,'phase_A_unchanged':True,'keys_B_path':repo(d/'keys_B.json'),'keys_B_sha256':h(d/'keys_B.json'),'phase_B_assignment_path':repo(d/'phase-B-assignment.json'),'phase_B_assignment_sha256':h(d/'phase-B-assignment.json'),'phase_B_input_path':repo(d/'phase-B-inputs.json'),'phase_B_input_sha256':h(d/'phase-B-inputs.json')}
    write(d/'report-header.json',header)
    l['jobs'][a.job].update(phase='B',phase_A_sha256=ans,phase_A_completed_at=now(),reveal_hashes=trustb)
    print(json.dumps({'phase_B_assignment':str(d/'phase-B-assignment.json'),'phase_B_assignment_sha256':h(d/'phase-B-assignment.json'),'report_header':str(d/'report-header.json')}))
else:
    report=read(d/a.report);env=read(d/a.assignment);q.verify_hashes(C,env['input_hashes'])
    assert report['reviewer_identity']==env['worker_identity'];assert report['reviewer_model']==env['model'];assert report['reasoning_effort']==env['reasoning_effort'];assert report['job_id']==a.job
    for pathkey,hashkey in [('assignment_path','assignment_sha256'),('phase_A_path','phase_A_sha256'),('keys_B_path','keys_B_sha256'),('phase_B_assignment_path','phase_B_assignment_sha256')]:
        if pathkey in report:assert report[pathkey].startswith('content/') and h(C.parent/report[pathkey])==report[hashkey]
    source={x['id']:x for raw in env['source_hashes'] for x in [json.loads(z) for z in (C/raw).read_text().splitlines() if z.strip()]}
    assert set(x['asset_id'] for x in report['assets'])==set(env['allocated_asset_ids'])
    for x in report['assets']:assert x['revision']==source[x['asset_id']]['revision'] and x.get('input_content_sha256',x.get('content_sha256'))==q.content_hash(source[x['asset_id']])
    accepted=[x['asset_id'] for x in report['assets'] if x['decision']=='accepted_draft'];failed=[x['asset_id'] for x in report['assets'] if x['decision']!='accepted_draft']
    if l['jobs'][a.job].get('review_path') and l['jobs'][a.job]['review_path']!=rel(d/a.report):
        l['jobs'][a.job]['retained_review_paths']=sorted(set(l['jobs'][a.job].get('retained_review_paths',[])+[l['jobs'][a.job]['review_path']]))
    l['jobs'][a.job].update(state='accepted_draft' if not failed else 'repair',completed_at=now(),review_path=rel(d/a.report),review_sha256=h(d/a.report),accepted_asset_ids=accepted,failed_asset_ids=failed)
    print(json.dumps({'accepted':accepted,'not_accepted':failed,'findings':[{k:x.get(k) for k in ['asset_id','decision','findings']} for x in report['assets']]},ensure_ascii=False,indent=2))
update(B/'v2-ledger.json',l)
