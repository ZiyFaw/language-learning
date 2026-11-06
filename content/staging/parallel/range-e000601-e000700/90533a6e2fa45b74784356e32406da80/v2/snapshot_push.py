"""Freeze only stable owned files; emit deduplicated Git-blob upload plan."""
import json,sys,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=R.parents[5]
def blob_sha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
 number=int(sys.argv[1]);dest=Path(f'/tmp/starter-v2-push-{number:03}');dest.mkdir(exist_ok=False)
 prior=Path(f'/tmp/starter-v2-push-{number-1:03}')
 previous=json.loads((prior/'snapshot.json').read_text());old={x['path']:x for x in previous['files']};known=set()
 if number==2:
  for p in prior.glob('[0-9][0-9][0-9].json'):
   for e in json.loads(p.read_text()):known.add(blob_sha(e['content'].encode()))
 else:known.update(x['blob_sha'] for x in previous['files'])
 identity=Path('/tmp/starter-601-700-identity.json')
 secret=json.loads(identity.read_text())['token'].encode() if identity.exists() else None
 exclude=sys.argv[2:];files=[];changed=[];blobs={}
 for p in sorted(R.parent.rglob('*')):
  if not p.is_file() or '__pycache__' in p.parts or p.suffix=='.pyc':continue
  rel=str(p.relative_to(ROOT))
  if any(rel.startswith(x) for x in exclude):continue
  b=p.read_bytes()
  if secret and secret in b:raise ValueError('Private ownership token found in staging file: '+rel)
  sha256=hashlib.sha256(b).hexdigest();sha=blob_sha(b)
  files.append({'path':rel,'sha256':sha256,'blob_sha':sha,'size':len(b)})
  if old.get(rel,{}).get('sha256')==sha256:continue
  changed.append({'path':rel,'mode':'100644','type':'blob','sha':sha})
  if sha not in known and sha not in blobs:
   f=dest/(sha+'.txt');f.write_bytes(b);blobs[sha]={'sha':sha,'path':str(f),'bytes':len(b)}
 # Excluded active files already present remotely retain their prior snapshot evidence.
 seen={f['path'] for f in files}
 for path,f in old.items():
  if path not in seen:files.append(f)
 snapshot={'files':files,'tree_elements':changed,'upload_blobs':list(blobs.values()),'excluded_active_prefixes':exclude}
 (dest/'snapshot.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'directory':str(dest),'changed_files':len(changed),'new_unique_blobs':len(blobs),'upload_bytes':sum(b['bytes'] for b in blobs.values())}))
if __name__=='__main__':main()
