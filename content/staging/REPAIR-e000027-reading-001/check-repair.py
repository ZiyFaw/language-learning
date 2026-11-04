import hashlib,json,re
from pathlib import Path
ROOT=Path.cwd();OUT=ROOT/'staging/REPAIR-e000027-reading-001'
job=json.loads((ROOT/'production/jobs/REPAIR-e000027-reading-001.json').read_text());packet=json.loads((OUT/'inputs.json').read_text())
assets=[json.loads(l) for l in (OUT/'assets.jsonl').read_text().splitlines() if l.strip()]
source={a['id']:a for a in map(json.loads,(ROOT/packet['sources'][0]).read_text().splitlines())}
def sha(data):return hashlib.sha256(data).hexdigest()
def ch(a):return sha(json.dumps({k:v for k,v in a.items() if k not in ('status','review_refs')},ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def fields(a):
 yield ('text',),a['text'];yield ('instructions','zh'),a['instructions']['zh'];yield ('payload','scenario','zh'),a['payload']['scenario']['zh']
 for i,q in enumerate(a['payload']['questions']):
  yield ('payload','questions',i,'prompt','zh'),q['prompt']['zh']
  for j,o in enumerate(q['options']):yield ('payload','questions',i,'options',j,'text','zh'),o['text']['zh']
  yield ('payload','questions',i,'explanation','zh'),q['explanation']['zh'];yield ('payload','questions',i,'evidence_quote'),q['evidence_quote']
def bilingual(x):assert set(x)=={'en','zh'} and all(isinstance(v,str) and v.strip() for v in x.values())
assert [a['id'] for a in assets]==job['allocated_asset_ids'];assert len(assets)==3
pins={name:{'expected':h,'actual':sha((ROOT/name).read_bytes())} for name,h in job['input_hashes'].items()}
assert all(v['actual']==v['expected'] for v in pins.values())
records=[]
for i,a in enumerate(assets):
 assert a['revision']==2 and a['entry_id']=='e000027' and a['sense_id']=='s000009'
 assert a['pattern_ids']==[['p000015'],['p000016'],['p000017']][i]
 assert a['content_family_id']==packet['records'][i]['content_family_id']
 assert a['lineage']['supersedes']==a['id']+'@1'
 assert a['lineage']['predecessor_content_sha256']==ch(source[a['id']])==packet['findings'][i]['input_content_sha256']
 assert a['status']=={'generation':'authored','mechanical':'pending','model_review':'pending','human_review':'pending','publication':'draft'}
 assert not set(a)&{'tokens','field_annotations','supporting_entry_ids','glossed_exceptions','difficulty','review_refs'}
 han=sum('\u3400'<=c<='\u9fff' for c in a['text']);assert 50<=han<=110
 assert a['text'].count('我们')==1
 assert ['我们上午检查打印机。','记者下午采访我们。','我们的行李在前台'][i] in a['text']
 assert not any(clue in a['text'] for clue in ['你和我','高和我','宇和林','乔和芳','至少','包括'])
 bilingual(a['instructions']);bilingual(a['payload']['scenario'])
 assert len(a['payload']['questions'])==3
 qs=[]
 for n,q in enumerate(a['payload']['questions'],1):
  assert q['id']==f'q{n}';bilingual(q['prompt']);bilingual(q['explanation'])
  assert [o['id'] for o in q['options']]==['A','B','C'] and q['answer'] in 'ABC'
  for o in q['options']:bilingual(o['text'])
  assert a['text'].count(q['evidence_quote'])==1
  assert 'evidence_span' not in q
  assert q['target_dependent']==(n==1)
  qs.append({'id':q['id'],'answer':q['answer'],'unique_exact_quote':True})
 f=dict(fields(a));positions={};count=0
 for o in a['annotation_overrides']:
  assert set(o)=={'field_path','surface','occurrence','pieces','reason','review_reference'}
  path=tuple(o['field_path']);assert path in f and ''.join(o['pieces'])==o['surface']
  start=-1
  for _ in range(o['occurrence']):start=f[path].find(o['surface'],start+1);assert start>=0
  end=start+len(o['surface']);assert not any(start<e and b<end for b,e in positions.setdefault(path,[]))
  positions[path].append((start,end));count+=1
 for g in a['payload']['author_support_glosses']:
  assert set(g)=={'surface','gloss'} and g['surface'] and g['gloss']
  assert any(g['surface'] in v for v in f.values());assert g['surface'] not in ('我们','我们的')
 for n in a['payload']['named_entities']:assert any(n['surface'] in v for v in f.values())
 records.append({'asset_id':a['id'],'revision':2,'semantic_content_sha256':ch(a),'predecessor_content_sha256':ch(source[a['id']]),'han_characters':han,'questions':qs,'field_scoped_boundary_decisions':count,'derived_annotations_absent':True,'status_pending_preserved':True})
all_findings=[f['id'] for a in packet['findings'] for f in a['findings']]
assert all_findings==['R001-1','R001-2','R002-1','R002-2','R002-3','R002-4','R002-5','R003-1','R003-2','R003-3']
repairs={
 'R001-1':'Removed sole named duty pair and its role contrast. q1 tests Mei with at least one other / Mei alone / a group excluding Mei; the checking sentence is the only actor evidence.',
 'R001-2':'Removed both headless 的...是 explanations. New explanation has two simple clauses and no headless nominalization.',
 'R002-1':'Removed 你和我 group cue. Interviewees are not assigned another shared role; q1 tests writer-inclusive plurality, singularity and exclusion in the direct-object construction.',
 'R002-2':'q2 English now asks where Chen handles registration. 登记 local gloss leaves the object unspecified.',
 'R002-3':'Replaced 放在公告栏 with 照片贴在公告栏上; question, explanation, quote and local support agree.',
 'R002-4':'Removed 对林说 from explanation. New two-clause explanation needs no 对 speech-addressee construction.',
 'R002-5':'Replaced seeds/bag with schedule/map distractors. Passage places both plausible display items on the table, distinguishing them from noticeboard photos.',
 'R003-1':'Removed 你和我 shared-floor pair. q1 tests Qiao plus at least one other / Qiao alone / a group excluding Qiao. Explicit 我们 + 的 + 行李 retained.',
 'R003-2':'Removed both 没有 distractors. Replacements describe a noisy third-floor room and small second-floor room; local adjective, degree and floor support is explicit.',
 'R003-3':'老板准备给客人换房间 explicitly marks guests as beneficiaries. q2, explanation and quote align; 给 beneficiary scaffold and gloss included.'
}
report={'job_id':job['job_id'],'check_scope':'Author local development checks, not independent review or acceptance. No annotate.py or validate.py CLI was run.','command':'python staging/REPAIR-e000027-reading-001/check-repair.py','result':'passed','mechanical_assertions':['exact allocated IDs and three records/nine questions','revision 2 and exact predecessor hashes verified against immutable original source','all pinned input hashes unchanged','all bilingual question/option/explanation structures and A/B/C keys valid','all nine quotations unique exact substrings; no derived spans retained','all passages 50–110 Han characters and frozen patterns realized','target atomic boundary declarations and every override field/occurrence/piece/nonoverlap checked','every provided contextual gloss/name appears in a Chinese field; no target gloss provided','annotation and review status remain pending'], 'input_pins':pins,'assets':records,'findings_addressed':[{'finding_id':k,'repair':repairs[k],'independent_recheck':'pending'} for k in all_findings], 'author_counterfactual_analysis':[
 {'asset_id':a['id'],'masked_passage':a['text'].replace('我们','□□'),'conclusion':'Without the masked pronoun, the text identifies the writer but supplies neither the actor/interviewee/owner group nor its size. The three q1 alternatives remain compatible with non-target scene facts.','singular_substitution':a['text'].replace('我们','我'),'third_person_substitution':a['text'].replace('我们','他们'),'expected_q1_singular_answer':['A','A','C'][i],'expected_q1_third_person_answer':['C','B','A'][i],'limitation':'Author analysis only; root must obtain an independent blind/masking recheck.'} for i,a in enumerate(assets)],'pending':['coordinator annotation, contextual token-binding review and validator run','same independent reviewer recheck after key-free answer commitment; no fresh-gold or approval claim','human review remains pending']}
(OUT/'repair-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
handoff={'job_id':job['job_id'],'worker_identity':job['worker_identity'],'produced_ids':[a['id'] for a in assets],'revision':2,'semantic_assets':'staging/REPAIR-e000027-reading-001/assets.jsonl','checks':'staging/REPAIR-e000027-reading-001/repair-checks.json','checks_command':report['command'],'checks_result':'passed; author-local scope only','output_sha256':{str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in [OUT/'assets.jsonl',OUT/'repair-checks.json',OUT/'author-repair.py',OUT/'check-repair.py']},'predecessors':[{k:r[k] for k in ('asset_id','predecessor_content_sha256')} for r in records],'families':[{'asset_id':a['id'],'family_id':a['content_family_id'],'description':a['payload']['family_description']} for a in assets],'annotation_contract':'Root assembles assets.jsonl. annotation_overrides supply field-scoped literal splits, including atomic 我们; explicit 我们+的; floor/localizer boundaries; reception/replacement room; group quantity/negation; beneficiary 给. No token annotations, evidence spans or derived measurements supplied. Asset-local glosses are editorial supports; no historical global cache used. All support displays must preserve target-gloss withholding before q1 and hide keys/explanations/evidence until after answering.','source_immutability':'All envelope input pins checked against original bytes. Original AUTH assets, frozen packet, review feedback, repair inputs and job envelope unchanged.','unresolved_issues':[],'next_step':'Root: annotate and inspect contextual bindings/evidence, run mechanical validation, then send regenerated revision-2 key-free projection to the same independent reviewer for blind answer commitment and target-masking/counterfactual check; reveal keys only afterward. Human review remains pending.','approval_claims':False}
(OUT/'handoff.json').write_text(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'result':'passed','ids':[a['id'] for a in assets],'han_characters':[r['han_characters'] for r in records],'findings':len(all_findings),'assets_sha256':sha((OUT/'assets.jsonl').read_bytes()),'checks_sha256':sha((OUT/'repair-checks.json').read_bytes()),'handoff_sha256':sha((OUT/'handoff.json').read_bytes())},indent=2))
