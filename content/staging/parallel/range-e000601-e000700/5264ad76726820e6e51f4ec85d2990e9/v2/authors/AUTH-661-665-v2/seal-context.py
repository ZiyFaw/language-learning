import json,hashlib,sys
from pathlib import Path
ROOT=Path('/workspace/language-learning');BASE=ROOT/'content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2';OUT=BASE/'authors/AUTH-661-665-v2';sys.path.insert(0,str(ROOT/'content/production/starter'));import starter
packet=json.load(open(BASE/'packets/AUTH-661-665-v2.json'))
hp=BASE/'handoffs/AUTH-661-665-v2.json';h=json.load(open(hp))
for item in packet['items']:
 e=item['entry_id'];old=OUT/(e+'-semantic-r2.json' if e=='e000664' else e+'-semantic.json');sem=json.load(open(old))
 def fix(txt,segs):
  pos=0
  for s in segs:
   surf=s['surface'];i=txt.index(surf,pos)
   if surf=='建议':s['gloss']='suggest' if txt[max(0,i-1):i]=='我' else 'suggestion'
   if surf=='有' and ('桌子上' in txt[:i] or '门口' in txt[:i] or '桌子旁边' in txt[:i]):s['gloss']='there is/are'
   if surf=='表示':s['gloss']='indicate'
   pos=i+len(surf)
 for a in sem.values():
  fix(a['text'],a['segments'])
  for f in a['field_segments']:
   v=a
   for key in f['path']:v=v[key]
   fix(v,f['segments'])
 path=OUT/(e+'-semantic-r3.json' if e=='e000664' else e+'-semantic-r2.json');assert not path.exists();path.write_text(json.dumps(sem,ensure_ascii=False,indent=2)+'\n');starter.assemble(item['objective'],item['job'],sem)
 sha=hashlib.sha256(path.read_bytes()).hexdigest();print(str(path.relative_to(ROOT)),sha,flush=True)
 row=next(r for r in h['selected_outputs'] if r['entry_id']==e);h['failed_drafts'].append({'path':row['semantic_path'],'reason':'Consumed mechanically passing draft superseded by contextual support annotation correction: 建议 noun in task versus verb in 我建议; existential 有 and explanatory 表示 glosses.'});row['semantic_path']=str(path.relative_to(ROOT));row['sha256']=sha
h['supersedes_handoff']=str(hp.relative_to(ROOT));newhp=BASE/'handoffs/AUTH-661-665-v2-contextual.json';assert not newhp.exists();newhp.write_text(json.dumps(h,ensure_ascii=False,indent=2)+'\n');print('HANDOFF',str(newhp.relative_to(ROOT)),hashlib.sha256(newhp.read_bytes()).hexdigest())
