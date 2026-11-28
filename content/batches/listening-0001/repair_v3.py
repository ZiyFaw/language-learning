"""Focused REVIEW-LISTEN-003 questions; preserves existing annotated text and other records."""
import hashlib,json,random
from pathlib import Path
P=Path(__file__).parent
f=P/'assets.jsonl';raw=f.read_bytes();assets=[json.loads(l) for l in raw.decode().splitlines()]
ids={'a-000002-listening-002','a-000002-listening-008','a-000002-listening-012'}
selected=[a for a in assets if a['id'] in ids]
if all(a['revision']==3 for a in selected):raise SystemExit('Revision3 already applied; no change.')
assert len(selected)==3 and all(a['revision']==2 for a in selected)
history=P/'history/assets.repaired-three.v2.jsonl'
if not history.exists():history.write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in selected))
config={
'a-000002-listening-002':{
'prompt':{'en':'Which cup belongs to Ahua?','zh':'哪个杯子是阿华的？'},
'quote':'你的杯子在左边，我的在右边。',
'explanation':{'en':'Amin addresses Ahua: 你的 identifies Ahua’s cup on the left, while 我的 identifies Amin’s cup on the right.','zh':'阿敏对阿华说话，“你的”指阿华左边的杯子，“我的”指阿敏右边的杯子。'}},
'a-000002-listening-008':{
'prompt':{'en':'Which charger belongs to Aling?','zh':'哪个充电器是阿玲的？'},
'quote':'白的是你的，黑的是我的。',
'explanation':{'en':'Asong addresses Aling: 你的 identifies Aling as the owner of the white charger, while 我的 identifies Asong as the owner of the black one.','zh':'阿松对阿玲说话，“你的”表示白色充电器是阿玲的，“我的”表示黑色的是阿松的。'}},
'a-000002-listening-012':{
'prompt':{'en':'Which lamp does Xiaolan assign to Xiaocheng?','zh':'小蓝安排小程用哪盏灯？'},
'quote':'你用右边那盏，我用左边这盏。',
'explanation':{'en':'Xiaolan addresses Xiaocheng: 你 assigns the right lamp to Xiaocheng; 我 keeps the left lamp for Xiaolan.','zh':'小蓝对小程说话，“你”让小程用右灯，“我”表示小蓝自己用左灯。'}}}
for a in selected:
 c=config[a['id']];q=next(q for q in a['payload']['questions'] if q['target_dependent'])
 q['prompt']=c['prompt'];q['explanation']=c['explanation'];q['evidence_quote']=c['quote']
 if a['id'].endswith('008'):
  next(o for o in q['options'] if o['text']['en']=='Both at once')['text']={'en':'Both chargers','zh':'两个充电器'}
 if a['id'].endswith('012'):
  d={'Only the right lamp':{'en':'The right lamp','zh':'右边的灯'},'Only the left lamp':{'en':'The left lamp','zh':'左边的灯'},'Both lamps':{'en':'Both lamps','zh':'两盏灯'}}
  for o in q['options']:o['text']=d[o['text']['en']]
 correct=next(o['text'] for o in q['options'] if o['id']==q['answer']);vals=[o['text'] for o in q['options']]
 digest=hashlib.sha256((a['id']+'@3/'+q['id']+'/'+q['prompt']['en']).encode()).hexdigest();random.Random(int(digest,16)).shuffle(vals)
 q['options']=[{'id':'ABC'[i],'text':v} for i,v in enumerate(vals)];q['answer']='ABC'[vals.index(correct)]
 q['option_order_transform']={'version':'sha256-seeded-python-random-shuffle-v1','seed_sha256':digest,'scope':'this question revision3; no fixed answer-position cycle'}
 start=a['text'].index(c['quote']);end=start+len(c['quote']);q['evidence_span']={'start':len(a['text'][:start].encode('utf-16-le'))//2,'end':len(a['text'][:end].encode('utf-16-le'))//2}
 a['revision']=3;a['lineage']['supersedes']=a['id']+'@2';a['lineage']['revision_reason']='REVIEW-LISTEN-003: remove non-target answer cues from ownership/assigned-use question'
 a['status'].update(mechanical='pending',model_review='pending',human_review='pending',publication='draft')
f.write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in assets))
report={'revision':3,'changed_asset_ids':sorted(ids),'preserved_v2_path':str(history.relative_to(P)),'preserved_v2_sha256':hashlib.sha256(history.read_bytes()).hexdigest(),'unchanged_other_records':45,'text_unchanged':True,'target_questions_changed':3,'evidence_utf16_recomputed':True,'independent_recheck':'pending','human_review':'pending'}
(P/'repair-v3-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report))
