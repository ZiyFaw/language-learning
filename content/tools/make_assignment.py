"""Emit bounded source-frozen author assignment; refuses unresolved lexical targets."""
import argparse,json
from pathlib import Path
r=Path(__file__).resolve().parents[1];p=argparse.ArgumentParser();p.add_argument('--entry-ids',nargs='+',required=True);p.add_argument('--batch-id',required=True);p.add_argument('--role',choices=['reading','listening','productive'],required=True);a=p.parse_args()
def rows(n):return [json.loads(l) for l in (r/'data'/n).read_text().splitlines()]
lex={x['id']:x for x in rows('lexicon.jsonl')};senses=rows('senses.jsonl');patterns=rows('patterns.jsonl');chosen=[]
for eid in a.entry_ids:
 if eid not in lex:raise SystemExit('Unknown entry '+eid)
 ss=[s for s in senses if s['entry_id']==eid and s['curriculum_status']=='taught_draft']
 if not ss:raise SystemExit('Freeze source-backed sense inventory before authoring '+eid)
 chosen.append({'entry_id':eid,'sense_ids':[s['id'] for s in ss],'pattern_ids':[x['id'] for x in patterns if x['sense_id'] in {s['id'] for s in ss}],'receptive_quota_each':max(12,5*len(ss)),'each_sense':{'reading':5,'listening':5,'speaking':3,'writing':3,'introduction':1}})
print(json.dumps({'batch_id':a.batch_id,'role':a.role,'dataset_version':'zh-Hans-en-3000-0.1.0','approved_sources':'manifests/sources.json','schema':'schemas/asset.schema.json','contract':'schemas/contract.md','targets':chosen,'owned_paths':['batches/'+a.batch_id+'/'],'foundation':'manifests/foundation.json','validation':['python tools/annotate.py --batch batches/'+a.batch_id,'python tools/validate.py --batch batches/'+a.batch_id],'exclusions':['No source/schema/ID/rank changes','No audio','No human approval or self-approved model review','No held-out evaluation data','No app-owned scoring/termination changes'],'handoff':['assets.jsonl','authorship checks','coverage','specific unresolved issues']},ensure_ascii=False,indent=2))
