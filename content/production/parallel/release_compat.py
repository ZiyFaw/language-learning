"""Explicit release succession without rewriting frozen allocation evidence."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re

CONTROL = 'content/production/parallel/'


def _read(root, name):
    if not isinstance(name, str) or not name or '\\' in name:
        raise ValueError('unsafe migration path')
    p = PurePosixPath(name)
    if p.is_absolute() or any(x in ('', '.', '..') for x in name.split('/')):
        raise ValueError('unsafe migration path')
    path = root / name
    if any(p.is_symlink() for p in (path, *path.parents)) or not path.resolve().is_relative_to(root):
        raise ValueError('unsafe migration path')
    return path.read_bytes()


def _pin(root, name, expected):
    raw = _read(root, name)
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('migration input hash mismatch: ' + name)
    return raw


def controls(root, release, assignments, reservations):
    """Return authorized claim release IDs after checking exact succession pins."""
    root = Path(root).resolve()
    rid = release.get('release_id')
    if release.get('protocol_version') == '1.0.0':
        if any(d.get('release_id') != rid or d.get('protocol_version') != '1.0.0'
               for d in (assignments, reservations)):
            raise ValueError('control release/protocol mismatch')
        return {rid}
    if release.get('protocol_version') != '1.1.0':
        raise ValueError('unsupported release protocol')
    name = release.get('migration')
    pins = release.get('input_hashes', {})
    if name not in pins:
        raise ValueError('migration must be pinned by release')
    migration = json.loads(_pin(root, name, pins[name]))
    if (migration.get('version') != '1.0' or migration.get('target_release_id') != rid
            or migration.get('source_release_id') != release.get('allocation_release_id')
            or migration.get('source_release_commit') != release.get('previous_release_commit')
            or not re.fullmatch('[0-9a-f]{40}', migration.get('source_release_commit', ''))):
        raise ValueError('migration release mismatch')
    old = json.loads(_pin(root, migration['source_release_manifest'], migration['source_release_manifest_sha256']))
    old_id = migration['source_release_id']
    if old.get('release_id') != old_id or old.get('protocol_version') != '1.0.0':
        raise ValueError('historical release mismatch')
    if any(d.get('release_id') != old_id or d.get('protocol_version') != '1.0.0'
           for d in (assignments, reservations)):
        raise ValueError('historical allocation identity changed')
    aids = [a['assignment_id'] for a in assignments['assignments']]
    if migration.get('assignment_ids') != aids or len(aids) != len(set(aids)):
        raise ValueError('migration assignment scope changed')
    required = {CONTROL + 'assignments.json', CONTROL + 'reservations.json'}
    required.update(a['frozen_assignment'] for a in assignments['assignments'])
    required.update(a['input_packet'] for a in assignments['assignments'])
    preserved = migration.get('preserved_input_hashes', {})
    if set(preserved) != required:
        raise ValueError('migration preserved input inventory incomplete')
    for path, digest in preserved.items():
        if old.get('input_hashes', {}).get(path) != digest:
            raise ValueError('migration changes historical input hash: ' + path)
        _pin(root, path, digest)
    return {rid, old_id}


def load_controls(root):
    root = Path(root).resolve()
    docs = [json.loads(_read(root, CONTROL + n)) for n in ('release.json', 'assignments.json', 'reservations.json')]
    return (*docs, controls(root, *docs))


def claim_release(root, manifest):
    release, assignments, reservations, allowed = load_controls(root)
    owner = manifest['ownership']
    rid = owner.get('claim_release_id', owner['release_id'])
    if owner['release_id'] != release['release_id'] or rid not in allowed:
        raise ValueError('unauthorized claim release migration')
    if manifest['assignment_id'] not in {a['assignment_id'] for a in assignments['assignments']}:
        raise ValueError('unallocated migrated assignment')
    return rid
