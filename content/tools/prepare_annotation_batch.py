#!/usr/bin/env python3
"""Prune unused draft scaffold metadata before annotation; preserve an exact predecessor."""
import argparse,hashlib,json
from pathlib import Path
from field_coverage import discover_fields
ROOT=Path(__file__).resolve().parents[1]
def prepare(root,batch,write=False):
 root=root.resolve();directory=(root/batch).resolve()
 if not directory.is_relative_to(root/'staging'):raise ValueError('Only an explicitly selected staging directory is eligible')
 path=directory/'assets.jsonl';before=path.read_bytes();sha=hashlib.sha256(before).hexdigest();assets=[json.loads(l) for l in before.decode().splitlines() if l.strip()];removed=[]
 for asset in assets:
  if asset.get('status',{}).get('model_review')=='passed' or asset.get('status',{}).get('human_review')=='approved':raise ValueError('Reviewed/approved assets need explicit revision migration')
  texts=[asset.get('text','')]+[t for _,t in discover_fields(asset)]
  retained=[];seen={}
  for item in asset['payload'].get('author_support_glosses',[]):
   surface=item['surface']
   if not any(surface in t for t in texts):removed.append({'asset_id':asset['id'],'selection':item,'reason':'Surface absent from canonical and discovered Chinese learner fields'});continue
   if surface in seen:
    if seen[surface]!=item:raise ValueError('Conflicting repeated local gloss: '+surface)
    removed.append({'asset_id':asset['id'],'selection':item,'reason':'Byte-equivalent duplicate selection'});continue
   retained.append(item);seen[surface]=item
  asset['payload']['author_support_glosses']=retained
 after=(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in assets)).encode()
 result={'batch':batch,'input_sha256':sha,'output_sha256':hashlib.sha256(after).hexdigest(),'removed':removed,'semantic_text_unchanged':True,'mode':'write' if write else 'dry-run','approval_created':False}
 if write:
  backup=directory/f'pre-scaffold-prune-{sha[:12]}.jsonl'
  if backup.exists() and backup.read_bytes()!=before:raise ValueError('Predecessor collision')
  if not backup.exists():backup.write_bytes(before)
  path.write_bytes(after);(directory/f'scaffold-prune-{sha[:12]}.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--batch',required=True);p.add_argument('--write',action='store_true');args=p.parse_args();r=prepare(ROOT,args.batch,args.write);print(json.dumps({k:v for k,v in r.items() if k!='removed'}|{'pruned_count':len(r['removed'])}))
