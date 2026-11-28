"""Merge frozen researched records while preserving global IDs/ranks/source versions."""
import json,shutil
from pathlib import Path
r=Path(__file__).resolve().parents[1]
def rows(p):return [json.loads(l) for l in p.read_text().splitlines()]
def write(p,rs):p.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rs))
lex=rows(r/'data/lexicon.jsonl');batch={x['id']:x for x in rows(r/'batches/lexical-0001/lexicon.jsonl')}
for i,x in enumerate(lex):
 if x['id'] in batch:
  m=batch[x['id']];m['frequency']=x['frequency'];m['teaching_order_rank']=x['frequency']['teaching_order_rank'];m['frequency_status']='pinned';m['lexical_candidates']=x['lexical_candidates'];m['source_refs']=['wordfreq-3.1.1','cedict-20261103']
  for h in m.get('hsk_mappings',[]):h['framework_id']={'2010-six-level-syllabus':'hsk-2010-six-level','GF0025-2021':'gf0025-2021-proficiency-standard'}[h['edition']]
  m['hsk_mapping_authority']='data/hsk-mappings.jsonl; nested labels retained as display aliases only';lex[i]=m
write(r/'data/lexicon.jsonl',lex)
for fn in ['senses.jsonl','patterns.jsonl','pronunciations.jsonl']:shutil.copy(r/'batches/lexical-0001'/fn,r/'data'/fn)
print('Merged frozen lexical batch; frequency and stable IDs preserved.')
