"""Build a new immutable run-owned checkpoint using unchanged v2 validators.

This is local packaging, not a replacement interchange or acceptance standard.
Actual producers and reviewer decisions come from the coordinator's bound indices.
"""
import copy
import json
from pathlib import Path
import shutil
import sys

import coordinator as c

sys.path.insert(0, str(c.R / 'tools'))
from validate import content_hash
import batch_check
import validate_sequences


def repo_path(p):
    return p.relative_to(c.C.parent).as_posix()


def local(raw):
    return c.C.parent / raw if raw.startswith('content/') else c.C / raw


def evidence(p):
    return {'path': repo_path(p), 'sha256': c.sha(p)}


def build(tag):
    target = c.B / ('delivery-v2-' + tag)
    work = c.V / 'checkpoints' / tag
    assert not target.exists() and not work.exists(), 'Checkpoint paths are immutable'
    work.mkdir(parents=True)
    release = c.load(c.R / 'production/parallel/release.json')
    lexical_config = c.load(c.V / 'lexical-index.json')
    provenance = c.load(c.V / 'asset-index.json')['records']
    reports = c.load(c.V / 'review-index.json')['reports']
    # A failed delivery gate never edits or retroactively accepts a retained
    # revision. Explicitly quarantined records remain original hashed evidence.
    quarantine_path = c.V / 'delivery-quarantine.json'
    quarantine = c.load(quarantine_path) if quarantine_path.exists() else {}
    excluded = set(quarantine.get('asset_ids', []))
    provenance = [b for b in provenance if b['asset_id'] not in excluded]
    omitted_reports = set(quarantine.get('omitted_formal_review_paths', []))
    reports = [r for r in reports if r['path'] not in omitted_reports]
    reports += quarantine.get('subset_reviews', [])
    versions = {}
    current = {}
    for b in provenance:
        assert c.sha(local(b['assignment_path'])) == b['assignment_sha256']
        assert c.sha(local(b['source_path'])) == b['source_sha256']
        a = next(x for x in c.rows(local(b['source_path']))
                 if x['id'] == b['asset_id'] and x['revision'] == b['revision'])
        assert content_hash(a) == b['content_sha256']
        versions[(a['id'], a['revision'])] = a
        if a['id'] not in current or a['revision'] > current[a['id']]['revision']:
            current[a['id']] = copy.deepcopy(a)
    reviewed, accepted = set(), set()
    for ref in reports:
        assert c.sha(local(ref['path'])) == ref['sha256']
        report = c.load(local(ref['path']))
        for d in report['assets']:
            a = current[d['asset_id']]
            if d['revision'] != a['revision']:
                continue
            assert d['input_content_sha256'] == content_hash(a)
            reviewed.add(a['id'])
            if d['decision'] == 'accepted_draft':
                assert not any(f['severity'] in ('major', 'blocking') for f in d.get('findings', []))
                accepted.add(a['id'])
    assets = sorted(current.values(), key=lambda x: x['id'])
    for a in assets:
        a['status'].update(mechanical='passed', model_review='passed' if a['id'] in accepted else 'pending', human_review='pending', publication='draft')
    asset_path = work / 'assets.jsonl'
    c.write_rows(asset_path, assets)
    c.initialize_overlay()
    overlay_source = c.OVERLAY / c.cr(asset_path)
    report = batch_check.check(c.OVERLAY, overlay_source)
    c.save(work / 'mechanical-tool-output.json', report)
    assert report['validator']['mechanical_checks_passed'] and not report['field_issues'] and not report['contextual_findings'], 'Actual aggregate mechanical check failed; no delivery emitted'
    mechanical = {
        'validator_sha256': c.sha(c.R / 'tools/validate.py'),
        'command': 'Unchanged release tools.batch_check.check(disposable_overlay, exact_aggregate_source); original full output retained',
        'source': repo_path(asset_path), 'source_sha256': c.sha(asset_path),
        'records': [{'asset_id': a['id'], 'revision': a['revision'], 'content_sha256': content_hash(a), 'passed': True, 'issues': []} for a in assets],
    }
    c.save(work / 'mechanical.json', mechanical)
    lexical = {}
    for table in ('lexicon', 'senses', 'patterns', 'pronunciations'):
        unique = {}
        for record in lexical_config['current_sources']:
            for row in c.rows(local(record[table])):
                assert row['id'] not in unique or unique[row['id']] == row
                unique[row['id']] = row
        lexical[table] = sorted(unique.values(), key=lambda x: x['id'])
        c.write_rows(work / (table + '.jsonl'), lexical[table])
    inventories = []
    source = c.R / 'production/parallel/inputs' / (c.B.parent.name + '.json')
    for eid in (f'e{x:06d}' for x in range(501, 506)):
        senses = [s['id'] for s in lexical['senses'] if s['entry_id'] == eid]
        review_path = lexical_config['entry_reviews'].get(eid)
        inventories.append({'entry_id': eid, 'supported_sense_ids': senses, 'taught_sense_ids': senses,
                            'deferred_senses': [], 'finalized': bool(review_path),
                            'source_evidence': [{'path': str(source.relative_to(c.R.parent)), 'sha256': c.sha(source)}],
                            'review_evidence': [evidence(local(review_path))] if review_path else []})
    # A separate reviewed family assessment may supply edges. Absent one, the
    # checkpoint explicitly records that relationships remain to be adjudicated.
    family_source = c.V / 'family-links.json'
    family = c.load(family_source) if family_source.exists() else {'edges': []}
    family['edges'] = [e for e in family['edges'] if not excluded.intersection(e.get('asset_ids', []))]
    # Preserve exposure equivalences that pass through a quarantined endpoint.
    # The explicit projection retains the original reserved group and evidence.
    family['edges'] += quarantine.get('retained_transitive_family_edges', [])
    c.save(work / 'family-links.json', family)
    canonical = [a for p in sorted((c.R / 'batches').rglob('assets.jsonl')) for a in c.rows(p)]
    combined = canonical + [a for a in assets if a['id'] in accepted]
    links = c.load(c.R / 'manifests/family-links.json')
    links['edges'] += family['edges']
    readiness = {'created_at': c.now(), 'method': 'Unchanged validate_sequences.check in memory; only exact accepted owned revisions plus pinned canonical assets. No prior learner exposure history is available.',
                 'initial_primary': validate_sequences.check(lexical['senses'], combined, links, primary_only=True),
                 'full_reserve': validate_sequences.check(lexical['senses'], combined, links, primary_only=False),
                 'family_semantic_reviewed_sense_ids': [r['sense_id'] for r in c.load(c.V / 'family-assessments.json')['reviewed_senses']] if (c.V / 'family-assessments.json').exists() else [], 'human_approved': False}
    c.save(work / 'family-readiness.json', readiness)
    quantities = []
    for s in lexical['senses']:
        for kind, required in [('listening', 3), ('reading', 3), ('speaking', 3), ('writing', 3), ('introduction', 1)]:
            required += sum(x['quantity'] for x in release.get('extra_requirements', []) if (x.get('entry_id'), x.get('sense_id'), x.get('type')) == (s['entry_id'], s['id'], kind))
            subset = {a['id'] for a in assets if a['sense_id'] == s['id'] and a['type'] == kind}
            quantities.append({'entry_id': s['entry_id'], 'sense_id': s['id'], 'type': kind, 'required': required,
                               'authored': len(subset), 'mechanically_valid': len(subset), 'model_reviewed': len(subset & reviewed),
                               'accepted_draft': len(subset & accepted), 'remaining': max(0, required - len(subset & accepted))})
    blocked = [{'id': i['entry_id'], 'severity': 'blocking', 'finding': 'Whole-entry lexical inventory has not yet completed research and independent review.',
                'next_action': 'Complete the current three-entry cohort, then research this assigned entry using its reserved IDs, independently review and freeze all selected common senses, and author the complete per-sense scope.'}
               for i in inventories if not i['finalized']]
    blocked += quarantine.get('blocking_findings', [])
    c.save(work / 'quantities.json', {'quantities': quantities, 'human_approved': 0, 'canonical_coverage': 0,
                                    'unfinalized_entries': [i['entry_id'] for i in inventories if not i['finalized']], 'observed_at': c.now()})
    deps = dict(release['input_hashes'])
    for name in ['production/parallel/release.json', 'production/parallel/assignments.json', 'production/parallel/reservations.json',
                 'production/parallel/frozen/' + c.B.parent.name + '.json', 'production/parallel/production_packets.py',
                 'production/parallel/migration.json', 'production/parallel/delivery.schema.json', 'tools/validate.py', 'schemas/asset.schema.json']:
        deps['content/' + name] = c.sha(c.R / name)
    author_assignments = sorted({b['assignment_path'] for b in provenance if b['revision'] == 1})
    root_envelopes = set(author_assignments) | {b['assignment_path'] for b in provenance} | {b['assignment_path'] for b in lexical_config['provenance']}
    for ref in reports:
        r = c.load(local(ref['path']))
        root_envelopes.add(r['assignment_path'])
        if r.get('phase_B_assignment_path'):
            root_envelopes.add(r['phase_B_assignment_path'])
        for raw, h in r.get('additional_review_input_hashes', {}).items():
            p = local(raw)
            assert c.sha(p) == h
            if not p.is_relative_to(c.B):
                rp = repo_path(p); assert c.sha(c.R.parent / rp) == h; deps[rp] = h
    visited = set()
    def pins(raw):
        p = local(raw)
        if p in visited:
            return
        visited.add(p)
        obj = c.load(p)
        for k, h in obj.get('input_hashes', {}).items():
            f = local(k); assert c.sha(f) == h, (raw, k)
            if not f.is_relative_to(c.B):
                rp = repo_path(f); assert c.sha(c.R.parent / rp) == h, ('release dependency conflict', rp)
                deps[rp] = h
            elif f.suffix == '.json' and isinstance(c.load(f), dict) and 'input_hashes' in c.load(f):
                pins(k)
    for p in root_envelopes:
        pins(p)
    lineage = sorted({a['lineage']['predecessor_source'] for a in versions.values() if a['revision'] > 1})
    ownership = c.load(c.B / 'delivery-v2-migration/delivery.json')['ownership']
    ownership_reference = c.V / 'current-ownership-reference.json'
    if ownership_reference.exists():
        reference = c.load(ownership_reference)
        assert c.sha(local(reference['path'])) == reference['sha256']
        ownership = c.load(local(reference['path']))
        assert ownership['run_id'] == c.RUN and ownership['release_commit'] == c.RELEASE
    manifest = {'version': '1.1', 'assignment_id': c.B.parent.name, 'author_identity': c.RUN + '-lead-coordinator', 'status': 'incomplete',
                'dependencies': deps, 'files': [], 'lexical_deltas': {k: repo_path(work / (k + '.jsonl')) for k in lexical},
                'assets': repo_path(asset_path), 'annotations': [], 'family_links': repo_path(work / 'family-links.json'),
                'reviews': [r['path'] for r in reports], 'lineage': lineage, 'mechanical_checks': [repo_path(work / 'mechanical.json')],
                'sense_inventory': inventories, 'progress': {'required': sum(q['required'] for q in quantities), 'authored': len(assets), 'mechanically_valid': len(assets), 'model_reviewed': len(reviewed), 'accepted_draft': len(accepted), 'initial_primary_ready': False, 'full_reserve_ready': False},
                'blocked': blocked, 'remaining': [f"{sum(q['remaining'] for q in quantities)} assets remain unaccepted across the frozen objectives; unfinalized entries add further scope.", 'Complete actual family review, all selected inventories and initial written requirements; canonical integration and human approval remain separate.'],
                'restart': ['Reload this manifest, v2/asset-index.json, v2/review-index.json and v2/ledger.jsonl before resuming.', 'Verify the active claim with the exact v2 claims.py and immutable ab5620589f0480211f6684fb8f068981c5f4a1d6 checkout; retain run/token and all prior bytes.', 'Continue the next unblocked in-range job using its frozen packet; do not rerun builders over repaired assets.'],
                'ownership': ownership,
                'frozen_author_assignments': author_assignments, 'quantities': quantities, 'canonical_coverage': 0,
                'family_readiness': {k: {'structurally_ready': False, 'ready': False} for k in ('initial_primary', 'full_reserve')},
                'asset_provenance': provenance, 'lexical_provenance': lexical_config['provenance']}
    stop_plan_path = c.V / 'stop-plans' / (tag + '.json')
    if stop_plan_path.exists():
        stop_plan = c.load(stop_plan_path)
        # Per-checkpoint handoff prose only; all quantities, gates, hashes and
        # acceptance still come from the unchanged tools and actual reviews.
        manifest['remaining'] = stop_plan['remaining']
        manifest['restart'] = stop_plan['restart_commands']
    # Reuse the release's exact structural diagnostic (distinct from sequence
    # review and full corpus readiness) rather than inventing a local formula.
    sys.path.insert(0, str(c.R / 'production/parallel'))
    import delivery
    aliases, issues = validate_sequences.resolve_families(combined, links)
    assert not issues
    taught = {s for i in inventories for s in i['taught_sense_ids']}
    for key, count in [('initial_primary', 3), ('full_reserve', 5)]:
        manifest['family_readiness'][key]['structurally_ready'] = delivery.structurally_ready(taught, inventories, assets, accepted, count, lambda f: aliases.get(f, f))
    kinds = {p: 'lexical' for p in manifest['lexical_deltas'].values()}
    kinds.update({manifest['assets']: 'asset', manifest['family_links']: 'family'})
    for key, kind in [('reviews', 'review'), ('lineage', 'lineage'), ('mechanical_checks', 'mechanical')]:
        kinds.update({p: kind for p in manifest[key]})
    # Snapshot completed owned evidence. Never recursively copy prior packages,
    # active worker outputs, or disposable canonical aggregates.
    sources = []
    for p in c.B.rglob('*'):
        if not p.is_file() or p.is_symlink() or '__pycache__' in p.parts or p.suffix == '.pyc':
            continue
        rel = p.relative_to(c.B)
        if any(part.startswith('delivery') for part in rel.parts):
            continue
        if rel.parts[0].startswith('range501v2-') and not (c.B / rel.parts[0] / 'handoff.json').exists() and p.name not in ('assignment.json', 'inputs.json'):
            continue
        if 'checkpoints' in rel.parts and not p.is_relative_to(work):
            continue
        sources.append(p)
    target.mkdir()
    for p in sorted(sources):
        rp = repo_path(p); dest = target / 'files' / rp
        dest.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(p, dest)
        manifest['files'].append({'path': rp, 'sha256': c.sha(dest), 'kind': kinds.get(rp, 'evidence')})
    c.save(target / 'delivery.json', manifest)
    errors = delivery.validate(target, c.R.parent)
    result = {'delivery_path': repo_path(target), 'delivery_sha256': c.sha(target / 'delivery.json'), 'errors': errors,
              'progress': manifest['progress'], 'validator': str(c.R / 'production/parallel/delivery.py'), 'checked_at': c.now()}
    c.save(c.V / ('validation-' + tag + '.json'), result)
    print(json.dumps(result, ensure_ascii=False))
    return errors


if __name__ == '__main__':
    raise SystemExit(bool(build(sys.argv[1])))
