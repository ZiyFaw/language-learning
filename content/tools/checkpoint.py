#!/usr/bin/env python3
"""Regenerate observational checkpoint reports; never alter assets or reviews."""
import argparse
from collections import Counter
import importlib.util
import json
from pathlib import Path

KINDS = ('listening', 'reading', 'speaking', 'writing', 'introduction')

def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module

def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()] if path.exists() else []

def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(json.dumps(row, ensure_ascii=False, separators=(',', ':')) + '\n' for row in rows), encoding='utf-8')

def evidence_flags(asset, invalid, legacy, supplemental, humans, validator):
    aid, revision = asset.get('id'), asset.get('revision')
    eligible = asset.get('status', {}).get('generation') == 'authored' and asset.get('status', {}).get('publication') not in ('quarantined', 'withdrawn')
    mechanical = eligible and aid not in invalid
    bound = [r for r in supplemental if r.get('asset_id') == aid and r.get('revision') == revision and r.get('content_sha256') == validator.content_hash(asset) and r.get('review_type') == 'independent_model_review' and r.get('reviewer_identity') and r.get('reviewed_at') and r.get('review_report') and r.get('independent') is True]
    # Legacy semantic projection is explicitly not treated as a contract hash.
    old = any(r.get('asset_id') == aid and r.get('revision') == revision and r.get('review_kind') == 'independent_model_review' and r.get('review_report') for r in legacy)
    accepted = mechanical and any(r.get('decision') == 'accepted_draft' for r in bound)
    return {'authored': asset.get('status', {}).get('generation') == 'authored', 'mechanical': mechanical, 'model_reviewed': bool(bound), 'legacy_model_reviewed': old, 'accepted_draft': accepted, 'human_approved': mechanical and validator.qualified_review(asset, humans), 'quarantined_or_withdrawn': not eligible}

def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1]); parser.add_argument('--batch-size', type=int, default=50); args = parser.parse_args()
    if args.batch_size < 1: parser.error('--batch-size must be positive')
    root = args.root.resolve(); validator = load(root / 'tools/validate.py')
    sequence_path = root / 'tools/validate_sequences.py'
    sequence = load(sequence_path)
    paths = sorted((root / 'batches').rglob('assets.jsonl'))
    assets = [a for p in paths for a in read_jsonl(p)]
    senses = read_jsonl(root / 'data/senses.jsonl'); entries = read_jsonl(root / 'data/lexicon.jsonl'); patterns = read_jsonl(root / 'data/patterns.jsonl')
    scope = json.loads((root / 'manifests/scope.json').read_text(encoding='utf-8'))
    legacy = read_jsonl(root / 'reviews/model.jsonl'); supplemental = read_jsonl(root / 'production/reviews/model-acceptance.jsonl'); humans = read_jsonl(root / 'reviews/human.jsonl')
    # Validator writes only reports/mechanical.json. Run publication first so the final mechanical report is draft.
    pub = validator.run(root, publication=True); draft = validator.run(root)
    # A supplied annotation list does not establish coverage of every required
    # Chinese payload path. Keep this check separate from the pinned base
    # validator so active jobs retain their actual input version.
    field_checker = root / 'tools/field_coverage.py'
    field_issues = load(field_checker).check_assets(assets) if field_checker.exists() else []
    write_json(root / 'reports/field-coverage.json', {'checker': 'tools/field_coverage.py' if field_checker.exists() else None, 'issue_count': len(field_issues), 'affected_assets': sorted({i['asset_id'] for i in field_issues}), 'issues': field_issues})
    for report in (pub, draft):
        report['issues'].extend(field_issues)
        report['supplemental_field_coverage'] = {'checked': field_checker.exists(), 'issue_count': len(field_issues)}
        report['mechanical_checks_passed'] = report['mechanical_checks_passed'] and not field_issues
    write_json(root / 'reports/mechanical.json', draft)
    invalid = {i['asset_id'] for i in draft['issues'] if i.get('severity') == 'error'}
    flags = [evidence_flags(a, invalid, legacy, supplemental, humans, validator) for a in assets]
    def stats(group):
        return {key: sum(bool(flags[i][key]) for i in group) for key in ('authored', 'mechanical', 'model_reviewed', 'legacy_model_reviewed', 'accepted_draft', 'human_approved', 'quarantined_or_withdrawn')}
    coverage = draft['coverage']
    # Quarantined or withdrawn assets remain visible as authored but cannot fill requirements.
    eligible_assets = [a for a in assets if a.get('status', {}).get('publication') not in ('quarantined', 'withdrawn')]
    safe_coverage = validator.coverage_report(eligible_assets, validator.rows_map(entries), validator.rows_map(senses), validator.rows_map(patterns), scope, draft['issues'], coverage.get('reusable', {}))
    for key in ('per_entry', 'patterns', 'generated', 'mechanically_valid', 'required_from_current_inventory', 'missing_from_current_inventory'):
        coverage[key] = safe_coverage[key]
    # Allocation does not prove adjudication of the sense inventory.
    finalized = {'resolved', 'finalized', 'approved'}
    unresolved_inventory = [e['id'] for e in entries if e.get('sense_inventory_status') not in finalized]
    if unresolved_inventory:
        coverage['authored_scope_complete'] = False
        coverage['required_is_lower_bound'] = True
    coverage['unresolved_sense_inventory_entries'] = len(unresolved_inventory)
    by_entry = {r['entry_id']: r for r in coverage['per_entry']}
    for entry in entries:
        # The base coverage helper historically used allocated senses here.
        # Report the actual editorial inventory state, not mere ID allocation.
        by_entry[entry['id']]['sense_inventory_resolved'] = entry.get('sense_inventory_status') in finalized
    rows = []
    for entry in entries:
        eid = entry['id']; row = by_entry[eid]; sids = [s['id'] for s in senses if s.get('entry_id') == eid and s.get('curriculum_status') not in ('deferred', 'excluded')]
        pids = [p['id'] for p in patterns if p.get('sense_id') in sids and p.get('curriculum_status') not in ('deferred', 'excluded')]
        quotas = scope['quotas']
        rule = '; '.join(f"{kind} max({quotas[kind + '_per_entry']},{quotas[kind + '_per_sense']}*S)" for kind in ('listening', 'reading'))
        rule += f"; speaking {quotas['speaking_per_sense']}, writing {quotas['writing_per_sense']}, introduction {quotas['introduction_per_sense']} per taught sense; additional requirements retained"
        rows.append({'entry_id': eid, 'form': entry.get('canonical_form'), 'rank': entry.get('frequency', {}).get('teaching_order_rank'), 'sense_ids': sids, 'pattern_ids': pids, 'sense_inventory_status': entry.get('sense_inventory_status', 'unresolved') if sids else 'unresolved', 'required_lower_bound': row['required'], 'rule': rule, 'coverage_policy_version': scope.get('coverage_policy_version', 'authored-coverage-0.1.0')})
    unresolved = [r['entry_id'] for r in rows if not r['sense_ids']]
    batches = [{'batch_id': f'LEX-NEXT-{i // args.batch_size + 1:03d}', 'dataset_version': scope.get('dataset_version'), 'source_registry': 'manifests/sources.json', 'entry_ids': unresolved[i:i + args.batch_size], 'sense_ids': None, 'usage_pattern_ids': None, 'state': 'lexical_research_required_before_authoring', 'next_action': 'Adjudicate senses and constructions; allocate IDs and freeze an authoring envelope.'} for i in range(0, len(unresolved), args.batch_size)]
    write_jsonl(root / 'manifests/entry-inventory.jsonl', rows)
    write_json(root / 'manifests/remaining-batches.json', {'not_a_reduced_scope': True, 'remaining_entries': len(unresolved), 'batch_size': args.batch_size, 'batches': batches})
    write_jsonl(root / 'manifests/current-asset-inventory.jsonl', [{**{k: a.get(k) for k in ('id', 'revision', 'type', 'entry_id', 'sense_id', 'pattern_ids', 'content_family_id', 'status')}, 'reporting': flags[i]} for i, a in sorted(enumerate(assets), key=lambda item: item[1].get('id', ''))])
    family_links = json.loads((root / 'manifests/family-links.json').read_text(encoding='utf-8'))
    seq = sequence.check(senses, assets, family_links); write_json(root / 'reports/sequence-coverage.json', seq)
    primary = sequence.check(senses, assets, family_links, primary_only=True)
    write_json(root / 'reports/initial-cycle-coverage.json', primary)
    if not seq['passed']:
        coverage['authored_scope_complete'] = False
    measures = {}
    for kind in KINDS:
        indices = [i for i, a in enumerate(assets) if a.get('type') == kind]
        measures[kind] = {'required': coverage['required_from_current_inventory'].get(kind, 0), **stats(indices), 'missing': coverage['missing_from_current_inventory'].get(kind, 0)}
    for row in coverage['per_entry']:
        group = [i for i,a in enumerate(assets) if a.get('entry_id') == row['entry_id']]
        row['evidence_counts'] = {kind: stats([i for i in group if assets[i].get('type') == kind]) for kind in KINDS}
        for sense in row['senses']:
            for extra in scope.get('extra_requirements', []):
                if extra.get('entry_id') == row['entry_id'] and extra.get('sense_id') == sense['sense_id']:
                    kind = extra['type']; sense['required'][kind] += extra['quantity']
                    sense['missing'][kind] = max(0, sense['required'][kind] - sense['generated'].get(kind, 0))
            sense['evidence_counts'] = {kind: stats([i for i in group if assets[i].get('sense_id') == sense['sense_id'] and assets[i].get('type') == kind]) for kind in KINDS}
    for row in coverage['patterns']:
        row['evidence_counts'] = {kind: stats([i for i,a in enumerate(assets) if row['pattern_id'] in a.get('pattern_ids', []) and a.get('type') == kind]) for kind in KINDS}
    summary = {k: v for k,v in coverage.items() if k not in ('per_entry', 'patterns', 'unresolved_lexical_record_ids')}
    # Legacy status labels are observations, not exact-content review evidence.
    summary['unverified_model_review_status_observations'] = summary.pop('model_reviewed_status', {})
    summary['model_reviewed'] = {kind: measures[kind]['model_reviewed'] for kind in KINDS}
    summary['accepted_draft'] = {kind: measures[kind]['accepted_draft'] for kind in KINDS}
    summary.update(dataset_version=scope.get('dataset_version'), core_assets=len(assets), remaining_lexical_batches=len(batches), remaining_entries_needing_sense_research=len(unresolved), unresolved_lexical_records=len(coverage.get('unresolved_lexical_record_ids', [])), family_reservation_checks=seq['checks_count'], family_reservation_passed=seq['passed_count'], modalities=measures, per_entry=coverage['per_entry'], patterns=coverage['patterns'], publication_approved=False)
    summary['coverage_policy_version'] = scope.get('coverage_policy_version', 'authored-coverage-0.1.0')
    summary['production_phase'] = scope.get('production_phase', 'full_bank')
    summary['receptive_serving_policy'] = scope.get('receptive_serving_policy')
    summary['initial_primary_cycle_checks'] = primary['checks_count']
    summary['initial_primary_cycle_passed'] = primary['passed_count']
    summary['initial_primary_cycle_complete'] = primary['passed']
    write_json(root / 'reports/checkpoint.json', summary)
    issue_counts = dict(sorted(Counter(i['code'] for i in pub['issues'] if i.get('severity') == 'error').items()))
    gate = {'command': 'python tools/validate.py --publication', 'actual_exit_code': 0 if pub['mechanical_checks_passed'] and pub['coverage']['authored_scope_complete'] else 1, 'publication_approved': False, 'asset_count': len(assets), 'issue_counts': issue_counts, 'human_approvals': sum(f['human_approved'] for f in flags), 'scope_complete': bool(pub['coverage']['authored_scope_complete'] and not unresolved_inventory), 'meaning': 'Observational validator result; publication approval requires a separate decision.'}
    gate['family_reservation_complete'] = seq['passed']
    gate['family_resolution_complete'] = seq['family_resolution_complete']
    gate['scope_complete'] = gate['scope_complete'] and seq['passed']
    if not seq['passed']:
        gate['actual_exit_code'] = 1
    write_json(root / 'reports/publication-gate.json', gate)
    lines = ['# Coverage checkpoint', '', 'Counts are observational. Missing is based on authored slots; sense and pattern deficits are listed separately in checkpoint.json. Requirements are lower bounds while sense inventories remain unresolved.', '', '| Modality | Required | Authored | Mechanical | Model reviewed | Accepted draft | Human approved | Missing |', '|---|---:|---:|---:|---:|---:|---:|---:|']
    for kind, row in measures.items(): lines.append('| ' + kind + ' | ' + ' | '.join(str(row[k]) for k in ('required', 'authored', 'mechanical', 'model_reviewed', 'accepted_draft', 'human_approved', 'missing')) + ' |')
    lines.extend(['', f"Taught-sense family reservations: {seq['passed_count']}/{seq['checks_count']} passed. {len(unresolved)} entries have no taught sense allocation. Publication is not approved.", '', 'Model reviewed requires an independent record bound to the exact current content hash. Legacy model review observations are reported separately in checkpoint.json and do not contribute to this column or accepted drafts. See checkpoint.json for per-entry, per-sense and pattern evidence counts.'])
    lines.extend(['', f"Separate initial-primary diagnostic: {primary['passed_count']}/{primary['checks_count']} passed. This checks three receptive families per enabled modality; it does not establish the two replacement families or release readiness."])
    (root / 'reports/coverage.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(json.dumps({'assets': len(assets), 'remaining_entries': len(unresolved), 'missing_lower_bound': sum(row['missing'] for row in measures.values())}))

if __name__ == '__main__': main()
