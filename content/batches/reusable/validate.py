import json
from pathlib import Path
root=Path(__file__).parent
p=json.loads((root/'reusable.json').read_text())
expected={'free_conversation_topics':12,'feedback_templates':8,'correction_guides':4,'rubric_examples':9}
ids=[]
checks=[]
for group,n in expected.items():
 assert len(p[group])==n,(group,len(p[group]))
 for x in p[group]:
  ids.append(x['id'])
  assert x['status']['human_review']=='pending'
  assert x['status']['publication']=='draft'
  assert x['dataset_version']==p['dataset_version']
 checks.append({'check':group+'_quantity','passed':True,'count':n})
assert len(ids)==len(set(ids))
def bilingual(x):
 assert set(x)=={'en','zh'}
 assert all(isinstance(v,str) and v.strip() for v in x.values())
for x in p['free_conversation_topics']:
 for f in ['title','opening','instructions','closing']:bilingual(x[f])
 assert len(x['followups'])>=3
 for q in x['followups']:bilingual(q)
 assert x['recent_learning_binding']['input']=='recent_sense_ids'
for x in p['feedback_templates']:bilingual(x['template'])
for x in p['correction_guides']:
 bilingual(x['title']);bilingual(x['learner_message'])
pairs=set()
for x in p['rubric_examples']:
 bilingual(x['task'])
 pairs.add((x['proposed_scores']['content'],x['proposed_scores']['usage']))
 assert x['split']=='development_not_held_out'
 for f in ['content_evidence','usage_evidence']:
  ev=x[f]
  if ev:
   b=x['response'].encode('utf-16-le')
   assert b[ev['start_utf16']*2:ev['end_utf16']*2].decode('utf-16-le')==ev['quote']
assert pairs=={(c,u) for c in range(3) for u in range(3)}
checks.extend([{'check':n,'passed':True} for n in ['unique_ids','bilingual_field_presence','draft_and_pending_human_status','UTF16_evidence_spans','nine_score_pairs','development_split_only']])
report={'batch_id':'REUSE-001','result':'passed_mechanical_only','checks':checks,'linguistic_review':'pending','human_approval':'not_obtained'}
(root/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
