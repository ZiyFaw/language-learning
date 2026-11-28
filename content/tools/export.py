"""Create review package; --publication deliberately refuses incomplete/unapproved drafts."""
import argparse,hashlib,json,tarfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--publication',action='store_true');p.add_argument('--output',default='artifacts/review-package.tar.gz');a=p.parse_args()
root=Path(__file__).resolve().parents[1]
if a.publication:raise SystemExit('Publication disabled: corpus incomplete, no human approval, no audio validation.')
out=root/a.output;out.parent.mkdir(parents=True,exist_ok=True)
files=[f for f in root.rglob('*') if f.is_file() and not any(x in f.parts for x in ('.git','__pycache__','snapshots','artifacts'))]
with tarfile.open(out,'w:gz') as tf:
 for f in sorted(files):tf.add(f,arcname='content/'+str(f.relative_to(root)))
print(json.dumps({'path':str(out.relative_to(root)),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'files':len(files),'publication':'draft review package only'}))
