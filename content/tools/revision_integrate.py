#!/usr/bin/env python3
"""Guarded revision integration. Run under root coordination; dry-run by default."""
import argparse
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile


def load(root):
    spec = importlib.util.spec_from_file_location('revision_base_integrator', root / 'tools/integrate_drafts.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(root, report_name, assignment_name, source_names, dest_name, author_assignment_names, write=False):
    root = Path(root).resolve()
    lock = root / 'production/.integration.lock'
    lock.parent.mkdir(parents=True, exist_ok=True)
    with lock.open('a+') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        return _locked(root, report_name, assignment_name, source_names, dest_name, author_assignment_names, write)


def _locked(root, report_name, assignment_name, source_names, dest_name, author_names, write):
    m = load(root)
    path, fail = m.path, m.fail
    dest = path(root, dest_name)
    ledger = path(root, m.LEDGER)
    marker = root / 'production/reviews/.integration-incomplete'
    if marker.exists(): fail('unfinished integration transaction requires inspection')
    if not dest_name.startswith('batches/') or dest.name != 'assets.jsonl' or not dest.is_file(): fail('existing canonical destination required')
    if not author_names: fail('author assignment required')
    report = json.loads(path(root, report_name).read_bytes())
    assignment_bytes = path(root, assignment_name).read_bytes()
    assignment = json.loads(assignment_bytes)
    if report.get('assignment_sha256') != m.digest(assignment_bytes): fail('exact report assignment binding required')
    pins = dict(assignment.get('input_hashes', {}))
    report_pins = dict(report.get('source_hashes', {}))
    if report.get('source') and report.get('source_sha256'): report_pins[report['source']] = report['source_sha256']
    report_pins.update(report.get('input_hashes', {}))
    m.verify(root, pins)
    if report_pins: m.verify(root, report_pins)
    for name in [dest_name, *source_names, *author_names, 'tools/integrate_drafts.py']:
        if name not in pins and name not in report_pins: fail('unbound input: ' + name)
    for name in author_names:
        author = json.loads(path(root, name).read_bytes())
        m.verify(root, author.get('input_hashes'))
        if report.get('author_identity') and report['author_identity'] != author.get('worker_identity'): fail('report author identity mismatch')
    # Enumerate decisions only to identify the exact prospective replacement set;
    # all decision validity and independence checks are performed by the base helper.
    variants = [k for k in ('assets', 'records', 'reviews', 'asset_reviews') if k in report]
    if len(variants) > 1 or (variants and 'asset_id' in report): fail('ambiguous report decisions')
    decisions = report[variants[0]] if variants else [report] if 'asset_id' in report else []
    if not isinstance(decisions, list) or not decisions: fail('empty decisions')
    wanted = [d.get('asset_id', d.get('id')) for d in decisions if isinstance(d, dict) and d.get('decision') == 'accepted_draft']
    if not wanted or any(not isinstance(x, str) or not x for x in wanted) or len(set(wanted)) != len(wanted): fail('missing or duplicate accepted ID')
    sources = {}
    for name in source_names:
        for a in m.jsonl(path(root, name)):
            aid = a.get('id')
            if not aid or aid in sources: fail('missing or duplicate source ID')
            sources[aid] = a
    # Scan every canonical batch before constructing the prospective corpus.
    canonical = {}
    for p in sorted((root / 'batches').rglob('assets.jsonl')):
        for old in m.jsonl(p):
            aid = old.get('id')
            if not aid or aid in canonical: fail('missing or duplicate canonical ID')
            canonical[aid] = (old, p.resolve())
    prior_bytes = ledger.read_bytes() if ledger.exists() else b''
    prior = m.jsonl(ledger)
    old_bytes = dest.read_bytes()
    if prior_bytes and not prior_bytes.endswith(b'\n'): fail('ledger lacks trailing newline')
    chains = {}
    for aid in wanted:
        if aid not in sources or aid not in canonical: fail('source or predecessor missing: ' + aid)
        new, (old, old_path) = sources[aid], canonical[aid]
        if old_path != dest: fail('unrelated destination: ' + aid)
        oldrev = old.get('revision')
        if type(oldrev) is not int or type(new.get('revision')) is not int or new['revision'] <= oldrev: fail('revision must advance beyond canonical: ' + aid)
        chain, current, visited = [], new, set()
        while current['revision'] > oldrev:
            rev = current['revision']
            if rev in visited: fail('cyclic predecessor chain: ' + aid)
            visited.add(rev)
            lineage = current.get('lineage', {})
            if 'predecessor_content_sha256' in current: fail('predecessor hash must be in lineage only: ' + aid)
            if not isinstance(lineage, dict) or lineage.get('supersedes') != f'{aid}@{rev - 1}': fail('stale lineage: ' + aid)
            predecessor_name = lineage.get('predecessor_source')
            # Legacy direct successors already bind the destination, so the
            # pinned canonical file supplies their implicit predecessor source.
            if predecessor_name is None and rev - 1 == oldrev:
                predecessor_name = dest_name
            if not isinstance(predecessor_name, str) or not predecessor_name: fail('missing predecessor source: ' + aid)
            predecessor_path = path(root, predecessor_name)
            if predecessor_name not in pins and predecessor_name not in report_pins: fail('unpinned predecessor source: ' + aid)
            if rev - 1 > oldrev and (not predecessor_name.startswith('staging/') or predecessor_path.is_relative_to(root / 'batches')):
                fail('intermediate predecessor must be staged: ' + aid)
            candidates = [a for a in m.jsonl(predecessor_path) if a.get('id') == aid]
            if len(candidates) != 1: fail('missing or duplicate predecessor record: ' + aid)
            predecessor = candidates[0]
            if type(predecessor.get('revision')) is not int or predecessor['revision'] != rev - 1: fail('predecessor revision mismatch: ' + aid)
            predecessor_hash = m.content_hash(predecessor)
            if lineage.get('predecessor_content_sha256') != predecessor_hash: fail('stale predecessor: ' + aid)
            chain.append({'revision': predecessor['revision'], 'source': predecessor_name,
                          'source_sha256': m.digest(predecessor_path.read_bytes()),
                          'content_sha256': predecessor_hash,
                          'kind': 'canonical' if predecessor['revision'] == oldrev else 'staged_intermediate',
                          'record': predecessor})
            current = predecessor
        if current['revision'] != oldrev or m.content_hash(current) != m.content_hash(old): fail('chain does not end at canonical predecessor: ' + aid)
        chains[aid] = chain
        if not any(r.get('asset_id') == aid and r.get('revision') == oldrev and r.get('content_sha256') == m.content_hash(old) and r.get('decision') == 'accepted_draft' and r.get('independent') is True for r in prior): fail('predecessor lacks accepting evidence: ' + aid)
    with tempfile.TemporaryDirectory(prefix='revision-validation-') as temp:
        tmp = Path(temp) / 'content'
        tmp.mkdir()
        # Copy only the corpus needed by the real validator and the exact review
        # inputs. Frozen pins are verified against the original root below.
        for name in ('data', 'manifests', 'schemas', 'reviews', 'batches'):
            source = path(root, name)
            if source.exists(): shutil.copytree(source, path(tmp, name), symlinks=False)
        for name in ('tools/validate.py', 'tools/field_coverage.py', m.LEDGER,
                     report_name, assignment_name, *source_names, *author_names):
            source = path(root, name)
            if source.is_file():
                target = path(tmp, name)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
        tmpdest, tmpledger = path(tmp, dest_name), path(tmp, m.LEDGER)
        tmpdest.write_bytes(m.encode([a for a in m.jsonl(tmpdest) if a.get('id') not in wanted]))
        tmpledger.parent.mkdir(parents=True, exist_ok=True)
        tmpledger.write_bytes(m.encode([r for r in prior if r.get('asset_id') not in wanted]))
        # Pins are frozen against the original root; its only temporary differences
        # are the removed predecessors and acceptance rows. All base gates still run.
        original_verify = m.verify
        m.verify = lambda _tmp, hashes: original_verify(root, hashes)
        result = m.run(tmp, report_name, assignment_name, source_names, dest_name, True, author_names)
        if set(result['inserted']) != set(wanted): fail('unexpected validated replacement set')
        replacements = {a['id']: a for a in m.jsonl(tmpdest) if a.get('id') in wanted}
        if set(replacements) != set(wanted): fail('missing validated replacements')
        evidence = [r for r in m.jsonl(tmpledger) if r.get('asset_id') in wanted]
        if len(evidence) != len(wanted): fail('unexpected acceptance evidence')
    # Keep every unrelated original line byte-for-byte, including whitespace/order.
    output = []
    for line in old_bytes.splitlines(keepends=True):
        record = json.loads(line) if line.strip() else None
        if record and record.get('id') in replacements:
            output.append(m.encode([replacements[record['id']]]))
        else: output.append(line)
    new_dest = b''.join(output)
    new_ledger = prior_bytes + m.encode(evidence)
    history = root / 'production/history/canonical' / (m.digest(old_bytes) + '.jsonl')
    if history.exists() and history.read_bytes() != old_bytes: fail('conflicting history snapshot')
    receipt_data = json.dumps({'destination': dest_name, 'canonical_file_sha256': m.digest(old_bytes), 'chains': chains}, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode() + b'\n'
    receipt = root / 'production/history/canonical' / (m.digest(receipt_data) + '.chain.json')
    if receipt.exists() and receipt.read_bytes() != receipt_data: fail('conflicting history receipt')
    if write:
        marker_data = {'kind': 'revision', 'destination': dest_name, 'history': str(history.relative_to(root)), 'receipt': str(receipt.relative_to(root)), 'ledger': m.LEDGER, 'destination_before': m.digest(old_bytes), 'destination_after': m.digest(new_dest), 'ledger_before': m.digest(prior_bytes), 'ledger_after': m.digest(new_ledger)}
        m.replace(marker, json.dumps(marker_data).encode())
        try:
            history.parent.mkdir(parents=True, exist_ok=True)
            if not history.exists():
                with history.open('xb') as f:
                    f.write(old_bytes); f.flush(); os.fsync(f.fileno())
            if not receipt.exists():
                with receipt.open('xb') as f:
                    f.write(receipt_data); f.flush(); os.fsync(f.fileno())
            m.replace(dest, new_dest)
            m.replace(ledger, new_ledger)
        except Exception:
            try:
                m.replace(dest, old_bytes)
                if prior_bytes or ledger.exists(): m.replace(ledger, prior_bytes)
            except Exception:
                raise  # Leave transaction marker for inspection.
            marker.unlink(missing_ok=True)
            raise
        marker.unlink()
    return {'accepted': wanted, 'mode': 'write' if write else 'dry-run', 'history': str(history.relative_to(root)), 'predecessor_file_sha256': m.digest(old_bytes), 'chain_receipt': str(receipt.relative_to(root)), 'chains': chains}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1]); p.add_argument('--report', required=True); p.add_argument('--assignment', required=True); p.add_argument('--source', action='append', required=True); p.add_argument('--author-assignment', action='append', required=True); p.add_argument('--destination', required=True)
    mode = p.add_mutually_exclusive_group(); mode.add_argument('--write', action='store_true'); mode.add_argument('--dry-run', action='store_true')
    a = p.parse_args()
    try:
        print(json.dumps(run(a.root, a.report, a.assignment, a.source, a.destination, a.author_assignment, a.write)))
    except (ValueError, OSError, KeyError, TypeError, ImportError) as exc:
        print('revision integration refused: ' + str(exc), file=sys.stderr); return 1
    return 0

if __name__ == '__main__': sys.exit(main())
