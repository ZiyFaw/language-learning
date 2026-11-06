"""Restore exact safe checkpoint inputs without overwriting an existing artifact."""
import sys,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=R.parents[5]
manifest=json.loads((ROOT/sys.argv[1]).read_text())
items=manifest['inputs'] if 'inputs' in manifest else manifest['files']
for item in items:
 source=(ROOT/(item['checkpoint_path'] if 'checkpoint_path' in item else item['preserved_path'])).resolve();dest=(ROOT/item['original_path']).resolve()
 if not source.is_relative_to(R) or not dest.is_relative_to(R):raise ValueError('Outside owned run')
 data=source.read_bytes()
 if hashlib.sha256(data).hexdigest()!=item['sha256']:raise ValueError('Checkpoint input hash mismatch')
 if dest.exists():
  if dest.read_bytes()!=data:raise ValueError('Existing artifact differs: '+str(dest))
  continue
 dest.parent.mkdir(parents=True,exist_ok=True)
 with dest.open('xb') as stream:stream.write(data)
print('Exact safe inputs restored or already present; no ownership or worker lease changed.')
