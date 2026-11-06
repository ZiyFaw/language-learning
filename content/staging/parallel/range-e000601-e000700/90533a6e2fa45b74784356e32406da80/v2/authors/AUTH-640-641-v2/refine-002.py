from pathlib import Path
import sys,json
R=Path('/workspace/mandarin-starter-v2-d9ee1b41');sys.path.insert(0,str(R/'content/production/starter'));import starter
O=R/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/authors/AUTH-640-641-v2'
for eid in ['e000640','e000641']:
 s=json.loads((O/(eid+'-semantic-001.json')).read_bytes())
 for kind,item in s.items():
  lists=[(None,item['segments'])]+[(f['path'],f['segments']) for f in item['field_segments']]
  for path,segs in lists:
   for seg in segs:
    surf=seg['surface']
    if surf=='看':seg['gloss']='read'
    elif surf=='作者':seg['gloss']='contributor'
    elif surf=='职责':seg['gloss']='role'
    elif surf=='说明':seg['gloss']='indicates' if kind in ('listening','reading') else 'explain'
    elif surf=='出版':seg['gloss']='publication of a written article' if kind in ('listening','reading') else 'publish a written article'
  if kind=='introduction':item['grammar_prerequisites']=['g-svo','g-possessive-de'] if eid=='e000641' else ['g-svo']
 starter.save(O/(eid+'-semantic-002.json'),s)
print('saved contextual annotation refinement')
