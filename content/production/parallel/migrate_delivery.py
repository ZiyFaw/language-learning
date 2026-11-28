#!/usr/bin/env python3
"""Create a new, unaccepted delivery wrapper; never rewrite historical evidence.

This is a local preparation step. It cannot fabricate authorship or reviews and
does not transition ownership, accept assets, or submit the new manifest.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

import claims
import release_compat


def prepare(source, output, repo, *, ledger, claim_commit=None):
    source, output, repo = map(lambda x: Path(x).resolve(), (source, output, repo))
    if output.exists() or output.is_relative_to(source) or source.is_relative_to(output):
        raise ValueError('migration output must be new and separate from source')
    if any(p.is_symlink() for p in source.rglob('*')):
        raise ValueError('symlink in historical package')
    release, assignments, _, allowed = release_compat.load_controls(repo)
    migration = json.loads((repo / release['migration']).read_bytes())
    raw = (source / 'delivery.json').read_bytes()
    old = json.loads(raw)
    if old['ownership']['release_commit'] != migration['source_release_commit'] or old['ownership']['release_id'] != migration['source_release_id']:
        raise ValueError('historical package release does not match migration')
    assignment = next(a for a in assignments['assignments'] if a['assignment_id'] == old['assignment_id'])
    claims.validate_snapshot(ledger)
    claim = ledger['claims'].get(old['assignment_id'])
    if (not claim or claim['status'] != 'active' or claim['release_id'] not in allowed
            or claim['run_id'] != old['ownership']['run_id'] or claim['token_sha256'] != old['ownership']['token_sha256']
            or claim['entry_ids'] != sorted(assignment['entry_ids'])):
        raise ValueError('migration requires the same active owner, token and scope; no takeover')
    if claim['release_id'] != old['ownership']['release_id'] and not claim_commit:
        raise ValueError('a fresh v2 claim requires its new initial claim commit')
    for item in old['files']:
        data = release_compat._read(source / 'files', item['path'])
        if hashlib.sha256(data).hexdigest() != item['sha256']:
            raise ValueError('historical payload hash mismatch: ' + item['path'])
    # All former dependencies must still have their original bytes. Only the
    # execution release manifest moves to its explicitly pinned historical path.
    for name, digest in old['dependencies'].items():
        target = migration['source_release_manifest'] if name == release_compat.CONTROL + 'release.json' else name
        release_compat._pin(repo, target, digest)
    result = copy.deepcopy(old)
    result.update(version='1.1', asset_provenance=[], lexical_provenance=[])
    result['ownership'].update(release_id=release['release_id'], claim_release_id=claim['release_id'],
        release_commit=subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip(),
        claim_commit=claim_commit or old['ownership']['claim_commit'])
    result['dependencies'].pop(release_compat.CONTROL + 'release.json')
    result['dependencies'][migration['source_release_manifest']] = migration['source_release_manifest_sha256']
    for name in ('release.json', 'migration.json', 'delivery.py', 'delivery.schema.json', 'release_compat.py', 'production_packets.py'):
        path = release_compat.CONTROL + name
        result['dependencies'][path] = hashlib.sha256((repo / path).read_bytes()).hexdigest()
    digest = hashlib.sha256(raw).hexdigest()
    preserved = f"content/staging/parallel/{old['assignment_id']}/{old['ownership']['run_id']}/migration/{digest}/delivery-v1.json"
    if any(f['path'] == preserved for f in result['files']):
        raise ValueError('migration evidence path already exists')
    result['files'].append({'path': preserved, 'sha256': digest, 'kind': 'evidence'})
    shutil.copytree(source, output)
    p = output / 'files' / preserved
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as stream:
        stream.write(raw)
    (output / 'delivery.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    return {'output': str(output), 'previous_manifest_sha256': digest,
            'claim_unchanged': True, 'ownership_state': claim['state'],
            'next_action': 'Add truthful v1.1 provenance, rerun validation and independently review as required. Bind the new manifest hash with an owner-authorized delivered transition. No acceptance is implied.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, required=True, help='immutable materialized new release checkout')
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--remote', default='origin')
    p.add_argument('--claim-commit', help='new initial claim commit if a released run was explicitly reclaimed')
    a = p.parse_args()
    _, ledger = claims.read_snapshot(a.repo, a.remote)
    print(json.dumps(prepare(a.source, a.output, a.repo, ledger=ledger, claim_commit=a.claim_commit), indent=2))


if __name__ == '__main__':
    main()
