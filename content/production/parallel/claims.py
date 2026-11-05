#!/usr/bin/env python3
"""Git CAS ownership ledger. No timeout conveys permission to take ownership.

All cooperating writers must use the same remote and ownership ref. A Git server
must enforce normal atomic ref updates; protect this ref from deletion, force
pushes outside this tool, and unauthorized writers. Git authenticates the shared
remote principal, not individual coordinators: recovery is a procedural trust
boundary and cannot independently enforce coordinator identity. A successful claim alone
does not validate production content or authorize publication.
"""
import argparse
import copy
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import tempfile

REF = 'refs/heads/content/parallel-ownership'
STATES = {'claimed': {'working', 'delivered'}, 'working': {'delivered'},
          'delivered': {'working', 'integrated'}, 'integrated': set()}
IDENT = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$')
HEX = re.compile(r'^[0-9a-f]{64}$')


def _id(value, label):
    if not isinstance(value, str) or not IDENT.fullmatch(value):
        raise ValueError('invalid ' + label)
    return value


def token_hash(token):
    if not isinstance(token, str) or len(token) < 32:
        raise ValueError('token must be at least 32 characters')
    return hashlib.sha256(token.encode()).hexdigest()


def new_identity():
    """Return an unpredictable run identity and independent secret token."""
    return secrets.token_hex(16), secrets.token_hex(32)


def validate_snapshot(ledger):
    if not isinstance(ledger, dict) or set(ledger) != {'version', 'claims', 'integration_lock'} or ledger['version'] != 1 or not isinstance(ledger['claims'], dict):
        raise ValueError('invalid ownership ledger')
    occupied = set()
    active_runs = set()
    for aid, claim in ledger['claims'].items():
        _id(aid, 'assignment ID')
        if not isinstance(claim, dict) or set(claim) != {'release_id', 'run_id', 'token_sha256', 'entry_ids', 'state', 'status', 'recovery_reason', 'delivery_sha256'}:
            raise ValueError('invalid claim')
        _id(claim['release_id'], 'release ID'); _id(claim['run_id'], 'run ID')
        if not isinstance(claim['token_sha256'], str) or not HEX.fullmatch(claim['token_sha256']): raise ValueError('invalid token hash')
        delivery = claim['delivery_sha256']
        if claim['state'] in ('delivered', 'integrated'):
            if not isinstance(delivery, str) or not HEX.fullmatch(delivery): raise ValueError('delivered claim lacks delivery hash')
        elif delivery is not None:
            raise ValueError('undelivered claim has delivery hash')
        entries = claim['entry_ids']
        if not isinstance(entries, list) or not entries or any(not isinstance(e, str) or not IDENT.fullmatch(e) for e in entries) or entries != sorted(set(entries)):
            raise ValueError('invalid entry IDs')
        if claim['state'] not in STATES or claim['status'] not in ('active', 'released') or not isinstance(claim['recovery_reason'], str): raise ValueError('invalid claim state')
        if claim['status'] == 'active':
            if claim['run_id'] in active_runs: raise ValueError('run already owns an assignment')
            active_runs.add(claim['run_id'])
            if len(active_runs) > 6: raise ValueError('maximum six active assignment claims')
            if occupied.intersection(entries): raise ValueError('overlapping active claims')
            occupied.update(entries)
    lock = ledger['integration_lock']
    if lock is not None:
        if not isinstance(lock, dict) or set(lock) != {'release_id', 'run_id', 'token_sha256', 'status', 'recovery_reason'}: raise ValueError('invalid integration lock')
        _id(lock['release_id'], 'release ID'); _id(lock['run_id'], 'run ID')
        if not isinstance(lock['token_sha256'], str) or not HEX.fullmatch(lock['token_sha256']): raise ValueError('invalid lock token hash')
        if lock['status'] not in ('active', 'released') or not isinstance(lock['recovery_reason'], str): raise ValueError('invalid integration lock state')
    return ledger


def verify_claim(ledger, assignment_id, release_id, run_id, token, expected_state, entry_ids, expected_delivery_sha256=None):
    """Verify active owner and scope; hash-bound deliveries may omit the secret.

    A secret-free check proves that the remote claim owner submitted this exact
    manifest hash, provided the ownership ref is trusted. It does not grant the
    caller permission to transition or release the claim.
    """
    validate_snapshot(ledger)
    claim = ledger['claims'].get(assignment_id)
    if not claim or claim['status'] != 'active' or claim['release_id'] != release_id or claim['run_id'] != run_id or claim['state'] != expected_state or claim['entry_ids'] != sorted(entry_ids):
        raise ValueError('claim owner, state, or scope mismatch')
    if expected_delivery_sha256 is not None:
        if not isinstance(expected_delivery_sha256, str) or not HEX.fullmatch(expected_delivery_sha256) or claim['delivery_sha256'] != expected_delivery_sha256:
            raise ValueError('claim delivery hash mismatch')
    if token is None:
        if expected_delivery_sha256 is None or expected_state not in ('delivered', 'integrated'):
            raise ValueError('secret-free verification requires an exact delivered manifest hash')
    elif not hmac.compare_digest(claim['token_sha256'], token_hash(token)):
        raise ValueError('claim token mismatch')
    return claim


def _git(repo, *args, input=None, env=None):
    proc = subprocess.run(['git', '-C', str(repo), *args], input=input, text=True, capture_output=True, env=env)
    if proc.returncode:
        raise RuntimeError('git command failed: ' + (proc.stderr.strip() or proc.stdout.strip()))
    return proc.stdout.strip()


def _load(tmp, remote):
    refs = _git(tmp, 'ls-remote', '--refs', remote, REF)
    if not refs:
        return None, {'version': 1, 'claims': {}, 'integration_lock': None}
    _git(tmp, 'fetch', '--no-tags', remote, REF)
    sha = _git(tmp, 'rev-parse', 'FETCH_HEAD')
    ledger = json.loads(_git(tmp, 'show', sha + ':ledger.json'))
    return sha, validate_snapshot(ledger)


def _temporary_repo():
    tmp = tempfile.TemporaryDirectory(prefix='claims-')
    _git(tmp.name, 'init', '--bare', '--quiet')
    return tmp


def _remote_url(repo, remote):
    url = _git(repo, 'remote', 'get-url', remote)
    # Git resolves relative local remote URLs from the caller's working tree.
    if not os.path.isabs(url) and '://' not in url and not re.match(r'^[^/]+:', url):
        url = str((Path(repo).resolve() / url).resolve())
    return url


def read_snapshot(repo, remote='origin'):
    """Fetch ownership ref. Return (commit SHA or None, validated ledger)."""
    # Resolve named remotes in caller's repository before entering the isolated repo.
    url = _remote_url(repo, remote)
    with _temporary_repo() as tmp:
        return _load(tmp, url)


def _repo_file(repo, path):
    if not isinstance(path, (str, Path)) or Path(path).is_absolute() or '..' in Path(path).parts:
        raise ValueError('repo-relative file required')
    root = Path(repo).resolve()
    result = (root / path).resolve()
    if not result.is_relative_to(root) or not result.is_file():
        raise ValueError('existing repo-relative file required')
    return result


def mutate(repo, remote, operation, *, expected_sha, **kwargs):
    """Apply one CAS update against exactly expected_sha; never retries conflicts.

    expected_sha is None for a known absent ref. Call read_snapshot before each
    operation and decide explicitly what to do on a rejected or stale update.
    """
    if operation == 'claim':
        manifest_path = kwargs.pop('assignments', 'content/production/parallel/assignments.json')
        manifest = json.loads(_repo_file(repo, manifest_path).read_text(encoding='utf8'))
        if not isinstance(manifest, dict) or not isinstance(manifest.get('assignments'), list):
            raise ValueError('assignment manifest release mismatch or invalid manifest')
        if manifest.get('release_id') != kwargs.get('release_id'):
            # A new execution release consumes the original allocation without
            # repinning any consumed assignment or editing active ownership.
            import importlib.util
            spec = importlib.util.spec_from_file_location('claim_release_compat', Path(__file__).with_name('release_compat.py'))
            compat = importlib.util.module_from_spec(spec); spec.loader.exec_module(compat)
            release, assigned, _, allowed = compat.load_controls(repo)
            if (manifest_path != 'content/production/parallel/assignments.json'
                    or kwargs.get('release_id') != release['release_id']
                    or manifest != assigned or manifest.get('release_id') not in allowed):
                raise ValueError('assignment manifest release mismatch or unauthorized migration')
        matches = [x for x in manifest['assignments'] if isinstance(x, dict) and x.get('assignment_id') == kwargs.get('assignment_id')]
        if len(matches) != 1 or not isinstance(matches[0].get('entry_ids'), list) or not matches[0]['entry_ids']:
            raise ValueError('assignment missing or ambiguous in manifest')
        frozen = matches[0]['entry_ids']
        entries = kwargs.get('entry_ids')
        if entries is not None and (not isinstance(entries, list) or sorted(entries) != sorted(frozen)):
            raise ValueError('entry IDs differ from frozen assignment')
        kwargs['entry_ids'] = frozen
    if operation in ('recover', 'recover-lock'):
        evidence_path = kwargs.pop('recovery_evidence', None)
        evidence = _repo_file(repo, evidence_path)
        reason = kwargs.get('reason')
        if not isinstance(reason, str) or not reason.strip(): raise ValueError('explicit recovery reason required')
        kwargs['reason'] = reason.strip() + ' | evidence: ' + str(evidence_path) + ' sha256:' + hashlib.sha256(evidence.read_bytes()).hexdigest()
    url = _remote_url(repo, remote)
    with _temporary_repo() as tmp:
        old, ledger = _load(tmp, url)
        if old != expected_sha: raise ValueError('stale ownership snapshot')
        ledger = copy.deepcopy(ledger)
        if operation == 'init':
            if old is not None: raise ValueError('ownership ledger already initialized')
        else:
            apply(ledger, operation, **kwargs)
        validate_snapshot(ledger)
        payload = json.dumps(ledger, sort_keys=True, separators=(',', ':')) + '\n'
        blob = _git(tmp, 'hash-object', '-w', '--stdin', input=payload)
        tree = _git(tmp, 'mktree', input='100644 blob ' + blob + '\tledger.json\n')
        env = dict(os.environ, GIT_AUTHOR_NAME='Parallel ownership', GIT_AUTHOR_EMAIL='ownership@invalid', GIT_COMMITTER_NAME='Parallel ownership', GIT_COMMITTER_EMAIL='ownership@invalid')
        args = ['commit-tree', tree] + (['-p', old] if old else [])
        commit = _git(tmp, *args, input='Update parallel ownership\n', env=env)
        _git(tmp, 'push', '--porcelain', '--force-with-lease=' + REF + ':' + (old or ''), url, commit + ':' + REF)
        return commit, ledger


def apply(ledger, operation, **kw):
    """Apply a validated operation in memory; mutate() publishes using CAS."""
    validate_snapshot(ledger)
    release = _id(kw.get('release_id'), 'release ID')
    run = _id(kw.get('run_id'), 'run ID')
    digest = token_hash(kw.get('token'))
    if operation == 'claim':
        aid = _id(kw.get('assignment_id'), 'assignment ID')
        entries = kw.get('entry_ids')
        if not isinstance(entries, list) or not entries or len(entries) != len(set(entries)): raise ValueError('unique entry IDs required')
        entries = sorted(_id(e, 'entry ID') for e in entries)
        if aid in ledger['claims'] and ledger['claims'][aid]['status'] == 'active': raise ValueError('assignment already claimed')
        if any(set(entries).intersection(c['entry_ids']) for c in ledger['claims'].values() if c['status'] == 'active'): raise ValueError('entry overlap')
        ledger['claims'][aid] = dict(release_id=release, run_id=run, token_sha256=digest, entry_ids=entries, state='claimed', status='active', recovery_reason='', delivery_sha256=None)
    elif operation in ('transition', 'release', 'recover'):
        aid = _id(kw.get('assignment_id'), 'assignment ID')
        c = ledger['claims'].get(aid)
        if not c or c['status'] != 'active' or c['release_id'] != release or c['run_id'] != run or c['state'] != kw.get('expected_state'):
            raise ValueError('claim owner or state mismatch')
        if operation != 'recover' and not hmac.compare_digest(c['token_sha256'], digest): raise ValueError('claim token mismatch')
        if operation == 'transition':
            target = kw.get('target_state')
            if target not in STATES[c['state']]: raise ValueError('invalid transition')
            if target == 'delivered':
                delivery_hash = kw.get('delivery_sha256')
                if not isinstance(delivery_hash, str) or not HEX.fullmatch(delivery_hash): raise ValueError('delivery SHA-256 required')
                c['delivery_sha256'] = delivery_hash
            elif target == 'working':
                c['delivery_sha256'] = None
            c['state'] = target
        else:
            if operation == 'recover':
                reason = kw.get('reason')
                if not isinstance(reason, str) or not reason.strip(): raise ValueError('explicit recovery evidence/reason required')
                c['recovery_reason'] = reason.strip()
            c['status'] = 'released'
    elif operation == 'lock':
        if ledger['integration_lock'] is not None and ledger['integration_lock']['status'] == 'active': raise ValueError('integration lock held')
        ledger['integration_lock'] = dict(release_id=release, run_id=run, token_sha256=digest, status='active', recovery_reason='')
    elif operation in ('unlock', 'recover-lock'):
        lock = ledger['integration_lock']
        if not lock or lock['status'] != 'active' or lock['release_id'] != release or lock['run_id'] != run: raise ValueError('lock owner mismatch')
        if operation == 'unlock' and not hmac.compare_digest(lock['token_sha256'], digest): raise ValueError('lock token mismatch')
        if operation == 'recover-lock':
            reason = kw.get('reason')
            if not isinstance(reason, str) or not reason.strip(): raise ValueError('explicit recovery evidence/reason required')
            lock['recovery_reason'] = reason.strip()
        lock['status'] = 'released'
    else: raise ValueError('unknown operation')
    validate_snapshot(ledger)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', default='.', help='repository containing named remote')
    p.add_argument('--remote', default='origin')
    sub = p.add_subparsers(dest='command', required=True)
    ident = sub.add_parser('identity', help='generate run ID and secret token; store securely')
    ident.add_argument('--output', type=Path, help='create private (0600) JSON identity file; without this prints the secret')
    sub.add_parser('snapshot', help='read current remote SHA and ledger')
    m = sub.add_parser('update', help='apply one operation using a previously read SHA')
    m.add_argument('operation', choices=['init','claim','transition','release','recover','lock','unlock','recover-lock'])
    m.add_argument('--expected-sha', required=True, help='snapshot SHA, or absent')
    m.add_argument('--release-id'); m.add_argument('--run-id')
    m.add_argument('--token-file', type=Path, help='file containing secret token; never passed as a command-line value')
    m.add_argument('--assignment-id'); m.add_argument('--entry-id', action='append', dest='entry_ids')
    m.add_argument('--expected-state'); m.add_argument('--target-state'); m.add_argument('--reason')
    m.add_argument('--delivery-sha256', help='SHA-256 of exact delivery.json for transition to delivered')
    m.add_argument('--assignments', default='content/production/parallel/assignments.json', help='repo-relative frozen assignments manifest for claim')
    m.add_argument('--recovery-evidence', help='existing repo-relative evidence file for recovery')
    a = p.parse_args()
    if a.command == 'identity':
        run, token = new_identity(); result = {'run_id': run, 'token': token}
        if a.output:
            fd = os.open(a.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'w', encoding='utf8') as stream:
                json.dump(result, stream); stream.write('\n'); stream.flush(); os.fsync(stream.fileno())
            result = {'run_id': run, 'identity_file': str(a.output)}
    elif a.command == 'snapshot':
        sha, ledger = read_snapshot(a.repo, a.remote); result = {'sha': sha, 'ledger': ledger}
    else:
        token = None
        if a.token_file:
            token = a.token_file.read_text(encoding='utf8').strip()
            if token.startswith('{'):
                identity = json.loads(token)
                if identity.get('run_id') != a.run_id: raise ValueError('identity run ID mismatch')
                token = identity.get('token')
        sha, ledger = mutate(a.repo, a.remote, a.operation, expected_sha=None if a.expected_sha == 'absent' else a.expected_sha, release_id=a.release_id, run_id=a.run_id, token=token, assignment_id=a.assignment_id, entry_ids=a.entry_ids, expected_state=a.expected_state, target_state=a.target_state, delivery_sha256=a.delivery_sha256, reason=a.reason, assignments=a.assignments, recovery_evidence=a.recovery_evidence)
        result = {'sha': sha, 'ledger': ledger}
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    try: main()
    except (ValueError, RuntimeError, OSError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr); sys.exit(1)
