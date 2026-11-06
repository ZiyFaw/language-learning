import json,sys,copy,datetime
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41');sys.path.insert(0,str(ROOT/'content/production/starter'));import starter as s
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2';OWN=BASE/'authors/AUTH-634-634-v2'
sem=s.read(OWN/'e000634-semantic.json')
def seg(surface,py,gl):return dict(surface=surface,pinyin=py,gloss=gl,entry_id=None)
new=[seg('同事','tong2 shi4','colleague'),seg('现在','xian4 zai4','now'),seg('也','ye3','also'),seg('读','du2','reads'),seg('这份记录','zhe4 fen4 ji4 lu4','this record'),seg('。',None,None)]
old='同事把记录放在桌上。';newtext='同事现在也读这份记录。'
for k in ['listening','reading']:
 it=sem[k];it['text']=it['text'].replace(old,newtext)
 at=next(i for i,x in enumerate(it['segments']) if x['surface']=='同事');it['segments']=it['segments'][:at]+copy.deepcopy(new)
 p=it['payload'];p['pinyin']=p['pinyin'].replace('tong2 shi4 ba3 ji4 lu4 fang4 zai4 zhuo1 shang4.','tong2 shi4 xian4 zai4 ye3 du2 zhe4 fen4 ji4 lu4.')
 p['translation_en']=p['translation_en'].replace('A colleague places the record on the table.','A colleague also reads this record now.')
 p['support_notes'][1]='The last sentence only says that a colleague also reads the record now. It supplies no inventory outcome. All non-target chunks have explicit contextual annotations.'
 if k=='listening':p['turns'][0]['text']=it['text']
# The photograph is explicitly depicted as containing the visible bridge.
it=sem['writing'];it['payload']['task']['zh']=it['payload']['task']['zh'].replace('照片有一座桥。','照片中有一座桥。')
for f in it['field_segments']:
 if f['path']==['payload','task','zh']:
  # Only first photograph token starts the corrected clause, just after the initial sentence.
  ss=f['segments'];idx=next(i for i,t in enumerate(ss) if t['surface']=='照片' and i>0)
  ss[idx]=seg('照片中','zhao4 pian4 zhong1','in the photograph')
# Two reference sentences, matching both task languages.
it['text']=it['text'].replace('桥，因为','桥。因为');it['payload']['reference_response']=it['text']
idx=next(i for i,t in enumerate(it['segments']) if t['surface']=='因为');it['segments'][idx-1]=seg('。',None,None)
it['payload']['reference_translation_en']='This photograph proves that there was a bridge here in the past. This is because the photograph is dated 1980 and the river mouth in the photograph is this site.'
s.save(OWN/'e000634-semantic-final.json',sem)
# Validate SAVED bytes, never the in-memory authoring objects.
pkt=s.read(BASE/'packets/AUTH-634-634-v2.json');obj=s.read(ROOT/pkt['items'][0]['objective_path']);job=pkt['items'][0]['job']
try:
 bundle=s.assemble(obj,job,s.read(OWN/'e000634-semantic-final.json'));errs=s.validate_bundle(bundle)
 s.save(OWN/'e000634-dry-bundle.json',bundle)
 result={'result':'passed' if not errs else 'failed','errors':errs,'source_path':str((OWN/'e000634-semantic-final.json').relative_to(ROOT)),'source_sha256':s.file_hash(OWN/'e000634-semantic-final.json'),'saved_bytes_reloaded':True,'han':{a['type']:a['difficulty']['han_characters'] for a in bundle['assets']},'asset_hashes':{a['id']:s.common.content_hash(a) for a in bundle['assets']}}
except Exception as exc:
 result={'result':'failed','error':str(exc),'saved_bytes_reloaded':True}
s.save(OWN/'preflight-final.json',result);print(json.dumps(result,ensure_ascii=False))
