import json,sys,hashlib
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41');sys.path.insert(0,str(ROOT/'content/production/starter'));import starter
base=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2';pkt=json.loads((base/'packets/AUTH-626-626-v2.json').read_text());row=pkt['items'][0];own=ROOT/pkt['owned_path']
obj=json.loads((ROOT/row['objective_path']).read_text());sem_path=ROOT/row['semantic_output'];sem=json.loads(sem_path.read_text())
bundle=starter.assemble(obj,row['job'],sem);errors=starter.validate_bundle(bundle)
assert not errors,errors
out=own/'dry-run-bundle-final.json'
assert not out.exists(),'refuse overwrite sealed bundle'
out.write_text(json.dumps(bundle,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
print(json.dumps({'mechanical_errors':errors,'assets':len(bundle['assets']),'source_sha256':hashlib.sha256(sem_path.read_bytes()).hexdigest(),'bundle_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'han':{a['type']:a['difficulty']['han_characters'] for a in bundle['assets']},'field_counts':{a['type']:len(a['field_annotations']) for a in bundle['assets']}},ensure_ascii=False))
