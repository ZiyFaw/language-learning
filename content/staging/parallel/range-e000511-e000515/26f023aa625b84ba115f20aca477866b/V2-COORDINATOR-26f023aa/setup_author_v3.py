import argparse, datetime, hashlib, json, pathlib, sys
C = pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content')
R = pathlib.Path('/workspace/mandarin-release-v2-511/content')
B = C / 'staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b'
def read(p): return json.loads(p.read_text())
def rows(p): return [json.loads(s) for s in p.read_text().splitlines() if s.strip()]
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def rel(p): return p.relative_to(C).as_posix()
p=argparse.ArgumentParser();p.add_argument('--sense',required=True);p.add_argument('--types',nargs='+',required=True);p.add_argument('--review',default='V2-REVIEW-LEX-511-512-26f023aa');p.add_argument('--lex-job',default='LEX-511-512-26f023aa');p.add_argument('--model',default='gpt-6.1-sol');p.add_argument('--effort',default='medium');a=p.parse_args()
review_path=B/a.review/'review.json';review=read(review_path)
tables={name:rows(B/a.lex_job/name) for name in ['lexicon.jsonl','senses.jsonl','patterns.jsonl','pronunciations.jsonl']}
sense=next(x for x in tables['senses.jsonl'] if x['id']==a.sense);eid=sense['entry_id'];entry=next(x for x in tables['lexicon.jsonl'] if x['id']==eid)
decision=next(x for x in review['entry_decisions'] if x['entry_id']==eid)
assert decision['decision']=='frozen_for_draft' and a.sense in decision['frozen_sense_ids']
patterns=[x for x in tables['patterns.jsonl'] if x['sense_id']==a.sense and x['id'] in decision['ready_pattern_ids']]
pron=[x for x in tables['pronunciations.jsonl'] if a.sense in x.get('sense_ids',[])]
freeze_path=B/'frozen'/('v2-'+a.sense+'.json')
freeze={'release_commit':'ab5620589f0480211f6684fb8f068981c5f4a1d6','entry_ids':[eid],'ready_sense_ids':[a.sense],'ready_pattern_ids':[x['id'] for x in patterns],'review_report':rel(review_path),'review_sha256':h(review_path),'lexicon.jsonl':[entry],'senses.jsonl':[sense],'patterns.jsonl':patterns,'pronunciations.jsonl':pron,'scope_note':'One reviewed objective; whole-entry inventory and other objectives remain separately accounted. Exact lexical rows unchanged from reviewed outputs.'}
if freeze_path.exists(): assert read(freeze_path)==freeze
else: write(freeze_path,freeze)
reservation=next(x for x in read(R/'production/parallel/reservations.json')['reservations'] if x['assignment_id']=='range-e000511-e000515')
pool=next(x for x in reservation['entry_pools'] if x['entry_id']==eid)
index=decision['frozen_sense_ids'].index(a.sense)
alloc={}
for kind in ['listening','reading','speaking','writing','introduction']:
    count=1 if kind=='introduction' else 3
    aid=[x for x in pool['asset_ids'] if '-'+kind+'-' in x][index*count:(index+1)*count]
    fid=[x for x in pool['family_ids'] if '-'+kind+'-' in x][index*count:(index+1)*count]
    assert len(aid)==count and len(fid)==count
    alloc[kind]=[{'asset_id':x,'family_id':y} for x,y in zip(aid,fid)]
book_scenarios={
 'listening':['Library visitor protects a borrowed book while returning it in rain.','A shop assistant corrects a pickup mix-up between a book and a notebook.','At home, a reader chooses a book for a power outage because the phone battery is low.'],
 'reading':['A traveler chooses a light book for a long train journey.','A community shelf sorts donated books by topic for new readers.','A parent selects a large-print book so an older relative can read comfortably.'],
 'speaking':['Arrange books on shelves in a shared room, negotiating three placements.','At a repair counter, discuss three damaged books and what repair each needs.','Plan a class reading corner by recommending three types of book for different readers.'],
 'writing':['Explain whether to keep or donate a finished book when moving house.','Recommend a book as a birthday present using the recipient’s interests.','Explain a book choice for learning a new practical skill.'],
 'introduction':['Simple ownership and everyday reading example; no practice plot or answer repeated.']}
family_path=B/'objectives'/('family-'+a.sense+'.json')
family={'sense_id':a.sense,'entry_id':eid,'initial_allocations':alloc,'scenario_plan':book_scenarios if a.sense=='s000485' else read(B/'V2-COORDINATOR-26f023aa/family-designs-remaining-v1.json')['plans'][a.sense],'related_family_edges':[],'replacement_families_allocated':[],'initial_primary_ready':False,'full_reserve_ready':False,'exposure_policy':'Introduction is exposure only. Each primary story/task needs a materially distinct family. Record translations/adaptations, never infer independence just from IDs. Check all 15 modality subsets; full receptive reserves need two additional families per modality.'}
if family_path.exists(): assert read(family_path)==family
else: write(family_path,family)
type_label='REC' if a.types==['listening','reading'] else '-'.join(x.upper()[:5] for x in a.types)
job=f'V2-AUTH-{a.sense}-{type_label}-26f023aa';d=B/job;d.mkdir(exist_ok=False)
allocated=[x for kind in a.types for x in alloc[kind]]
ids=[x['asset_id'] for x in allocated]
instructions=read(R/'production/components/receptive-directions-v1.json')
packet={'job_id':job,'objective':{'entry_id':eid,'form':entry['canonical_form'],'sense_id':a.sense,'meaning':sense['definition_en'],'patterns':[{'id':x['id'],'construction':x['construction'],'constraints':x['constraints'],'unresolved_grammar':x.get('unresolved_grammar',[])} for x in patterns]},'frozen_objective':rel(freeze_path),'family_plan':rel(family_path),'allocated_assets':allocated,'modalities':a.types,'scenario_plan':{k:family['scenario_plan'][k] for k in a.types},'directions_components':instructions if any(t in a.types for t in ['reading','listening']) else None,'required_support':'Explicit asset-local context glosses for unranked words in all Chinese learner fields; source dictionary candidates are not selected contextual meanings. Do not provide an answer-bearing gloss before assessment. Low vocabulary/grammar load; support all non-target vocabulary. HSK unresolved.','binding_scope':'Original fictional teaching material; source refs support lexical use only. One primary assessed sense per asset. No human/audio/publication claims.'}
write(d/'inputs.json',packet)
examples=[]
for kind in a.types:
    e=next((x for x in read(R/'production/parallel/release.json')['exemplars'] if x['type']==kind),None)
    if e:
        asset=next(x for x in rows(R.parent/e['path']) if x['id']==e['asset_id'])
        examples.append({k:asset[k] for k in ['id','type','text','instructions','payload','grammar_prerequisites','lineage']})
        break
write(d/'development-examples.json',examples)
pins=[freeze_path,family_path,review_path,d/'inputs.json',d/'development-examples.json',C/'schemas/contract.md',C/'schemas/asset.schema.json',C/'production/author-policy-0.4.md',C/'manifests/foundation.json',C/'manifests/sources.json',C/'tools/validate.py',C/'production/components/receptive-directions-v1.json',B/'V2-COORDINATOR-26f023aa/family-designs-remaining-v1.json',B/'V2-ADJUDICATE-511-26f023aa/adjudication.json']
task=f'Author exactly {len(ids)} semantic assets for {a.sense} in modalities {a.types}. Use only allocated IDs/families in inputs.json and exact frozen objective. Read author-policy-0.4.md and relevant contract/schema. Output assets.jsonl and handoff.json in owned directory only. Write actual natural Simplified Mandarin and equivalent English/Chinese instructions, prompts, options/explanations; no placeholders. Supply all common semantic metadata, status pending, lineage generator actual model {a.model} and prompt_version production-envelope-0.2.0. Leave tokens, field_annotations, evidence_span, counts and duration to deterministic coordinator assembly. Provide payload.author_support_glosses for every context-specific unranked Chinese form in learner fields, names separately; do not blanket-select source candidate glosses. Preserve every frozen usage boundary and make meaning necessary to at least one question per receptive asset. Reading 50–110 Han; listening 45–90 Han, 180 Han/minute, named speakers/turns, text exact newline-joined turn text, audio not_produced, duration estimated only. Exactly 3 bilingual A/B/C questions each, unique exact evidence_quote, plausible distractors, varied keys without cyclic pattern. Canonical text and all Chinese learner fields must remain natural and segmentable. Realize only claimed pattern_ids; cover all reviewed relevant constructions across the batch where possible. Contextual 本 in counting books must not introduce a leaked target gloss; explicitly scaffold numeral-classifier grammar. Use reviewed directions from packet. Speaking requires equivalent bilingual scenario facts, three fresh open elicitation opportunities, hidden models and application-owned counts/termination. Writing requires reason and separate 0–2 content/usage dimensions, no required reason => content 0, hidden reference identical to text. Introductions explain sense, example/pinyin/translation and usage notes; exposure not mastery. Keep assigned scenarios materially distinct across modalities; deviations need explicit handoff note. Do not copy example stories, keys or phrasing. Run deterministic local semantic-structure checks only, no annotator/global validator. Do not spawn agents or edit shared/canonical files. Handoff records exact source hash, IDs, scenario summaries, actual checks, unresolved findings; do not self-review.'
env={'job_id':job,'batch_id':job,'role':'author_'+type_label.lower(),'model':a.model,'reasoning_effort':a.effort,'worker_identity':job.lower()+'-'+a.model,'dataset_version':'zh-Hans-en-3000-0.1.0','source_manifest_version':'sources-0.1.0','schema_version':'0.1.0','prompt_version':'production-envelope-0.2.0','validator_version':h(C/'tools/validate.py'),'input_hashes':{rel(x):h(x) for x in pins},'entry_ids':[eid],'sense_ids':[a.sense],'pronunciation_ids':[x['id'] for x in pron],'pattern_ids':[x['id'] for x in patterns],'allocated_asset_ids':ids,'required_outputs':{'assets.jsonl':len(ids),'handoff.json':1},'lexical_packet':rel(d/'inputs.json'),'evidence_excerpts':sense.get('source_evidence',[]),'allowed_vocabulary_reference':'manifests/foundation.json; explicit scaffolding, no inference of learner knowledge','grammar_prerequisites':sorted({g for p in patterns for g in p['grammar_prerequisites']}),'scaffold_rules':packet['required_support'],'development_examples':[rel(d/'development-examples.json')],'owned_paths':[rel(d)+'/'],'validation_commands':['python -m json.tool '+rel(d/'handoff.json')],'explicit_exclusions':['No shared tooling, source, schema, aggregate, application or canonical edits','No held-out evaluation','No audio, human/publication approval, paid API, remote writes or extra agents','Do not mutate inputs or historical files; do not allocate IDs'],'handoff_path':rel(d/'handoff.json'),'unresolved_issue_format':{'id':'job-local finding','severity':'blocking|major|minor','affected_ids':[],'evidence':'exact field/reference','next_action':'specific repair or dependency'},'task':task,'state':'authoring'}
write(d/'assignment.json',env)
sys.path.insert(0,str(C/'tools'));import production_queue as q;q.validate_envelope(env);q.verify_hashes(C,env['input_hashes'])
l=read(B/'v2-ledger.json');l['jobs'][job]={'state':'authoring','attempts':1,'repair_count':0,'assignment':rel(d/'assignment.json'),'assignment_sha256':h(d/'assignment.json'),'worker_identity':env['worker_identity'],'model':a.model,'reasoning_effort':a.effort,'started_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'allocated_asset_ids':ids,'family_ids':[x['family_id'] for x in allocated]};l['frozen_objectives']=sorted(set(l['frozen_objectives']+[rel(freeze_path)]));l['asset_ids_used']=sorted(set(l['asset_ids_used']+ids));l['family_ids_used']=sorted(set(l['family_ids_used']+[x['family_id'] for x in allocated]));write(B/'v2-ledger.json',l)
print(json.dumps({'job_id':job,'assignment':str(d/'assignment.json'),'worker_identity':env['worker_identity'],'assets':ids,'assignment_sha256':h(d/'assignment.json')}))
