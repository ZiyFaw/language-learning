"""One-shot replayable coordinator application of explicit scoped author proposals."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
d=ROOT/'staging/REPAIR-e000012-listening-010';p=d/'assets.jsonl';backup=d/'pre-scoped-gloss-assembly.jsonl'
if backup.exists():raise SystemExit('Already applied; do not overwrite reviewed revisions')
before=p.read_bytes();assets=[json.loads(l) for l in before.decode().splitlines()];props=json.loads((d/'repair-checks.json').read_text())['field_scoped_gloss_proposals'];receipts=[]
for prop in props:
 a=next(a for a in assets if a['id']==prop['asset_id']);path=prop['field_path']
 if path[:2]==['payload','turns']:
  assert a['text']=='\n'.join(t['text'] for t in a['payload']['turns'])
  receipts.append({'proposal':prop,'applied':'Canonical-text annotation is the representation of joined turns; no duplicate field annotation claimed'});continue
 f=a if path==['text'] else next(f for f in a['field_annotations'] if f['path']==path)
 matches=[t for t in f['tokens'] if t['surface']==prop['surface']];assert len(matches)==1 and prop['occurrence']==1,(prop,matches)
 t=matches[0];old=t.get('gloss');t['gloss']=prop['proposed_gloss'];t['contextual_gloss_reference']='staging/REPAIR-e000012-listening-010/repair-checks.json#field_scoped_gloss_proposals';t['annotation_status']='editorial_selection_requires_independent_review'
 es=[e for e in f['glossed_exceptions'] if e['surface']==prop['surface']]
 for e in es:e.update(gloss=prop['proposed_gloss'],reason='Exact field-local author decision, assembled by coordinator before independent recheck',review='pending',claim_type='editorial_gloss',source_evidence=[])
 if not t.get('entry_id'):assert len(es)==1
 receipts.append({'asset_id':a['id'],'field_path':path,'surface':prop['surface'],'before_gloss':old,'after_gloss':t['gloss'],'token_entry_id_preserved':t.get('entry_id'),'approval_created':False})
backup.write_bytes(before);p.write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in assets));(d/'scoped-gloss-assembly.json').write_text(json.dumps({'input_sha256':hashlib.sha256(before).hexdigest(),'output_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'receipts':receipts,'do_not_reannotate_after_review':'Regeneration would require reapplying this explicit field-local recipe and independent recheck'},ensure_ascii=False,indent=2)+'\n')
print('Applied',len(receipts),'scoped proposal dispositions; approval still pending')
