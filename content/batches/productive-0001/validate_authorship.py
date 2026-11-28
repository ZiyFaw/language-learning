import json
from collections import Counter
from pathlib import Path
root=Path(__file__).parent
base=root.parents[1]
a=[json.loads(l) for l in (root/'assets.jsonl').read_text().splitlines()]
senses={r['id']:r for r in [json.loads(l) for l in (base/'batches/lexical-0001/senses.jsonl').read_text().splitlines()]}
patterns={r['id']:r for r in [json.loads(l) for l in (base/'batches/lexical-0001/patterns.jsonl').read_text().splitlines()]}
assert len(a)==35 and len({x['id'] for x in a})==35
assert Counter(x['type'] for x in a)=={'introduction':5,'speaking':15,'writing':15}
for sid in senses:
 assert Counter(x['type'] for x in a if x['sense_id']==sid)=={'introduction':1,'speaking':3,'writing':3}
def bi(x): assert set(x)>={'en','zh'} and x['en'] and x['zh']
for x in a:
 assert x['entry_id']==senses[x['sense_id']]['entry_id']
 assert all(patterns[p]['sense_id']==x['sense_id'] for p in x['pattern_ids'])
 assert x['source_refs']==['cedict-20261103']
 assert x['status']['human_review']=='pending' and x['status']['publication']=='draft'
 bi(x['instructions']);p=x['payload']
 if x['type']=='introduction':
  assert p['example']['zh']==x['text'] and p['example']['pinyin'] and p['example']['en']
 elif x['type']=='speaking':
  assert len(p['opportunities'])>=3
  bi(p['opening']);bi(p['goal']);bi(p['scenario']);bi(p['avoidance_redirection'])
  for q in p['opportunities']:bi(q)
 elif x['type']=='writing':
  assert p['reference_response']==x['text'] and p['reference_visibility']=='post_submission_only'
  assert set(p['content_guidance'])==set(p['usage_guidance'])=={'0','1','2'}
  bi(p['task']);bi(p['expectations'])
report={'batch_id':'PROD-0001','check_type':'authorship_structure_and_frozen_references_only','result':'passed','assets':35,'counts':dict(Counter(x['type'] for x in a)),'sense_ids':sorted(senses),'checks':['JSON parse','35 unique IDs','1 introduction + 3 speaking + 3 writing per frozen sense','entry/sense/pattern referential integrity','source ID matches freeze','required bilingual field presence','introduction pinyin and translation presence','three speaking opportunities','writing two-axis rubric labels and hidden reference','draft and human-pending statuses'],'not_established':['Full schema before coordinator adds token/difficulty metadata','Tokenization, sense disambiguation, offsets and support coverage','Exhaustive grammar coverage','Natural Mandarin or bilingual semantic equivalence','Qualified human editorial approval']}
(root/'authorship-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False))
