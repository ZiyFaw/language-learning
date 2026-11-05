#!/usr/bin/env python3
"""Prepare distributed content in a disposable overlay; no remote writes."""
import hashlib
import json
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe_path(root, name):
    if not isinstance(name, str) or not name.startswith('content/') or '\\' in name:
        raise ValueError('invalid repository-relative content path')
    parts = Path(name).parts
    if any(p in ('.', '..') for p in name.split('/')) or Path(name).is_absolute():
        raise ValueError('unsafe path')
    root = Path(root).resolve()
    result = (root / name).resolve()
    if not result.is_relative_to(root):
        raise ValueError('path escapes root')
    return result


def rows(data):
    result = []
    for line in data.splitlines():
        if line.strip():
            obj = json.loads(line)
            if not isinstance(obj, dict) or not isinstance(obj.get('id'), str) or not obj['id']:
                raise ValueError('missing record ID')
            result.append(obj)
    ids = [r['id'] for r in result]
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate record ID')
    return result


def encode(record):
    return (json.dumps(record, ensure_ascii=False, separators=(',', ':')) + '\n').encode()


def merge_jsonl(frozen_bytes, current_bytes, delta_bytes, owned_ids, *, replacements=False):
    """Return merged bytes and reconciliation details; preserve unrelated lines.

    New records must have reserved IDs. Replacements are allowed only if the
    exact frozen record still exists and the replacement revision advances by
    one, including explicit predecessor binding. This conservative contract is
    intentionally stricter than some historical authoring helpers.
    """
    frozen = {r['id']: r for r in rows(frozen_bytes)}
    current = {r['id']: r for r in rows(current_bytes)}
    delta = {r['id']: r for r in rows(delta_bytes)}
    owned = set(owned_ids)
    if not delta or not set(delta) <= owned:
        raise ValueError('delta contains unreserved IDs or is empty')
    changes = {}
    additions = []
    for key, new in delta.items():
        old = frozen.get(key)
        if old is None:
            if key in current:
                raise ValueError('canonical ID collision: ' + key)
            additions.append(new)
        else:
            if not replacements or current.get(key) != old:
                raise ValueError('stale or forbidden replacement: ' + key)
            oldrev, newrev = old.get('revision'), new.get('revision')
            if type(oldrev) is not int or newrev != oldrev + 1:
                raise ValueError('stale revision: ' + key)
            # Hash canonical JSON, not the file line; bind the entire predecessor.
            predecessor = digest(json.dumps(old, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())
            if new.get('lineage', {}).get('supersedes') != f'{key}@{oldrev}' or new['lineage'].get('predecessor_record_sha256') != predecessor:
                raise ValueError('missing predecessor binding: ' + key)
            changes[key] = new
    output = []
    for line in current_bytes.splitlines(keepends=True):
        record = json.loads(line) if line.strip() else None
        output.append(encode(changes[record['id']]) if record and record['id'] in changes else line)
    if additions and current_bytes and not current_bytes.endswith(b'\n'):
        raise ValueError('canonical file lacks trailing newline')
    output.extend(encode(r) for r in additions)
    unrelated = sorted(key for key in current if key not in frozen)
    modified = sorted(key for key in current if key in frozen and current[key] != frozen[key] and key not in delta)
    removed = sorted(key for key in frozen if key not in current and key not in delta)
    return b''.join(output), {'unrelated_added_ids': unrelated, 'unrelated_modified_ids': modified, 'unrelated_removed_ids': removed,
                              'frozen_sha256': digest(frozen_bytes), 'current_sha256': digest(current_bytes), 'delta_sha256': digest(delta_bytes)}


def verify_frozen(root, input_hashes):
    if not isinstance(input_hashes, dict) or not input_hashes:
        raise ValueError('empty frozen inputs')
    for name, expected in input_hashes.items():
        p = safe_path(root, name)
        if not p.is_file() or digest(p.read_bytes()) != expected:
            raise ValueError('frozen input mismatch: ' + name)


def merge_lexicon(frozen_bytes, current_bytes, delta_bytes, owned_ids):
    """Replace only owned baseline lexemes, and retain every other line."""
    frozen = {r['id']: r for r in rows(frozen_bytes)}
    current = {r['id']: r for r in rows(current_bytes)}
    delta = {r['id']: r for r in rows(delta_bytes)}
    if not set(delta) <= set(owned_ids):
        raise ValueError('unreserved lexicon ID')
    for key in delta:
        if key not in frozen or current.get(key) != frozen[key]:
            raise ValueError('stale lexicon baseline: ' + key)
        # These identify the original entry and evidence, not worker-editable fields.
        for field in ('id', 'dataset_version', 'canonical_form', 'frequency', 'lexical_candidates'):
            if delta[key].get(field) != frozen[key].get(field):
                raise ValueError('lexicon identity or source changed: ' + key)
    output = []
    for line in current_bytes.splitlines(keepends=True):
        row = json.loads(line) if line.strip() else None
        output.append(encode(delta[row['id']]) if row and row['id'] in delta else line)
    return b''.join(output), {'frozen_sha256': digest(frozen_bytes), 'current_sha256': digest(current_bytes),
                               'delta_sha256': digest(delta_bytes),
                               'unrelated_changed_ids': sorted(k for k in set(frozen) | set(current) if k not in delta and frozen.get(k) != current.get(k))}


def verify_lock(ledger, release_id, run_id, token, claims):
    import hmac
    claims.validate_snapshot(ledger)
    lock = ledger.get('integration_lock')
    if not lock or lock.get('status', 'active') != 'active' or lock.get('release_id') != release_id or lock.get('run_id') != run_id or not hmac.compare_digest(lock.get('token_sha256', ''), claims.token_hash(token)):
        raise ValueError('integration lock is not held by this run')


def copy_evidence(package, overlay, files):
    """Retain the package's original paths; existing evidence may never change."""
    for item in files:
        name = item['path']
        src = safe_path(Path(package) / 'files', name)
        dst = safe_path(overlay, name)
        data = src.read_bytes()
        if digest(data) != item['sha256']:
            raise ValueError('package changed: ' + name)
        if not name.startswith('content/staging/') and (not dst.is_file() or dst.read_bytes() != data):
            raise ValueError('package evidence outside staging must already match: ' + name)
        if dst.exists() and (not dst.is_file() or dst.read_bytes() != data):
            raise ValueError('evidence path collision: ' + name)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            dst.write_bytes(data)


def prepare(frozen, current, package, output, *, claims, delivery, remote, release_id,
            lock_run_id, lock_token, claim_run_id, claim_token, compatibility_receipts=()):
    """Prepare a candidate in an isolated directory, or fail closed.

    Caller must supply immutable materialized checkouts and verify the current
    commit against the remote head; this function never writes a remote ref.
    """
    import shutil
    import subprocess
    import sys
    import tempfile

    frozen, current, package = map(lambda p: Path(p).resolve(), (frozen, current, package))
    output = Path(output).absolute()
    if output.exists() or output.is_symlink():
        raise ValueError('output already exists')
    if any(output.is_relative_to(p) or p.is_relative_to(output) for p in (frozen, current, package)):
        raise ValueError('output must be separate from all inputs')
    release = json.loads(safe_path(frozen, 'content/production/parallel/release.json').read_bytes())
    if release.get('release_id') != release_id:
        raise ValueError('release mismatch')
    verify_frozen(frozen, release['input_hashes'])
    manifest = json.loads((package / 'delivery.json').read_bytes())
    errors = delivery.validate(package, frozen)
    if errors:
        raise ValueError('invalid delivery: ' + '; '.join(errors))
    aid = manifest['assignment_id']
    import release_compat
    claim_release_id = release_compat.claim_release(frozen, manifest) if manifest.get('ownership') else release_id
    reservations = json.loads(safe_path(frozen, 'content/production/parallel/reservations.json').read_bytes())
    matches = [r for r in reservations['reservations'] if r['assignment_id'] == aid]
    if len(matches) != 1:
        raise ValueError('reservation missing or ambiguous')
    reservation = matches[0]
    def owned():
        sha, ledger = claims.read_snapshot(current, remote)
        verify_lock(ledger, release_id, lock_run_id, lock_token, claims)
        claims.verify_claim(ledger, aid, claim_release_id, claim_run_id, claim_token, 'delivered', reservation['entry_ids'], expected_delivery_sha256=digest((package/'delivery.json').read_bytes()))
        if manifest.get('ownership') and ledger['claims'][aid]['token_sha256'] != manifest['ownership']['token_sha256']:
            raise ValueError('delivery token hash does not match owner')
        return sha
    ownership = manifest.get('ownership')
    if ownership is not None:
        if (ownership.get('release_id') != release_id or ownership.get('run_id') != claim_run_id
                or (claim_token is not None and ownership.get('token_sha256') != claims.token_hash(claim_token))):
            raise ValueError('delivery ownership binding mismatch')
        frozen_head = git_head(frozen)
        if frozen_head and ownership.get('release_commit') != frozen_head:
            raise ValueError('delivery release commit mismatch')
    verify_lexical_freezes(package, frozen, manifest)
    start_ownership = owned()
    if ownership is not None:
        verify_claim_history(current, remote, ownership['claim_commit'], start_ownership, claims, aid, claim_release_id, claim_run_id, claim_token, reservation['entry_ids'], token_sha256=ownership['token_sha256'])
    # Shared append-only tables are reconciled below. All other frozen inputs
    # are semantic dependencies and must still be byte-identical.
    shared = {'content/data/' + x + '.jsonl' for x in ('lexicon', 'senses', 'patterns', 'pronunciations')}
    reconciled = {}
    prior_receipts = load_compatibility_receipts(current, compatibility_receipts, release_id)
    for name, expected in {**release['input_hashes'], **manifest['dependencies']}.items():
        old, now = safe_path(frozen, name), safe_path(current, name)
        if digest(old.read_bytes()) != expected:
            raise ValueError('dependency is not frozen: ' + name)
        if digest(now.read_bytes()) != expected:
            verify_reconciliation_chain(name, expected, digest(now.read_bytes()), prior_receipts)
            reconciled[name] = reconcile_dependency(name, old.read_bytes(), now.read_bytes(), reservation, shared)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.parallel-candidate-', dir=output.parent) as temp:
        overlay = Path(temp) / 'candidate'
        shutil.copytree(current, overlay, symlinks=False, ignore=shutil.ignore_patterns('.git', '__pycache__', '.pytest_cache'))
        # Record preexisting corpus issues so an incomplete historical corpus is
        # not confused with newly introduced errors. Both runs use canonical files.
        root = overlay / 'content'
        baseline = checkpoint(overlay)
        baseline_family = family_results(root)
        copy_evidence(package, overlay, manifest['files'])
        keys = {'lexicon': 'entry_ids', 'senses': 'sense_ids', 'patterns': 'pattern_ids', 'pronunciations': 'pronunciation_ids'}
        for table, key in keys.items():
            source = manifest['lexical_deltas'][table]
            if not source:
                continue
            name = 'content/data/' + table + '.jsonl'
            old = safe_path(frozen, name).read_bytes()
            now = safe_path(current, name).read_bytes()
            delta = safe_path(package / 'files', source).read_bytes()
            if table == 'lexicon':
                merged, receipt = merge_lexicon(old, now, delta, reservation[key])
            else:
                merged, receipt = merge_jsonl(old, now, delta, reservation[key])
            safe_path(overlay, name).write_bytes(merged)
            reconciled[name] = receipt
        added = integrate_assets(overlay, package, manifest, reservation)
        family_added = integrate_families(overlay, package, manifest, added)
        update_scope(overlay, manifest, reservation)
        mechanical = checkpoint(overlay)
        previous = {issue_key(i) for i in baseline if i.get('severity') == 'error'}
        introduced = [i for i in mechanical if i.get('severity') == 'error' and issue_key(i) not in previous]
        if introduced:
            raise ValueError('candidate introduces mechanical errors: ' + json.dumps(introduced[:5], ensure_ascii=False))
        report = root / 'reports/checkpoint.json'
        family_summary = verify_family_results(root, baseline_family, manifest)
        # Check field coverage separately: the base validator does not inspect
        # every required Chinese payload path.
        check_field_coverage(root, added)
        refresh = subprocess.run([sys.executable, str(root / 'tools/refresh_shards.py'), '--write'], cwd=overlay, capture_output=True, text=True)
        if refresh.returncode:
            raise ValueError('shard refresh failed: ' + refresh.stderr[-3000:])
        end_ownership = owned()
        for original in (current / 'content').rglob('*'):
            if original.is_file() and '__pycache__' not in original.parts and '.pytest_cache' not in original.parts and original.suffix != '.pyc':
                if not (overlay / original.relative_to(current)).is_file():
                    raise ValueError('candidate deletes historical file: ' + str(original.relative_to(current)))
        candidate_hashes = {}
        changes = {}
        for file in sorted((overlay / 'content').rglob('*')):
            if file.is_file() and '__pycache__' not in file.parts and file.suffix != '.pyc':
                name = file.relative_to(overlay).as_posix()
                old = current / name
                if not old.is_file() or digest(old.read_bytes()) != digest(file.read_bytes()):
                    candidate_hashes[name] = digest(file.read_bytes())
                    changes[name] = {'before_sha256': digest(old.read_bytes()) if old.is_file() else None, 'after_sha256': candidate_hashes[name]}
        receipt = {'release_commit': git_head(frozen), 'current_commit': git_head(current),
                   'package_manifest_sha256': digest((package / 'delivery.json').read_bytes()),
                   'candidate_hashes': candidate_hashes, 'changes': changes, 'family_coverage': family_summary,
                   'kind': 'distributed_candidate', 'accepted_asset_ids': sorted(added), 'family_edge_ids': family_added, 'release_id': release_id, 'assignment_id': aid,
                   'ownership_before': start_ownership, 'ownership_after': end_ownership,
                   'dependencies': manifest['dependencies'], 'reconciled': reconciled,
                   'coverage_sha256': digest(report.read_bytes()), 'publication_approved': False}
        receipt_path = root / 'production/parallel/receipts' / (aid + '-' + digest((package / 'delivery.json').read_bytes())[:16] + '.json')
        if receipt_path.exists():
            raise ValueError('receipt path already exists')
        receipt_path.parent.mkdir(parents=True, exist_ok=True)
        receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
        overlay.rename(output)
    return receipt


def issue_key(issue):
    return json.dumps(issue, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def checkpoint(overlay):
    import subprocess
    import sys
    root = overlay / 'content'
    proc = subprocess.run([sys.executable, str(root / 'tools/checkpoint.py'), '--root', str(root)], cwd=overlay, capture_output=True, text=True)
    if proc.returncode:
        raise ValueError('full checkpoint failed: ' + proc.stderr[-3000:])
    if not (root / 'reports/checkpoint.json').is_file():
        raise ValueError('full checkpoint did not produce coverage')
    return json.loads((root / 'reports/mechanical.json').read_bytes())['issues']


def check_field_coverage(root, added):
    import importlib.util
    spec = importlib.util.spec_from_file_location('parallel_field_coverage', root / 'tools/field_coverage.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    errors = [i for i in mod.check_assets(list(added.values())) if i.get('severity') == 'error']
    if errors:
        raise ValueError('field coverage failed: ' + json.dumps(errors[:5], ensure_ascii=False))


def verify_lexical_freezes(package, frozen, manifest):
    if not any(manifest['lexical_deltas'].values()):return
    def locate(name):
        name=name if name.startswith('content/') else 'content/'+name
        local=safe_path(package/'files',name)
        return local if local.is_file() else safe_path(frozen,name)
    approved={table:[] for table in manifest['lexical_deltas']}
    for name in manifest['frozen_author_assignments']:
        job=json.loads(locate(name).read_bytes())
        for name in job.get('input_hashes',{}):
            if not name.endswith('.json'):continue
            packet=json.loads(locate(name).read_bytes())
            if not isinstance(packet,dict) or 'ready_sense_ids' not in packet:continue
            if not packet.get('review_report') or not packet.get('review_sha256'):
                raise ValueError('lexical freeze lacks independent review')
            for table in approved:approved[table].extend(packet.get(table+'.jsonl',[]))
    for table,name in manifest['lexical_deltas'].items():
        if not name:continue
        for row in rows(locate(name).read_bytes()):
            if row not in approved[table]:
                raise ValueError('unreviewed lexical delta remains staged: '+row['id'])


def update_scope(overlay, manifest, reservation):
    scope_path = overlay / 'content/manifests/scope.json'
    scope = json.loads(scope_path.read_bytes())
    senses = {r['id']: r for r in rows((overlay / 'content/data/senses.jsonl').read_bytes())}
    entries, taught = set(), set()
    for item in manifest['sense_inventory']:
        entry = item['entry_id']
        if entry not in reservation['entry_ids']:
            raise ValueError('sense inventory outside assignment')
        for sid in item['taught_sense_ids']:
            sense = senses.get(sid)
            if not sense or sense.get('entry_id') != entry or sense.get('curriculum_status') in ('deferred', 'excluded'):
                raise ValueError('taught sense missing or ineligible: ' + sid)
            entries.add(entry)
            taught.add(sid)
    for field, values in (('active_taught_entry_ids', entries), ('active_taught_sense_ids', taught)):
        old = scope.get(field)
        if not isinstance(old, list) or len(old) != len(set(old)):
            raise ValueError('invalid current scope: ' + field)
        scope[field] = old + sorted(values - set(old))
    scope_path.write_text(json.dumps(scope, ensure_ascii=False, indent=2) + '\n')


def content_hash(asset):
    return digest(json.dumps({k: v for k, v in asset.items() if k not in ('status', 'review_refs')}, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def integrate_assets(overlay, package, manifest, reservation):
    """Add independently accepted, current records; keep other records staged."""
    import copy
    import datetime as dt
    if not manifest['assets']:
        return {}
    incoming = {a['id']: a for a in rows(safe_path(package / 'files', manifest['assets']).read_bytes())}
    canonical = {}
    for path in sorted((overlay / 'content/batches').rglob('assets.jsonl')):
        for asset in rows(path.read_bytes()):
            if asset['id'] in canonical:
                raise ValueError('duplicate canonical asset ID: ' + asset['id'])
            canonical[asset['id']] = asset
    ledger_path = overlay / 'content/production/reviews/model-acceptance.jsonl'
    ledger_bytes = ledger_path.read_bytes() if ledger_path.exists() else b''
    if ledger_bytes and not ledger_bytes.endswith(b'\n'):
        raise ValueError('acceptance ledger lacks trailing newline')
    accepted = {}
    for name in manifest['reviews']:
        data = safe_path(package / 'files', name).read_bytes()
        report = json.loads(data)
        reviewer = report.get('reviewer_identity')
        for decision in report.get('assets', []):
            aid = decision.get('asset_id')
            asset = incoming.get(aid)
            if not asset or decision.get('revision', decision.get('input_revision')) != asset['revision'] or decision.get('decision') != 'accepted_draft':
                continue
            if aid in accepted:
                raise ValueError('duplicate acceptance for asset: ' + aid)
            if decision.get('input_content_sha256', decision.get('content_sha256')) != content_hash(asset):
                raise ValueError('review hash mismatch: ' + aid)
            if not reviewer or (manifest.get('version', '1.0') == '1.0' and reviewer == manifest['author_identity']):
                raise ValueError('reviewer is not independent: ' + aid)
            if any(x.get('severity') in ('blocking', 'major') for x in decision.get('findings', []) if isinstance(x, dict)):
                raise ValueError('blocking review finding: ' + aid)
            stamp = report.get('reviewed_at')
            try:
                parsed = dt.datetime.fromisoformat(stamp.replace('Z', '+00:00'))
                if parsed.tzinfo is None: raise ValueError()
            except (ValueError, AttributeError):
                raise ValueError('accepted review requires timestamp: ' + aid)
            if aid not in reservation['asset_ids'] or aid in canonical:
                raise ValueError('unreserved or colliding asset: ' + aid)
            if any(row.get('asset_id') == aid for row in [json.loads(line) for line in ledger_bytes.splitlines() if line.strip()]):
                raise ValueError('existing acceptance evidence for new asset: ' + aid)
            asset = copy.deepcopy(asset)
            if asset.get('status', {}).get('generation') != 'authored':
                raise ValueError('accepted asset is not authored: ' + aid)
            asset['status'].update(mechanical='passed', model_review='passed', human_review='pending', publication='draft')
            report_ref = name.removeprefix('content/')
            asset['review_refs'] = list(dict.fromkeys(asset.get('review_refs', []) + [report_ref]))
            evidence = {'asset_id':aid, 'revision':asset['revision'], 'content_sha256':content_hash(asset),
                        'review_type':'independent_model_review', 'decision':'accepted_draft',
                        'reviewer_identity':reviewer, 'reviewed_at':stamp, 'review_report':report_ref,
                        'review_report_sha256':digest(data), 'independent':True, 'human_approved':False,
                        'publication_approved':False, 'integration_source':manifest['assets'].removeprefix('content/')}
            accepted[aid] = (asset, evidence)
    if not accepted:
        return {}
    aid = manifest['assignment_id']
    import re
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,127}', aid):
        raise ValueError('invalid assignment ID')
    destination = overlay / 'content/batches' / ('parallel-' + aid) / 'assets.jsonl'
    if destination.exists():
        raise ValueError('parallel batch already exists')
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(b''.join(encode(a) for a, _ in accepted.values()))
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    ledger_path.write_bytes(ledger_bytes + b''.join(encode(e) for _, e in accepted.values()))
    return {key: pair[0] for key, pair in accepted.items()}


def integrate_families(overlay, package, manifest, added):
    if not manifest['family_links']:
        return []
    raw = json.loads(safe_path(package / 'files', manifest['family_links']).read_bytes())
    if set(raw) != {'edges'} or not isinstance(raw['edges'], list):
        raise ValueError('family delta must contain edges only')
    family_path = overlay / 'content/manifests/family-links.json'
    family = json.loads(family_path.read_bytes())
    edges = family['edges']
    existing_ids = {edge['id'] for edge in edges}
    if len(existing_ids) != len(edges):
        raise ValueError('duplicate existing family edge ID')
    canonical = {a['id'] for path in (overlay / 'content/batches').rglob('assets.jsonl') for a in rows(path.read_bytes())}
    appended = []
    for edge in raw['edges']:
        edge_id, members = edge.get('id'), edge.get('asset_ids')
        if not isinstance(edge_id, str) or not edge_id or edge_id in existing_ids:
            raise ValueError('duplicate or invalid family edge ID')
        if not isinstance(members, list) or len(members) < 2 or len(set(members)) != len(members) or not set(members) <= canonical or not set(members).intersection(added):
            raise ValueError('family edge lacks owned accepted member or references unknown asset')
        for evidence in edge.get('evidence', []):
            name = evidence.get('path')
            # Existing manifest references are content-relative.
            if not isinstance(name, str) or not name:
                raise ValueError('invalid family evidence path')
            path = safe_path(overlay, name if name.startswith('content/') else 'content/' + name)
            if not path.is_file() or not evidence.get('report_sha256') or digest(path.read_bytes()) != evidence['report_sha256']:
                raise ValueError('family evidence is missing or unbound')
        if not edge.get('evidence'):
            raise ValueError('family edge lacks evidence')
        edges.append(edge)
        existing_ids.add(edge_id)
        appended.append(edge_id)
    family_path.write_text(json.dumps(family, ensure_ascii=False, indent=2) + '\n')
    return appended


def reconcile_dependency(name, frozen, current, reservation, shared):
    """Accept only explicit unrelated changes; retain exact historical hashes."""
    detail = {'frozen_sha256': digest(frozen), 'current_sha256': digest(current)}
    if name in shared:
        old = {r['id']: r for r in rows(frozen)}
        now = {r['id']: r for r in rows(current)}
        table = Path(name).stem
        key = {'lexicon': 'entry_ids', 'senses': 'sense_ids', 'patterns': 'pattern_ids', 'pronunciations': 'pronunciation_ids'}[table]
        if not set(old) <= set(now):
            raise ValueError('historical records removed: ' + name)
        for identifier in reservation[key]:
            if old.get(identifier) != now.get(identifier):
                raise ValueError('owned dependency changed: ' + name + ' ' + identifier)
        # Different assigned entries are not an excuse to change the target's
        # entry-linked records, including unreserved preexisting records.
        for identifier in set(old) | set(now):
            before, after = old.get(identifier), now.get(identifier)
            if before != after and any(r and r.get('entry_id') in reservation['entry_ids'] for r in (before, after)):
                raise ValueError('owned entry dependency changed: ' + name + ' ' + identifier)
        detail['changed_ids'] = sorted(k for k in set(old) | set(now) if old.get(k) != now.get(k))
        return detail
    if name == 'content/materialization.json':
        old_rows, new_rows = json.loads(frozen), json.loads(current)
        old = {r['path']: r for r in old_rows}
        now = {r['path']: r for r in new_rows}
        if len(old) != len(old_rows) or len(now) != len(new_rows) or set(old) != set(now):
            raise ValueError('materialization inventory changed')
        changed = sorted(k for k in old if old[k] != now[k])
        allowed = {'data/lexicon.jsonl', 'data/senses.jsonl', 'data/patterns.jsonl', 'data/pronunciations.jsonl',
                   'manifests/current-asset-inventory.jsonl', 'manifests/entry-inventory.jsonl', 'manifests/remaining-batches.json'}
        if any(k not in allowed and not k.startswith('reports/') for k in changed):
            raise ValueError('unexpected materialized content changed')
        detail['changed_materialized_paths'] = changed
        return detail
    if name == 'content/manifests/scope.json':
        old, now = json.loads(frozen), json.loads(current)
        for field in ('active_taught_entry_ids', 'active_taught_sense_ids'):
            a, b = old.pop(field), now.pop(field)
            if not isinstance(a, list) or not isinstance(b, list) or len(b) != len(set(b)) or not set(a) <= set(b):
                raise ValueError('non-additive scope change')
            if field == 'active_taught_entry_ids' and (set(b) - set(a)) & set(reservation['entry_ids']):
                raise ValueError('owned entry already added to scope')
            if field == 'active_taught_sense_ids' and (set(b) - set(a)) & set(reservation['sense_ids']):
                raise ValueError('owned sense already added to scope')
            detail[field + '_added'] = sorted(set(b) - set(a))
        if old != now:
            raise ValueError('scope policy changed')
        return detail
    if name == 'content/manifests/family-links.json':
        old, now = json.loads(frozen), json.loads(current)
        a, b = old.pop('edges'), now.pop('edges')
        if old != now or b[:len(a)] != a:
            raise ValueError('non-additive family manifest change')
        detail['added_edge_ids'] = [edge['id'] for edge in b[len(a):]]
        return detail
    if name == 'content/production/reviews/model-acceptance.jsonl':
        if not current.startswith(frozen) or (frozen and not frozen.endswith(b'\n')):
            raise ValueError('historical acceptance ledger changed')
        added = [json.loads(line) for line in current[len(frozen):].splitlines() if line.strip()]
        if any(r.get('asset_id') in reservation['asset_ids'] for r in added):
            raise ValueError('owned asset already accepted')
        detail['added_asset_ids'] = [r.get('asset_id') for r in added]
        return detail
    # These are wholly regenerated by checkpoint in the candidate. Their old
    # hashes remain in the release; a reconciliation receipt records the drift.
    if name in {'content/manifests/current-asset-inventory.jsonl', 'content/manifests/entry-inventory.jsonl', 'content/manifests/remaining-batches.json'}:
        detail['disposition'] = 'regenerated from candidate canonical data'
        return detail
    raise ValueError('changed dependency requires revalidation: ' + name)


def git_head(root):
    import subprocess
    result = subprocess.run(['git', '-C', str(root), 'rev-parse', '--verify', 'HEAD'], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def load_compatibility_receipts(current, names, release_id):
    receipts = []
    for name in names:
        if not name.startswith('content/production/parallel/receipts/') or not name.endswith('.json'):
            raise ValueError('invalid compatibility receipt path')
        receipt = json.loads(safe_path(current, name).read_bytes())
        if receipt.get('kind') != 'distributed_candidate' or receipt.get('release_id') != release_id or receipt.get('publication_approved') is not False or not isinstance(receipt.get('changes'), dict):
            raise ValueError('invalid compatibility receipt: ' + name)
        receipts.append(receipt)
    return receipts


def verify_reconciliation_chain(name, frozen_hash, current_hash, receipts):
    value = frozen_hash
    found = False
    for receipt in receipts:
        change = receipt['changes'].get(name)
        if change is None:
            continue
        if change.get('before_sha256') != value:
            raise ValueError('broken compatibility history: ' + name)
        value = change.get('after_sha256')
        found = True
    if not found or value != current_hash:
        raise ValueError('missing compatibility history: ' + name)


def main():
    import argparse
    import importlib.util
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--frozen', required=True, type=Path, help='immutable materialized release checkout')
    parser.add_argument('--current', required=True, type=Path, help='materialized checkout of fetched integration head')
    parser.add_argument('--package', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path, help='new separate candidate directory')
    parser.add_argument('--remote', default='origin')
    parser.add_argument('--release-id', required=True)
    parser.add_argument('--lock-identity', required=True, type=Path, help='coordinator JSON with run_id and token')
    parser.add_argument('--claim-identity', type=Path, help='optional legacy worker secret; remote delivered hash otherwise proves package ownership')
    parser.add_argument('--compatibility-receipt', action='append', default=[], help='prior receipt path in chronological order')
    args = parser.parse_args()
    def load(name):
        spec = importlib.util.spec_from_file_location('parallel_' + name, args.frozen / 'content/production/parallel' / (name + '.py'))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    import subprocess
    for root in (args.frozen,args.current):
        if git_head(root) is None:
            raise ValueError('integration CLI requires actual Git checkouts')
        status=subprocess.check_output(['git','-C',str(root),'status','--porcelain','--untracked-files=no'],text=True)
        if status.strip():raise ValueError('tracked checkout files differ from committed head')
        untracked=set(subprocess.check_output(['git','-C',str(root),'ls-files','--others','--exclude-standard'],text=True).splitlines())
        allowed={'content/'+r['path'] for r in json.loads((root/'content/materialization.json').read_text())}
        if untracked-allowed:raise ValueError('unexpected untracked inputs in integration checkout')
    release=json.loads((args.frozen/'content/production/parallel/release.json').read_text())
    remote_ref=subprocess.check_output(['git','-C',str(args.current),'ls-remote','--refs',args.remote,'refs/heads/'+release['integration_branch']],text=True).split()
    if len(remote_ref)!=2 or remote_ref[0]!=git_head(args.current):
        raise ValueError('current checkout is not exact remote integration head')
    lock = json.loads(args.lock_identity.read_bytes())
    envelope=json.loads((args.package/'delivery.json').read_text())
    claim = json.loads(args.claim_identity.read_bytes()) if args.claim_identity else {'run_id':envelope['ownership']['run_id'],'token':None}
    result = prepare(args.frozen, args.current, args.package, args.output, claims=load('claims'), delivery=load('delivery'),
                     remote=args.remote, release_id=args.release_id, lock_run_id=lock['run_id'], lock_token=lock['token'],
                     claim_run_id=claim['run_id'], claim_token=claim['token'], compatibility_receipts=args.compatibility_receipt)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))




def family_results(root):
    return {name: json.loads((root / 'reports' / (name + '.json')).read_bytes()) for name in ('sequence-coverage', 'initial-cycle-coverage')}


def verify_family_results(root, before, manifest):
    after = family_results(root)
    taught = {sid for item in manifest['sense_inventory'] for sid in item['taught_sense_ids']}
    summary = {}
    for name in after:
        prior, current = before[name], after[name]
        old_issues = {issue_key(i) for i in prior.get('family_resolution_issues', [])}
        if any(issue_key(i) not in old_issues for i in current.get('family_resolution_issues', [])):
            raise ValueError('new family resolution error: ' + name)
        old_checks = {(c['sense_id'], tuple(c['modules'])): c['passed'] for c in prior['checks']}
        for c in current['checks']:
            key = (c['sense_id'], tuple(c['modules']))
            if old_checks.get(key) is True and not c['passed']:
                raise ValueError('family availability regressed: ' + str(key))
        owned = [c for c in current['checks'] if c['sense_id'] in taught]
        import itertools
        modules = ('listening', 'reading', 'speaking', 'writing')
        expected = {tuple(c) for size in range(1, 5) for c in itertools.combinations(modules, size)}
        ready = bool(taught) and all({tuple(c['modules']) for c in owned if c['sense_id'] == sid} == expected for sid in taught) and all(c['passed'] for c in owned)
        summary[name] = {'owned_ready': ready, 'checks': len(owned), 'passed': sum(c['passed'] for c in owned)}
    if manifest['status'] == 'complete' and not summary['initial-cycle-coverage']['owned_ready']:
        raise ValueError('complete delivery lacks initial-cycle family availability')
    return summary



def verify_claim_history(repo, remote, claim_commit, snapshot_commit, claims, assignment_id, release_id, run_id, token, entry_ids, token_sha256=None):
    """Validate the recorded initial claim against immutable ownership history."""
    import re
    import subprocess
    import tempfile
    if not re.fullmatch(r'[0-9a-f]{40}', claim_commit) or not snapshot_commit:
        raise ValueError('invalid claim commit')
    def git(cwd, *args):
        proc = subprocess.run(['git', '-C', str(cwd), *args], capture_output=True, text=True)
        if proc.returncode:
            raise ValueError('ownership history unavailable: ' + proc.stderr.strip())
        return proc.stdout.strip()
    url = git(repo, 'remote', 'get-url', remote)
    if '://' not in url and not url.startswith('/') and ':' not in url:
        url = str((Path(repo) / url).resolve())
    with tempfile.TemporaryDirectory(prefix='parallel-claim-history-') as temp:
        git(temp, 'init', '--bare', '--quiet')
        git(temp, 'fetch', '--no-tags', url, claims.REF)
        git(temp, 'merge-base', '--is-ancestor', claim_commit, snapshot_commit)
        ledger = json.loads(git(temp, 'show', claim_commit + ':ledger.json'))
        claims.validate_snapshot(ledger)
        original=ledger['claims'].get(assignment_id)
        expected_hash=claims.token_hash(token) if token is not None else token_sha256
        if not original or original['release_id']!=release_id or original['run_id']!=run_id or original['token_sha256']!=expected_hash or original['entry_ids']!=sorted(entry_ids) or original['state']!='claimed' or original['status']!='active':
            raise ValueError('historical initial claim does not match delivery')

if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, ImportError) as exc:
        import sys
        print('integration refused: ' + str(exc), file=sys.stderr)
        sys.exit(1)
