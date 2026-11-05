"""Run-local metadata assembly. Never writes shared repository content."""
from pathlib import Path
import copy
import datetime
import hashlib
import json
import shutil
import subprocess
import sys

C = Path('/workspace/mandarin-e000501-e000505/content')
B = Path(__file__).resolve().parent.parent
V = B / 'v2'
R = Path('/workspace/mandarin-release-v2-ab562058/content')
OVERLAY = Path('/tmp/mandarin501v2-overlay/content')
RUN = B.name
RELEASE = 'ab5620589f0480211f6684fb8f068981c5f4a1d6'
TYPES = ('listening', 'reading', 'speaking', 'writing', 'introduction')

def load(p): return json.loads(p.read_text())
def rows(p): return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def cr(p): return p.relative_to(C).as_posix()
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
def write_rows(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(''.join(json.dumps(x, ensure_ascii=False, separators=(',', ':'))+'\n' for x in data))
def event(job, state, **extra):
    with (V/'ledger.jsonl').open('a') as f:
        f.write(json.dumps(dict(job_id=job,state=state,recorded_at=now(),**extra),ensure_ascii=False)+'\n')

def freeze_retained(suffix):
    author=B/('range501v2-e5a16837-'+suffix+'-retain')
    reviewer=B/('range501v2-e5a16837-review-'+suffix)
    report=load(reviewer/'review.json')
    assert report['all_reviewed_output_hashes_match_envelope'] is True
    assert report['author_job']==load(author/'assignment.json')['job_id']
    for p,h in report['reviewed_output_hashes'].items(): assert sha(C/p)==h
    assert all(x['decision']=='frozen_for_draft' for x in report['entry_decisions'])
    f={n:rows(author/n) for n in ['lexicon.jsonl','senses.jsonl','patterns.jsonl','pronunciations.jsonl']}
    f.update(freeze_id='v2-'+suffix,decision='frozen_for_draft',ready_sense_ids=[s for d in report['entry_decisions'] for s in d['frozen_sense_ids']],ready_pattern_ids=[s for d in report['entry_decisions'] for s in d['frozen_pattern_ids']],deferred_sense_ids=[],review_report=cr(reviewer/'review.json'),review_sha256=sha(reviewer/'review.json'),source_output_hashes=report['reviewed_output_hashes'],human_approved=False,publication=False,frozen_at=now(),retained_content_unchanged=True)
    out=B/'frozen'/('v2-'+suffix+'.json')
    assert not out.exists();save(out,f)
    event(author.name,'frozen',lease_state='released',freeze=cr(out))
    event(reviewer.name,'frozen',lease_state='released',review_sha256=sha(reviewer/'review.json'))
    return out

def initialize_overlay():
    if not OVERLAY.exists():
        shutil.copytree(R,OVERLAY,ignore=shutil.ignore_patterns('__pycache__'))
    # These tools must be copies of exact pinned scripts, never symlinks.
    for n in ['tools/annotate.py','tools/validate.py','tools/production_queue.py','production/parallel/production_packets.py']:
        assert not (OVERLAY/n).is_symlink() and sha(OVERLAY/n)==sha(R/n)
    shutil.copytree(B,OVERLAY/cr(B),dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
    for table in ['lexicon','senses','patterns','pronunciations']:
        merged={x['id']:x for x in rows(R/'data'/(table+'.jsonl'))}
        for suffix in ['lex501503','lex502']:
            folder='range501v2-e5a16837-'+suffix+'-retain'
            if suffix=='lex501503' and (B/'range501v2-e5a16837-lex501503-edition/lexicon.jsonl').exists():
                folder='range501v2-e5a16837-lex501503-edition'
            p=B/folder/(table+'.jsonl')
            if p.exists(): merged.update({x['id']:x for x in rows(p)})
        write_rows(OVERLAY/'data'/(table+'.jsonl'),list(merged.values()))
    return OVERLAY

def development(kind):
    target=V/'development'/(kind+'.json')
    if target.exists(): return target
    release=load(R/'production/parallel/release.json')
    ex=next((x for x in release['exemplars'] if x['type']==kind),None)
    if ex:
        source=R.parent/ex['path'];a=next(x for x in rows(source) if x['id']==ex['asset_id'])
    else:
        source=R/'batches/productive-0001/assets.jsonl';a=next(x for x in rows(source) if x['type']==kind)
    omit={'tokens','field_annotations','supporting_entry_ids','required_known_vocabulary','frequency_support_exceptions','glossed_exceptions','annotation_overrides','difficulty','review_refs'}
    save(target,{'development_only':True,'source_path':str(source.relative_to(R.parent)),'source_sha256':sha(source),'asset':{k:v for k,v in a.items() if k not in omit},'reuse_scope':'Structure only; do not clone passage, plot, choices or key. Human approval is not claimed.'})
    return target

def objective(freeze_path, eid, sid, situations):
    freeze=load(freeze_path)
    entry=next(x for x in freeze['lexicon.jsonl'] if x['id']==eid)
    sense=next(x for x in freeze['senses.jsonl'] if x['id']==sid)
    pats=[x for x in freeze['patterns.jsonl'] if x['sense_id']==sid]
    pr=next(x for x in freeze['pronunciations.jsonl'] if sid in x['sense_ids'])
    reserves=next(x for x in load(R/'production/parallel/reservations.json')['reservations'] if x['assignment_id']==B.parent.name)
    pool=next(x for x in reserves['entry_pools'] if x['entry_id']==eid)
    entry_senses=[x['id'] for x in freeze['senses.jsonl'] if x['entry_id']==eid]
    ordinal=entry_senses.index(sid)
    assets=[];replacements=[]
    for kind in TYPES:
        count=1 if kind=='introduction' else 3
        aids=[x for x in pool['asset_ids'] if '-'+kind+'-' in x]
        fids=[x for x in pool['family_ids'] if '-'+kind+'-' in x]
        family_start=ordinal*(5 if kind in ('reading','listening') else count)
        assert len(situations[kind])==count
        for i,scenario in enumerate(situations[kind]):
            assets.append({'asset_id':aids[ordinal*count+i],'family_id':fids[family_start+i],'type':kind,'situation':scenario,'primary':True})
        if kind in ('reading','listening'):
            replacements.extend({'family_id':fids[family_start+i],'type':kind,'status':'reserved_only_no_asset_no_availability'} for i in (3,4))
    plan={'sense_id':sid,'entry_id':eid,'assets':assets,'replacement_family_reservations':replacements,'relationship_policy':'All situations are planned distinct, not translations/adaptations. Reassess completed texts and add equivalence edges when actual plots overlap. Shared target/property grammar alone is not family equivalence.','initial_asset_requirement':13,'full_reserve_ready':False,'introduction_exclusion':next(x['family_id'] for x in assets if x['type']=='introduction')}
    plan_path=V/'families'/(sid+'.json');assert not plan_path.exists();save(plan_path,plan)
    # Compact prose retains all semantic constraints; exact reviewed rows remain
    # in the pinned freeze for audit.
    remove={'source_evidence','claims','dataset_version','revision','status','human_review','source_refs'}
    packet={'entry_id':eid,'canonical_form':entry['canonical_form'],'frequency':entry['frequency'],'source_evidence':entry['source_evidence'],'sense':{k:v for k,v in sense.items() if k not in remove},'patterns':[{k:v for k,v in p.items() if k not in remove} for p in pats],'pronunciation':{k:v for k,v in pr.items() if k not in remove},'family_plan':cr(plan_path),'frozen_lexical_packet':cr(freeze_path),'scope':'One primary assessed sense; all specified patterns must get realized coverage across four practice modalities. Three core receptive assets are not five reserve families.','support_policy':'Foundation and frequency do not establish knowledge. Explicitly scaffold unfamiliar words and constructions. English explanations; all learner instructions/questions bilingual. Local glossary meanings require contextual review.','approval':'Independent lexical model review only; human pending.'}
    packet_path=V/'objectives'/(sid+'.json');save(packet_path,packet)
    return packet_path

def author_job(packet_path, modality, job_suffix='', reasoning_effort=None):
    obj=load(packet_path);plan=load(C/obj['family_plan']);freeze=C/obj['frozen_lexical_packet']
    kinds=['listening','reading'] if modality=='receptive' else [modality]
    allocation=[x for x in plan['assets'] if x['type'] in kinds]
    jid='range501v2-e5a16837-'+obj['sense']['id']+'-'+modality+job_suffix
    d=B/jid;d.mkdir(exist_ok=False)
    model='gpt-6.1-sol';effort=reasoning_effort or ('high' if modality in ('speaking','writing') else 'medium')
    examples=[development(k) for k in kinds]
    pinned=[packet_path,C/obj['family_plan'],freeze,*examples]
    if obj.get('recognized_compound_evidence'):
        pinned.append(C/obj['recognized_compound_evidence']['path'])
    for name in ['schemas/contract.md','schemas/asset.schema.json','manifests/sources.json','manifests/foundation.json','tools/validate.py','production/author-policy-0.4.md','production/components/receptive-directions-v1.json']:
        pinned.append(C/name)
    prompt=(f'Author exactly {len(allocation)} {modality} assets for {obj["canonical_form"]} {obj["entry_id"]}/{obj["sense"]["id"]}, using the assigned IDs, families and distinct planned situations below. Read the compact shared objective and family plan, pertinent schema/contract and author-policy sections, and development examples (structure only). Return semantic assets.jsonl plus handoff.json. Coordinator supplies annotation, offsets and derived metrics in a separate assembled file. Do not self-review or touch historical/shared files. '
            'Preserve every selected pattern with actual realized coverage across this practice modality; list only realized pattern IDs per asset. An introduction introduces a selected supported pattern, while the four practice modalities collectively receive the full pattern plan. No unsupported senses, traditional substitution, HSK guesses or assumed learner knowledge. '
            'Supply concise asset-local author_support_glosses for unfamiliar/unranked Chinese words including all Chinese questions/options/prompts. Prefer natural low-load vocabulary; avoid name-label ambiguity. Add explicit field/occurrence annotation_overrides only where contextual segmentation needs it, never evidence/turn mirrors. '
            'Receptive: use exact pinned direction component, 3 A/B/C equivalent bilingual questions each, unique exact evidence quotes, plausible distractors, varied keys. At least one question must require target meaning without redundant paraphrase/named-pair shortcut. Listening 45–90 Han, reading 50–110 Han. Natural spoken turns; canonical newline-joined text; 180 Han/minute; audio not_produced. '
            'For the target-dependent question, alternatives should share the relevant subject/object but differ in the target semantic relation, so noun matching does not solve it. Do not supply the scored relation through a redundant plot cue or pre-answer grammar scaffold. Support unfamiliar surrounding language without giving the target answer. '
            'Speaking: 3 genuinely distinct briefs, equivalent bilingual situation facts, proactive opening, >=3 fresh elicitation opportunities, no complete desired response before attempt; Chinese models/corrections hidden until elicitation; application owns counters/termination and corrected repetition is assisted. '
            'Writing: 3 tasks require a reason/explanation/comparison/justification; separate content and target usage 0–2, missing reason content0, thin reason1; no third grammar score; hidden post-submission reference equals text. '
            'Introduction: one natural example with pinyin/translation, usage/pronunciation notes; exposure is not mastery. '
            'Before handoff, check that every local glossary surface occurs in actual Chinese learner fields, has one nonconflicting contextual gloss, and does not accidentally make the assessed target answer visible. Inspect actual field and occurrence boundaries, including numeral plus classifier/time units, possessive particles, sequential adverbs and verb complements; do not infer correctness from longest dictionary matching or apply blanket replacements. '
            'Return checks and scenario summaries for cross-modal family review. No workers may be spawned.')
    a={'job_id':jid,'batch_id':jid,'role':modality+'_author','model':model,'reasoning_effort':effort,'worker_identity':RUN+'-'+jid,
       'dataset_version':'zh-Hans-en-3000-0.1.0','source_manifest_version':'sources-0.1.0','schema_version':'0.1.0','prompt_version':'production-envelope-0.2.0','validator_version':sha(R/'tools/validate.py'),
       'input_hashes':{cr(p):sha(p) for p in pinned},'entry_ids':[obj['entry_id']],'sense_ids':[obj['sense']['id']],'pronunciation_ids':[obj['pronunciation']['id']],'pattern_ids':[p['id'] for p in obj['patterns']],
       'allocated_asset_ids':[x['asset_id'] for x in allocation],'required_outputs':{'assets.jsonl':'Exact semantic authored records; coordinator annotation is separate','handoff.json':'Output hash, actual model provenance, checks, situations, unresolved findings'},
       'lexical_packet':cr(packet_path),'evidence_excerpts':obj['source_evidence'],'allowed_vocabulary_reference':'manifests/foundation.json',
       'grammar_prerequisites':['g-svo','g-time-before-verb','g-negation-bu','g-negation-mei','g-shi','g-you','g-possessive-de','g-question-ma','g-question-word','g-reason-yinwei','g-modal-hui','g-aspect-le','g-location-zai','g-comparison-bi'],
       'scaffold_rules':obj['support_policy'],'development_examples':[cr(x) for x in examples],'owned_paths':[cr(d)+'/'],
       'validation_commands':['Verify exact ID/type/quantity allocation and input hashes; check bilingual structure, unique evidence quotes, Han counts. Do not invoke annotator or legacy global validator.'],
       'explicit_exclusions':['No agents','No shared files or canonical writes','No other targets or ID allocation','No audio or publication','No self-review/acceptance','Do not copy plots or answers from development examples'],
       'handoff_path':cr(d/'handoff.json'),'unresolved_issue_format':{'id':'stable finding','severity':'blocking|major|minor','affected_ids':'exact IDs','evidence':'field and reason','next_action':'specific resolution'},
       'task':prompt,'allocation':allocation,'execution_release_commit':RELEASE,'created_at':now(),'state':'authoring','attempts':1,'repair_count':0}
    sys.path.insert(0,str(R/'tools'));import production_queue
    production_queue.validate_envelope(a);production_queue.verify_hashes(C,a['input_hashes'])
    save(d/'assignment.json',a);event(jid,'authoring',lease_state='prepared',assignment=cr(d/'assignment.json'),assignment_sha256=sha(d/'assignment.json'),allocation=allocation)
    return d/'assignment.json'

def assemble(jid):
    d=B/jid; job=load(d/'assignment.json'); source=d/'assets.jsonl'
    assets=rows(source)
    assert {a['id'] for a in assets}==set(job['allocated_asset_ids'])
    assert all(a['entry_id'] in job['entry_ids'] and a['sense_id'] in job['sense_ids'] and set(a['pattern_ids'])<=set(job['pattern_ids']) for a in assets)
    sys.path.insert(0,str(R/'tools'));import production_queue
    production_queue.verify_hashes(C,job['input_hashes'])
    initialize_overlay()
    output=OVERLAY/cr(d)/'assets-annotated.jsonl'
    assert not (d/'assets-annotated.jsonl').exists()
    shutil.copyfile(source,output)
    subprocess.run([sys.executable,str(OVERLAY/'tools/annotate.py'),'--batch',str(output),'--cedict',str(OVERLAY/'research/lexical/snapshots/cedict-20261103.txt.gz')],check=True)
    import batch_check
    report=batch_check.check(OVERLAY,output)
    shutil.copyfile(output,d/'assets-annotated.jsonl')
    save(d/'mechanical-preflight.json',report)
    save(d/'assembly.json',{'source':cr(source),'source_sha256':sha(source),'assembled_source':cr(d/'assets-annotated.jsonl'),'assembled_source_sha256':sha(d/'assets-annotated.jsonl'),'script_root':str(OVERLAY),'execution_release':RELEASE,'annotator_sha256':sha(R/'tools/annotate.py'),'assembled_at':now(),'semantic_author':job['worker_identity'],'coordinator_role':'Deterministic field/token/evidence/duration metadata only; no model review or acceptance.'})
    pending={a['id']:[] for a in assets}
    for finding in report['contextual_findings']:
        pending.setdefault(finding.get('asset_id'),[]).append(finding)
    event(jid,'mechanical_validation',lease_state='released',source_sha256=sha(source),assembled_sha256=sha(d/'assets-annotated.jsonl'),mechanical_passed=report['validator']['mechanical_checks_passed'],field_issue_count=len(report['field_issues']),contextual_findings=len(report['contextual_findings']))
    register_source(d/'assets-annotated.jsonl',d/'assignment.json')
    return {'mechanical':report['validator'],'fields':report['field_issues'],'context':pending}

def register_source(source, assignment):
    """Keep exact producer bindings; carried copies do not change attribution."""
    sys.path.insert(0,str(R/'tools'))
    import production_queue
    path=V/'asset-index.json'
    index=load(path) if path.exists() else {'version':1,'records':[]}
    existing={(x['asset_id'],x['revision']):x for x in index['records']}
    job=load(assignment)
    assert cr(source).startswith(cr(assignment.parent)+'/')
    for asset in rows(source):
        key=(asset['id'],asset['revision']); h=production_queue.content_hash(asset)
        if key in existing:
            assert existing[key]['content_sha256']==h, key
            continue
        assert asset['id'] in job['allocated_asset_ids']
        if asset['revision']>1:
            assert (asset['id'],asset['revision']-1) in existing,key
            assert asset['lineage']['repair_job_id']==job['job_id'],key
        item={'asset_id':asset['id'],'revision':asset['revision'],'content_sha256':h,
              'assignment_path':'content/'+cr(assignment),'assignment_sha256':sha(assignment),
              'source_path':'content/'+cr(source),'source_sha256':sha(source)}
        index['records'].append(item);existing[key]=item
    index['updated_at']=now();save(path,index)

def narrow_annotation_repair(jid, source, source_assignment, review, overrides_by_id):
    """Apply only explicit reviewed occurrence fixes; preserve exact ancestry."""
    sys.path.insert(0,str(R/'tools'))
    import production_queue
    ids=set(overrides_by_id)
    original={a['id']:a for a in rows(source) if a['id'] in ids}
    assert set(original)==ids
    d=B/jid;d.mkdir()
    # Reuse already retained predecessor paths. Otherwise extract exact selected
    # JSONL lines so a carried current record cannot duplicate a lineage record.
    known={}
    for binding in load(V/'asset-index.json')['records']:
        a=next(x for x in rows(C.parent/binding['source_path']) if x['id']==binding['asset_id'] and x['revision']==binding['revision'])
        if a['revision']>1:
            known[(a['id'],a['revision']-1)]=a['lineage']['predecessor_source']
    missing={aid for aid,a in original.items() if (aid,a['revision']) not in known}
    if missing:
        predecessor=d/'predecessors.jsonl'
        predecessor.write_text(''.join(line for line in source.read_text().splitlines(keepends=True) if json.loads(line)['id'] in missing))
        for aid in missing:known[(aid,original[aid]['revision'])]='content/'+cr(predecessor)
        save(d/'predecessor-extraction.json',{'source':'content/'+cr(source),'source_sha256':sha(source),'subset':'content/'+cr(predecessor),'subset_sha256':sha(predecessor),'method':'Exact original JSONL line extraction, without rewriting the original producing source','created_at':now()})
    job=copy.deepcopy(load(source_assignment))
    job.update(job_id=jid,batch_id=jid,role='reviewed_occurrence_annotation_repair',model='deterministic-python-3.12',reasoning_effort='deterministic',worker_identity=RUN+'-coordinator',allocated_asset_ids=sorted(ids),pattern_ids=sorted({p for a in original.values() for p in a['pattern_ids']}),owned_paths=[cr(d)+'/'],handoff_path=cr(d/'handoff.json'),created_at=now(),state='repair',repair_count=job.get('repair_count',0)+1,
               task='Apply only the exact occurrence overrides supplied by the independent report. Preserve all learner strings and existing valid overrides. Increment the affected records and bind actual immediate predecessor path/file/content hashes. Coordinator annotation and validation precede a fresh actual reviewer check; no approval is manufactured.')
    if 'allocation' in job:job['allocation']=[x for x in job['allocation'] if x['asset_id'] in ids]
    job['required_outputs']={'assets.jsonl':len(ids),'handoff.json':1}
    pins={source,source_assignment,review,*[C.parent/known[(aid,a['revision'])] for aid,a in original.items()]}
    for p in pins:job['input_hashes'][cr(p)]=sha(p)
    production_queue.validate_envelope(job);production_queue.verify_hashes(C,job['input_hashes']);save(d/'assignment.json',job)
    output=[]
    for aid,old in original.items():
        a=copy.deepcopy(old);a['revision']+=1
        for k in ['tokens','field_annotations','supporting_entry_ids','required_known_vocabulary','frequency_support_exceptions','glossed_exceptions','difficulty','review_refs']:a.pop(k,None)
        for override in overrides_by_id[aid]:
            override=copy.deepcopy(override);override['review_reference']='content/'+cr(review)
            a.setdefault('annotation_overrides',[]).append(override)
        predecessor=C.parent/known[(aid,old['revision'])]
        a['lineage'].update(supersedes=f"{aid}@{old['revision']}",predecessor_source='content/'+cr(predecessor),predecessor_source_sha256=sha(predecessor),predecessor_content_sha256=production_queue.content_hash(old),repair_job_id=jid,repair_operator=job['worker_identity'],repair_method='Exact independent-review occurrence annotation correction; learner text unchanged')
        assert a['payload']==old['payload'] and a['text']==old['text'] and a['instructions']==old['instructions']
        output.append(a)
    write_rows(d/'assets.jsonl',output)
    save(d/'handoff.json',{'job_id':jid,'actual_contributor':job['worker_identity'],'input_hashes':job['input_hashes'],'source_sha256':sha(d/'assets.jsonl'),'learner_strings_unchanged':True,'review_pending':True,'created_at':now()})
    return assemble(jid)

def prepare_review(jid, suffix='review', source_name='assets-annotated.jsonl', report_name='mechanical-preflight.json', policy_extra=''):
    d=B/jid; source=d/source_name; job=load(d/'assignment.json')
    report=load(d/report_name)
    assert report['validator']['mechanical_checks_passed'] and not report['field_issues']
    assert not report['contextual_findings'], 'Resolve all candidate/unresolved findings before dispatch or preserve specific adjudication.'
    rjid=jid+'-'+suffix
    spec={'job_id':rjid,'worker_identity':RUN+'-'+rjid,'model':'gpt-6.1-sol','reasoning_effort':'high','parallel_scope':{'assignment_id':B.parent.name,'run_id':RUN},'author_jobs':{cr(d/'assignment.json'):sha(d/'assignment.json')},'sources':{cr(source):sha(source)},'product_policy':'Independent exact-revision linguistic and assessment review; human pending. Check all Chinese fields and contextual bindings, target dependence without redundant paraphrase or named-pair shortcuts, bilingual equivalence, all patterns, cross-modal family distinctness and learner-independent scaffolds. For receptive Phase A, read only the blind learner projection and routing metadata; author planning fields and author/source files are not permitted until reveal. A later Phase B must compare the persisted answers with keys. Do not claim actual pronunciation/audio or mastery. Productive models hidden before attempt, corrections assisted, app owns counters. Writing reason missing -> content0; separate usage 0–2.'}
    spec['product_policy'] += ' Report metadata must retain reviewer_identity=assignment.worker_identity, reviewer_model=assignment.model and reasoning_effort=assignment.reasoning_effort as configured routing values; record actual runtime agent separately and actual_model=null when unexposed. Use repository-relative content/ paths for report bindings. The exact decision container is a top-level assets array, with asset_id, revision, input_content_sha256, decision and findings on every item; do not substitute asset_reviews. Include job_id, assignment_path and assignment_sha256, and actual input hashes. Receptive reports additionally bind original Phase A assignment, persisted Phase A answers, keys and Phase B assignment, and affirm Phase A unchanged only after verification. Preserve actual decisions and exact content hashes; these metadata requirements never supply a linguistic approval. ' + policy_extra
    specpath=V/'review-specs'/(rjid+'.json');save(specpath,spec)
    result=subprocess.run([sys.executable,str(R/'production/parallel/production_packets.py'),'--root',str(C),'--write','prepare',cr(specpath)],capture_output=True,text=True)
    if result.returncode:
        raise ValueError(result.stderr or result.stdout)
    rp=B/rjid
    trusted={'job_id':rjid,'assignment_path':cr(rp/'assignment.json'),'assignment_sha256':sha(rp/'assignment.json'),'inputs_sha256':sha(rp/'inputs.json'),'source_path':cr(source),'source_sha256':sha(source),'prepared_at':now(),'helper_sha256':sha(R/'production/parallel/production_packets.py')}
    save(V/'trusted'/(rjid+'.json'),trusted)
    if any(a['type'] in ('listening','reading') for a in rows(source)):
        env=load(rp/'assignment.json')
        safe={k:env[k] for k in ['job_id','batch_id','role','model','reasoning_effort','worker_identity','dataset_version','source_manifest_version','schema_version','prompt_version','validator_version','entry_ids','sense_ids','pronunciation_ids','pattern_ids','allocated_asset_ids','owned_paths','required_outputs','handoff_path','explicit_exclusions'] if k in env}
        safe.update(phase='A',assignment_path=trusted['assignment_path'],assignment_sha256=trusted['assignment_sha256'],blind_input_path=cr(rp/'inputs.json'),blind_input_sha256=trusted['inputs_sha256'],task='Before reveal open only this safe routing view and inputs.json. Do not open the full assignment, author planning fields, sources, other reviews or keys. Hashing assignment bytes without displaying them is allowed. Solve all questions with actual reasoning/ambiguities, save answers_A.json using the exact helper format, then stop and report its hash. The coordinator controls reveal. This view is dispatch metadata; release-generated envelope and blind projection are unchanged. No acceptance during Phase A.')
        save(rp/'phase-A-routing.json',safe)
        trusted['safe_routing_sha256']=sha(rp/'phase-A-routing.json')
        save(V/'trusted'/(rjid+'.json'),trusted)
    event(jid,'independent_review',review_job=rjid)
    event(rjid,'independent_review',lease_state='prepared',**{k:v for k,v in trusted.items() if k!='job_id'})
    return trusted

def record_review(report_path):
    """Record actual exact-revision reviewer decisions; never invent approval."""
    report=load(report_path)
    ap=Path(report['assignment_path'])
    ap=C.parent/ap if str(ap).startswith('content/') else C/ap
    assert sha(ap)==report['assignment_sha256']
    job=load(ap)
    assert report['job_id']==job['job_id']
    assert report['reviewer_identity']==job['worker_identity']
    assert report['reviewer_model']==job['model']
    assert report['reasoning_effort']==job['reasoning_effort']
    sys.path.insert(0,str(R/'tools'))
    import production_queue
    production_queue.verify_hashes(C,job['input_hashes'])
    current={a['id']:a for p in job['source_hashes'] for a in rows(C/p)}
    decisions=report['assets']
    assert {d['asset_id'] for d in decisions}==set(current)
    accepted=[]
    for d in decisions:
        asset=current[d['asset_id']]
        assert d['revision']==asset['revision']
        assert d['input_content_sha256']==production_queue.content_hash(asset)
        assert d['decision'] in ('accepted_draft','changes_required','quarantined')
        if d['decision']=='accepted_draft':
            assert not any(f['severity'] in ('blocking','major') for f in d.get('findings',[]))
            accepted.append({'asset_id':asset['id'],'revision':asset['revision'],'content_sha256':production_queue.content_hash(asset)})
    event(job['job_id'],'accepted_draft' if len(accepted)==len(current) else 'repair',
          lease_state='released',review_path=cr(report_path),review_sha256=sha(report_path),
          reviewer_identity=report['reviewer_identity'],accepted_revisions=accepted,
          source_hashes=job['source_hashes'],human_approved=False)
    indexpath=V/'review-index.json'
    index=load(indexpath) if indexpath.exists() else {'version':1,'reports':[]}
    receipt={'path':'content/'+cr(report_path),'sha256':sha(report_path)}
    if receipt not in index['reports']:
        assert not any(x['path']==receipt['path'] for x in index['reports'])
        index['reports'].append(receipt);save(indexpath,index)
    return {'reviewed':len(current),'accepted':len(accepted),'changes_required':len(current)-len(accepted)}

def reveal_review(jid, actual_answer_sha256):
    """Reveal only after a real worker's saved blind answers are hash-bound."""
    d=B/jid;trusted=load(V/'trusted'/(jid+'.json'));answers=d/'answers_A.json'
    assert sha(d/'assignment.json')==trusted['assignment_sha256']
    assert sha(answers)==actual_answer_sha256
    save(V/'trusted'/(jid+'-phase-a.json'),{'assignment_sha256':trusted['assignment_sha256'],'answers_path':cr(answers),'answers_sha256':actual_answer_sha256,'preserved_before_reveal_at':now()})
    r=subprocess.run([sys.executable,str(R/'production/parallel/production_packets.py'),'--root',str(C),'--write','reveal',cr(d/'assignment.json'),trusted['assignment_sha256'],'--answers-sha256',actual_answer_sha256],capture_output=True,text=True)
    assert r.returncode==0,r.stderr
    event(jid,'independent_review',lease_state='phase_B_prepared',phase_A_sha256=actual_answer_sha256)
    return {n:sha(d/n) for n in ['phase-B-assignment.json','phase-B-inputs.json','keys_B.json']}
