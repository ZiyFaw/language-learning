import hashlib,json,re
from pathlib import Path
D=Path(__file__).parent
assets=[json.loads(x) for x in (D/'assets.jsonl').read_text().splitlines()]
ids=['a-000012-reading-00'+str(i) for i in range(1,4)]
assert [a['id'] for a in assets]==ids
checks=[]
def chinese_fields(x,path=()):
 if isinstance(x,dict):
  for k,v in x.items():
   if k=='zh' and isinstance(v,str):yield path+(k,),v
   elif isinstance(v,(list,dict)):yield from chinese_fields(v,path+(k,))
 elif isinstance(x,list):
  for k,v in enumerate(x):yield from chinese_fields(v,path+(k,))
def u16(s):return len(s.encode('utf-16-le'))//2
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for a in assets:
 assert a['revision']==2 and a['lineage']['supersedes']==a['id']+'@1'
 assert a['pattern_ids'] in [['p000009'],['p000009','p000010']]
 assert 50<=len(re.findall('[\u4e00-\u9fff]',a['text']))<=110
 assert a['status']==dict(generation='authored',mechanical='pending',model_review='pending',human_review='pending',publication='draft')
 assert not any(k in a for k in ['tokens','field_annotations','glossed_exceptions','difficulty'])
 qs=a['payload']['questions'];assert len(qs)==3
 qchecks=[]
 for q in qs:
  assert [o['id'] for o in q['options']]==list('ABC')
  assert q['answer'] in 'ABC' and len(q['answer'])==1
  for b in [q['prompt'],q['explanation']]+[o['text'] for o in q['options']]:assert set(b)=={'zh','en'} and all(b.values())
  quote=q['evidence_quote'];assert a['text'].count(quote)==1
  at=a['text'].index(quote)
  qchecks.append({'id':q['id'],'evidence_quote_unique_exact':True,'calculated_utf16_span':{'start':u16(a['text'][:at]),'end':u16(a['text'][:at+len(quote)])},'target_dependent':q['target_dependent']})
 assert any(q['target_dependent'] for q in qs)
 assert len(set(q['answer'] for q in qs))<3
 fields={('text',):a['text'],**dict(chinese_fields({'instructions':a['instructions'],'payload':a['payload']}))}
 spans={}
 for o in a['annotation_overrides']:
  assert set(o)=={'field_path','surface','occurrence','pieces','reason','review_reference'}
  path=tuple(o['field_path']);assert path in fields
  assert ''.join(o['pieces'])==o['surface'] and all(p and not any(c.isspace() for c in p) for p in o['pieces'])
  assert type(o['occurrence']) is int and o['occurrence']>0
  at=-1
  for _ in range(o['occurrence']):
   at=fields[path].find(o['surface'],at+1);assert at>=0
  end=at+len(o['surface'])
  assert not any(at<v and u<end for u,v in spans.get(path,[]))
  spans.setdefault(path,[]).append((at,end))
 assert all(set(g)=={'surface','gloss'} for g in a['payload']['author_support_glosses'])
 checks.append({'asset_id':a['id'],'han_characters':len(re.findall('[\u4e00-\u9fff]',a['text'])),'answer_sequence':''.join(q['answer'] for q in qs),'question_checks':qchecks,'annotation_override_shape_occurrence_nonoverlap_check':'passed','override_count':len(a['annotation_overrides']),'derived_annotation_status':'not_run; coordinator required'})
findings={
'R001-target':'Replaced object-lookup claim with occupancy-label interpretation; q2/q3 false; q1 masking analysis recorded in payload.',
'R001-coherence':'Removed inconsistent exhaustive inventory and hindsight empty-room claim; q1 explicitly concerns the arrival-time sign. Its exact quotation fully states the sign, while q2 has the whole inventory.',
'R001-someone':'Exact text and feedback 有人 paths overridden to 有 + 人; target 人 remains free noun.',
'R001-slang':'Exact revised q3 feedback path 我去 overridden to 我 + 去; no raw slang gloss/evidence retained.',
'R002-human':'Replaced human-only request action with photographing, which accepts humans, boxes, vehicles; first subject must be interpreted to choose folder category. Natural 哪个 wording and parallel plausible categories.',
'R002-arrival':'Removed 到了 entirely; no unrelated dao4 liao3 row in semantic records. Revised completed/change-of-state phrases have explicit local 了 overrides and grammar scaffolds.',
'R002-grammar':'Removed 一边…一边… distractor. Revised full-payload sequence, ordinal, aspect/directional, should-modal and explanatory forms scaffolded.',
'R003-countseg':'Revised counted phrase 六个人 has explicit 六 + 个 + 人 override in text and feedback. Family/guest count phrases are explicitly segmented at their actual field paths; no e000342 assertions supplied.',
'R003-target':'Replaced cat/bicycle category exclusions with a per-guest distribution task over six individuals, three groups, two families. No answer-specific exclusions in grammar help. q2/q3 false.',
'R003-equivalence':'Prompt now asks narrator intention 我想把照片送给谁; feedback also expresses intention. Lending distractor explicitly states 把书借给我; Chinese and English preserve direction.',
'R003-evidence':'Recipient rewritten as contiguous 把照片送给抱着猫的人; the unique exact quote contains cat-holder and recipient relation together.',
'COMMON-answer-order':'Independent revised sequences AAC, BCB, CBB each repeat a letter; no exactly-once A/B/C constraint.',
'COMMON-question-support':'Explicit question-word, basic order, instructions and full-payload contextual scaffolds supplied. No 吗 questions retained. Only existing g-svo ID referenced; other constructions explicitly scaffolded.',
'COMMON-gloss-selection':'Concise contextual author glosses supplied as editorial surface/gloss pairs. No source_evidence attached to these editorial choices; coordinator must regenerate and remove inherited dictionary source rows.'}
report={'job_id':'REPAIR-e000012-reading-001','repair_round':1,'scope':'three owned reading assets only; raw semantic records','local_mechanical_checks':'passed','checks':checks,'repair_actions':[{'finding_id':k,'action':v,'status':'revised_for_independent_recheck'} for k,v in findings.items()],'output_sha256':{'assets.jsonl':digest(D/'assets.jsonl')},'input_sha256':{'inputs.json':digest(D/'inputs.json')},'limitations':['These are repair-author checks, not independent linguistic acceptance.','Coordinator reannotation, regenerated metadata/source-evidence cleanup, canonical validation and fresh blind review remain pending.','Evidence quotes are not discovered Chinese annotation fields in the documented tool, so no invalid evidence_quote override paths are supplied; root derives exact spans.'],'unresolved_issues':[]}
(D/'repair-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
handoff={'job_id':'REPAIR-e000012-reading-001','worker':'/root/repair_e000012_reading_001','produced_ids':ids,'revision':2,'supersedes':[i+'@1' for i in ids],'files':{'assets.jsonl':digest(D/'assets.jsonl'),'repair-checks.json':digest(D/'repair-checks.json'),'build_repair.py':digest(D/'build_repair.py'),'check_repair.py':digest(D/'check_repair.py')},'scenarios':[{'asset_id':a['id'],'content_family_id':a['content_family_id'],'scenario':a['payload']['scenario']['en']} for a in assets],'checks':'python staging/REPAIR-e000012-reading-001/check_repair.py: passed; JSON, IDs/revisions/lineage, bilingual question shape, exact unique quotations, Han lengths, answer variation, override path/shape/occurrence/concatenation/nonoverlap checked locally.','unresolved_issues':[],'annotation_review':'pending; not claimed passed','next_step':'Root preserves immutable revision1, assembles revision2, reannotates using staged override-aware annotation implementation, computes exact evidence spans and supporting metadata, strips inherited dictionary source evidence from editorial support, then validates and obtains fresh key-free independent review before key reveal. Ensure contextual 访客 folder categorization and occupancy-label/count-unit masking analyses survive independent review.','authorization_scope':'Only this repair staging written. No agents, canonical tools, external writes or git used.'}
(D/'handoff.json').write_text(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'checks':'passed','assets':len(assets),'questions':sum(len(a['payload']['questions']) for a in assets),'overrides':sum(len(a['annotation_overrides']) for a in assets),'sha256':digest(D/'assets.jsonl')}))
