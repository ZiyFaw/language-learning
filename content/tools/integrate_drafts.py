#!/usr/bin/env python3
"""Prepare or integrate independently reviewed drafts; run only under root coordination."""
import argparse
import contextlib
import copy
import datetime as dt
import fcntl
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

HEX = re.compile(r'^[0-9a-f]{64}$')
LEDGER = 'production/reviews/model-acceptance.jsonl'


def fail(message):
    raise ValueError(message)


def path(root, name):
    if not isinstance(name, str) or not name or Path(name).is_absolute() or '..' in Path(name).parts:
        fail('unsafe path: ' + repr(name))
    result = (root / name).resolve()
    if not result.is_relative_to(root):
        fail('path escapes root: ' + name)
    return result


def digest(data):
    return hashlib.sha256(data).hexdigest()


def jsonl(p):
    if not p.exists(): return []
    return [json.loads(line) for line in p.read_text(encoding='utf-8').splitlines() if line.strip()]


def encode(rows):
    return ''.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) + '\n' for x in rows).encode()


def verify(root, hashes):
    if not isinstance(hashes, dict) or not hashes: fail('nonempty input hashes required')
    for name, sha in sorted(hashes.items()):
        p = path(root, name)
        if not isinstance(sha, str) or not HEX.fullmatch(sha) or not p.is_file() or digest(p.read_bytes()) != sha:
            fail('stale or missing input: ' + name)


def content_hash(asset):
    return digest(json.dumps({k: v for k, v in asset.items() if k not in ('status', 'review_refs')}, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def mechanics(root, assets, incoming):
    # validate.run writes a report. Use a private copy and validate the entire prospective corpus.
    with tempfile.TemporaryDirectory(prefix='draft-validation-') as temp:
        tmp = Path(temp)
        for name in ('data', 'manifests', 'schemas', 'reviews', 'batches'):
            if (root / name).exists(): shutil.copytree(root / name, tmp / name)
        combined = tmp / 'candidate.jsonl'
        combined.write_bytes(encode(assets))
        spec = importlib.util.spec_from_file_location('integration_validator', root / 'tools/validate.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with contextlib.redirect_stdout(io.StringIO()):
            result = module.run(tmp, batch=str(combined))
        incoming_ids = {a['id'] for a in incoming}
        errors = [x for x in result.get('issues', []) if x.get('severity') == 'error' and (x.get('asset_id') is None or x.get('asset_id') in incoming_ids)]
        if errors: fail('mechanical validation failed: ' + json.dumps(errors[:10], ensure_ascii=False))
        checker = root / 'tools/field_coverage.py'
        if checker.is_file():
            spec = importlib.util.spec_from_file_location('integration_field_coverage', checker)
            module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
            errors = [x for x in module.check_assets(incoming) if x.get('severity') == 'error']
            if errors: fail('field coverage failed: ' + json.dumps(errors[:10], ensure_ascii=False))


def replace(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='.integration-', dir=p.parent)
    try:
        with os.fdopen(fd, 'wb') as out:
            out.write(data); out.flush(); os.fsync(out.fileno())
        os.replace(name, p)
    finally:
        if os.path.exists(name): os.unlink(name)


def run(root, report_name, assignment_name, source_names, dest_name, write=False, author_assignment_names=()):
    root = root.resolve()
    report_path, assignment_path, dest, ledger = (path(root, n) for n in (report_name, assignment_name, dest_name, LEDGER))
    if not dest_name.startswith('batches/') or dest.name != 'assets.jsonl': fail('destination must be batches/.../assets.jsonl')
    if len(set(source_names)) != len(source_names): fail('duplicate source path')
    source_paths = [path(root, n) for n in source_names]
    if len({report_path, assignment_path, dest, ledger, *source_paths}) != 4 + len(source_paths): fail('input/output path collision')
    report_bytes = report_path.read_bytes(); report = json.loads(report_bytes)
    assignment_bytes = assignment_path.read_bytes(); assignment = json.loads(assignment_bytes)
    if report.get('assignment_sha256') and report['assignment_sha256'] != digest(assignment_bytes): fail('report assignment hash mismatch')
    if (root / 'production/reviews/.integration-incomplete').exists(): fail('unfinished integration transaction requires inspection')
    if report.get('job_id') != assignment.get('job_id'): fail('report/assignment job mismatch')
    verify(root, assignment.get('input_hashes'))
    if assignment.get('validator_version') != digest((root / 'tools/validate.py').read_bytes()): fail('stale validator')
    if assignment.get('input_hashes', {}).get('tools/validate.py', assignment.get('validator_version')) != assignment.get('validator_version'): fail('validator pin mismatch')
    if 'independent' not in str(assignment.get('role', '')).lower() or 'review' not in str(assignment.get('role', '')).lower(): fail('assignment is not independent review')
    reviewer = report.get('reviewer_identity', report.get('reviewer'))
    if not isinstance(reviewer, str) or not reviewer.strip() or reviewer != assignment.get('worker_identity'): fail('missing or mismatched actual reviewer')
    review_type = report.get('review_type', report.get('review_method', ''))
    if not isinstance(review_type, str) or 'mechanical' in review_type.lower(): fail('invalid semantic review type')
    if not author_assignment_names: fail('author assignment required')
    authors = []
    for name in author_assignment_names:
        author = json.loads(path(root, name).read_bytes())
        verify(root, author.get('input_hashes'))
        identity = author.get('worker_identity')
        if not isinstance(identity, str) or not identity.strip() or identity == reviewer: fail('author/reviewer must be distinct')
        authors.append(author)
    pins = dict(report.get('source_hashes', {}))
    if report.get('source') and report.get('source_sha256'): pins[report['source']] = report['source_sha256']
    if isinstance(report.get('input_hashes'), dict): pins.update(report['input_hashes'])
    if pins: verify(root, pins)
    for name in source_names:
        if name in pins or name in assignment['input_hashes']: continue
        # Rechecks can bind the exact source records individually, after the original frozen assignment.
        if not assignment.get('input_hashes'): fail('source lacks frozen assignment binding')
    variants = [k for k in ('assets', 'records', 'reviews', 'asset_reviews') if k in report]
    if len(variants) > 1 or (variants and 'asset_id' in report): fail('ambiguous report decisions')
    decisions = report[variants[0]] if variants else [report] if 'asset_id' in report else []
    if not isinstance(decisions, list) or not decisions: fail('empty decisions')
    source = {}
    for name, p in zip(source_names, source_paths):
        for asset in jsonl(p):
            aid = asset.get('id')
            if not isinstance(aid, str) or not aid or aid in source: fail('missing or duplicate source ID: ' + str(aid))
            source[aid] = (asset, name)
    seen, accepted = set(), []
    for d in decisions:
        if not isinstance(d, dict): fail('invalid decision')
        aid = d.get('asset_id', d.get('id'))
        if d.get('asset_id') and d.get('id') and d['asset_id'] != d['id']: fail('ambiguous decision ID')
        if not isinstance(aid, str) or not aid or aid in seen: fail('missing or duplicate decision ID: ' + str(aid))
        seen.add(aid)
        if aid not in source: fail('decision ID missing from sources: ' + aid)
        if d.get('decision') != 'accepted_draft': continue
        asset, src = source[aid]
        if type(d.get('revision')) is not int or d['revision'] != asset.get('revision') or d.get('content_sha256', d.get('content_hash')) != content_hash(asset): fail('revision/content mismatch: ' + aid)
        if aid not in assignment.get('allocated_asset_ids', []): fail('ID not assigned for review: ' + aid)
        if not any(aid in author.get('allocated_asset_ids', []) for author in authors): fail('ID not assigned to author: ' + aid)
        if asset.get('status', {}).get('generation') != 'authored': fail('asset is not authored: ' + aid)
        accepted.append((asset, src))
    if not accepted: fail('no accepted_draft decisions')
    existing = []
    ids = {}
    for p in sorted((root / 'batches').rglob('assets.jsonl')):
        for a in jsonl(p):
            aid = a.get('id')
            if not isinstance(aid, str) or not aid or aid in ids: fail('missing or duplicate canonical ID: ' + str(aid))
            ids[aid] = (a, p.resolve()); existing.append(a)
    prior = jsonl(ledger)
    additions, evidence = [], []
    report_hash = digest(report_bytes)
    for original, src in accepted:
        a = copy.deepcopy(original); aid = a['id']; sha = content_hash(a)
        matching = [r for r in prior if r.get('asset_id') == aid]
        if aid in ids:
            old, old_path = ids[aid]
            if old_path != dest or old.get('revision') != a['revision'] or content_hash(old) != sha: fail('destination/canonical collision or migration required: ' + aid)
            if old.get('status', {}).get('mechanical') != 'passed' or old.get('status', {}).get('model_review') != 'passed' or old.get('status', {}).get('human_review') != 'pending' or old.get('status', {}).get('publication') != 'draft' or report_name not in old.get('review_refs', []): fail('existing asset has different workflow state: ' + aid)
            if not any(r.get('revision') == a['revision'] and r.get('content_sha256') == sha and r.get('review_report_sha256') == report_hash and r.get('review_report') == report_name and r.get('decision') == 'accepted_draft' and r.get('reviewer_identity') == reviewer and r.get('independent') is True for r in matching): fail('existing asset lacks matching acceptance record: ' + aid)
            continue
        if matching: fail('orphan/colliding acceptance record: ' + aid)
        a['status'].update(mechanical='passed', model_review='passed', human_review='pending', publication='draft')
        a['review_refs'] = [report_name]
        additions.append(a)
        timestamp = report.get('reviewed_at')
        time_source = 'review_report'
        if not timestamp:
            timestamp = dt.datetime.fromtimestamp(report_path.stat().st_mtime, dt.timezone.utc).isoformat()
            time_source = 'report_file_mtime'
        try:
            parsed = dt.datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            if parsed.tzinfo is None: raise ValueError()
        except ValueError: fail('reviewed_at must be an ISO timestamp with timezone')
        evidence.append(dict(asset_id=aid, revision=a['revision'], content_sha256=sha, review_type='independent_model_review', decision='accepted_draft', reviewer_identity=reviewer, reviewed_at=timestamp, reviewed_at_source=time_source, review_report=report_name, review_report_sha256=report_hash, independent=True, human_approved=False, publication_approved=False, integration_source=src))
    mechanics(root, existing + additions, additions)
    if write and additions:
        # Refuse a pre-existing transaction marker after an interrupted write; root must inspect it.
        marker = root / 'production/reviews/.integration-incomplete'
        if marker.exists(): fail('unfinished integration transaction: ' + str(marker))
        old_dest = dest.read_bytes() if dest.exists() else None
        old_ledger = ledger.read_bytes() if ledger.exists() else None
        def append_bytes(old, extra):
            if old and not old.endswith(b'\n'): fail('output lacks trailing newline')
            return (old or b'') + encode(extra)
        new_dest, new_ledger = append_bytes(old_dest, additions), append_bytes(old_ledger, evidence)
        replace(marker, json.dumps({'destination': dest_name, 'ledger': LEDGER, 'destination_before': digest(old_dest or b''), 'ledger_before': digest(old_ledger or b''), 'destination_after': digest(new_dest), 'ledger_after': digest(new_ledger)}).encode())
        try:
            replace(dest, new_dest); replace(ledger, new_ledger)
        except Exception:
            for p, before in ((dest, old_dest), (ledger, old_ledger)):
                if before is None: p.unlink(missing_ok=True)
                else: replace(p, before)
            marker.unlink(missing_ok=True)
            raise
        marker.unlink()
    return {'accepted': [a['id'] for a, _ in accepted], 'inserted': [a['id'] for a in additions], 'mode': 'write' if write else 'dry-run'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument('--report', required=True); p.add_argument('--assignment', required=True)
    p.add_argument('--source', action='append', required=True); p.add_argument('--author-assignment', action='append', required=True); p.add_argument('--destination', required=True)
    mode = p.add_mutually_exclusive_group(required=True); mode.add_argument('--dry-run', action='store_true'); mode.add_argument('--write', action='store_true')
    args = p.parse_args()
    try:
        # Root's queue lock serializes cooperating writers. All validation and writes are inside it.
        lock = args.root.resolve() / 'production/.integration.lock'
        lock.parent.mkdir(parents=True, exist_ok=True)
        with lock.open('a+') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            print(json.dumps(run(args.root, args.report, args.assignment, args.source, args.destination, args.write, args.author_assignment), ensure_ascii=False))
    except (ValueError, OSError, KeyError, TypeError, ImportError) as exc:
        print('integration refused: ' + str(exc), file=sys.stderr); return 1
    return 0

if __name__ == '__main__': sys.exit(main())
