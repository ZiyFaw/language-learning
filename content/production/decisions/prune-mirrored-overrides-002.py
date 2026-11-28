"""Remove only proved duplicated transcript/evidence or English metadata overrides."""
import copy,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools'));from field_coverage import discover_fields
for job in ['AUTH-e000027-listening-001','REPAIR-e000027-reading-001']:
 d=ROOT/'staging'/job;p=d/'assets.jsonl';before=p.read_bytes();backup=d/'pre-override-projection.jsonl'
 if backup.exists():raise SystemExit('Projection already applied; do not overwrite')
 assets=list(map(json.loads,before.decode().splitlines()));changes=[]
 for a in assets:
  valid={tuple(path) for path,text in discover_fields(a)}|{('text',)};keep=[];canonical=[o for o in a.get('annotation_overrides',[]) if o['field_path']==['text']]
  for o in a.get('annotation_overrides',[]):
   path=o['field_path']
   if tuple(path) in valid:keep.append(o);continue
   value=a
   for part in path:value=value[part]
   assert isinstance(value,str) and o['surface'] in value
   if path[-1]=='evidence_quote' or path[:2]==['payload','turns']:
    assert value in a['text']
    if path[:2]==['payload','turns']:assert a['text']=='\n'.join(t['text'] for t in a['payload']['turns'])
    assert any(c['surface']==o['surface'] and c['pieces']==o['pieces'] for c in canonical),(a['id'],o)
    reason='Exact quoted/turn text is represented by canonical-text annotation; same split is already declared there'
   elif path[:2] in [['payload','pronunciation_notes'],['payload','authoring_provenance'],['payload','grammar_exceptions']]:
    assert sum('a'<=c.lower()<='z' for c in value)>15,(path,value)
    reason='English metalinguistic/provenance field with cited target form; not a discovered Chinese learner field'
   else:raise ValueError(('Unclassified unsupported field',path))
   changes.append({'asset_id':a['id'],'removed_override':o,'reason':reason})
  a['annotation_overrides']=keep
 backup.write_bytes(before);p.write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in assets));(d/'override-projection.json').write_text(json.dumps({'input_sha256':hashlib.sha256(before).hexdigest(),'output_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'changes':changes,'semantic_prose_changed':False,'approval_created':False},ensure_ascii=False,indent=2)+'\n');print(job,len(changes),'proved redundant/nonlearner overrides removed')
