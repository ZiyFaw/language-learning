"""Refresh existing committed text shards from canonical working files, explicitly."""
import argparse
import hashlib
import json
from pathlib import Path

def refresh(root, write=False):
    root = root.resolve()
    manifest_path = root / 'materialization.json'
    records = json.loads(manifest_path.read_text())
    changed = []
    for record in records:
        path = root / record['path']
        if not path.resolve().is_relative_to(root):
            raise ValueError('Manifest path escapes content root')
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if digest == record['sha256']:
            continue
        changed.append(record['path'])
        if not write:
            continue
        chunks, pending = [], b''
        for line in data.decode('utf-8').splitlines(keepends=True):
            encoded = line.encode('utf-8')
            if pending and len(pending) + len(encoded) > 100000:
                chunks.append(pending)
                pending = b''
            pending += encoded
        if pending:
            chunks.append(pending)
        parts = []
        for i, chunk in enumerate(chunks):
            name = f"_shards/{record['path']}/part-{i:04d}.txt"
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(chunk)
            parts.append(name)
        for old in set(record['parts']) - set(parts):
            old_path = (root / old).resolve()
            if not old.startswith('_shards/') or not old_path.is_relative_to(root / '_shards'):
                raise ValueError('Unsafe old shard path')
            old_path.unlink()
        record.update(parts=parts, sha256=digest, bytes=len(data))
        assert b''.join((root / p).read_bytes() for p in parts) == data
    if write:
        manifest_path.write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n')
    return changed

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    print(json.dumps({'changed_paths': refresh(Path(__file__).resolve().parents[1], args.write), 'written': args.write}))
