"""Create bounded text shards for connector upload; checksum-preserving materialization."""
import hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'artifacts/repository-tree'
if OUT.exists():shutil.rmtree(OUT)
OUT.mkdir(parents=True,exist_ok=True)
manifest=[]
for f in sorted(ROOT.rglob('*')):
 if not f.is_file() or any(x in f.relative_to(ROOT).parts for x in ['.git','artifacts','snapshots','__pycache__']):continue
 rel=str(f.relative_to(ROOT));b=f.read_bytes()
 if len(b)<=100000:
  target=OUT/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
 else:
  text=b.decode();parts=[];chunk='';n=0
  for line in text.splitlines(keepends=True):
   if chunk and len((chunk+line).encode())>100000:
    name=f'_shards/{rel}/part-{n:04d}.txt';t=OUT/name;t.parent.mkdir(parents=True,exist_ok=True);t.write_text(chunk);parts.append(name);n+=1;chunk=''
   chunk+=line
  if chunk:
   name=f'_shards/{rel}/part-{n:04d}.txt';t=OUT/name;t.parent.mkdir(parents=True,exist_ok=True);t.write_text(chunk);parts.append(name)
  manifest.append({'path':rel,'parts':parts,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
(OUT/'materialization.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'files':len(list(OUT.rglob('*'))),'sharded_files':len(manifest),'root':str(OUT)}))
