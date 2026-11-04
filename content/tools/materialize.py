"""After clone: reconstruct large JSONL/report files from committed exact text shards."""
import hashlib,json,base64
from pathlib import Path
r=Path(__file__).resolve().parents[1]
p=r/'materialization.json'
if not p.exists():raise SystemExit('Already in authoring layout; no sharded files to materialize.')
for x in json.loads(p.read_text()):
 b=b''.join((r/s).read_bytes() for s in x['parts'])
 if hashlib.sha256(b).hexdigest()!=x['sha256']:raise SystemExit('Checksum mismatch: '+x['path'])
 out=r/x['path']
 if out.exists() and out.read_bytes()!=b:raise SystemExit('Refusing to overwrite changed file: '+x['path'])
 out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b)
print('All committed shards materialized and checksums verified.')

binary=r/'binary-materialization.json'
if binary.exists():
 for x in json.loads(binary.read_text()):
  b=base64.b64decode(''.join((r/s).read_text() for s in x['parts']),validate=True)
  if hashlib.sha256(b).hexdigest()!=x['sha256']:raise SystemExit('Binary checksum mismatch: '+x['path'])
  out=r/x['path']
  if out.exists() and out.read_bytes()!=b:raise SystemExit('Refusing to overwrite changed binary: '+x['path'])
  out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b)
 print('Permitted source snapshot restored and checksum verified.')
