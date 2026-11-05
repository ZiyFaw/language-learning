#!/usr/bin/env python3
"""Assemble this run's incomplete checkpoint; never writes canonical content.

Uses the pinned delivery format and family checker unchanged. Refuses to rebuild
once final ownership receipts exist. No linguistic approval is created here.
"""
import hashlib
import importlib.util
import json
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
B = Path(__file__).resolve().parent
C = next(p for p in B.parents if p.name == 'content')
R = C.parent
P = B / 'package'

def read(p):
    return json.loads(p.read_text(encoding='utf-8'))

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def write(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def rows(p):
    return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()]

def rp(p):
    return str(p.relative_to(R))

def resolve(name):
    return R / name if name.startswith('content/') else C / name

def main():
    if (B / 'final-receipts/ownership-final.json').exists():
        raise SystemExit('Final ownership receipt exists: preserve the delivered package unchanged.')
    config = read(B / 'checkpoint.json')
    ledger = read(B / 'ledger.json')
    assert not any(j.get('lease_state') == 'active' for j in ledger['jobs'])
    assert config['lesson_assets_authored'] == 0
    tables = {name: [] for name in ('lexicon', 'senses', 'patterns', 'pronunciations')}
    inventories = []
    for group in config['current_lexical_groups']:
        source = B / group['directory']
        report = B / group['review']
        reviewed = read(report)
        assert reviewed['all_reviewed_output_hashes_match_envelope'] is True
        for name, digest in reviewed['reviewed_output_hashes'].items():
            assert sha(resolve(name)) == digest, name
        for name in tables:
            source_file = source / (name + '.jsonl')
            assert reviewed['reviewed_output_hashes'][str(source_file.relative_to(C))] == sha(source_file)
            tables[name] += rows(source_file)
        for item in group['entries']:
            decision = next(d for d in reviewed['entry_decisions'] if d['entry_id'] == item['entry_id'])
            assert set(item['taught_sense_ids']) == set(decision['taught_sense_ids'])
            if item['finalized']:
                assert decision['decision'] == 'frozen_for_draft' and decision['inventory_finalized'] is True
                assert set(item['taught_sense_ids']) == set(decision['frozen_sense_ids'])
            inventories.append({
                'entry_id': item['entry_id'], 'supported_sense_ids': item['taught_sense_ids'],
                'taught_sense_ids': item['taught_sense_ids'], 'deferred_senses': [],
                'finalized': item['finalized'],
                'source_evidence': [{'path': rp(source / 'evidence-checks.json'), 'sha256': sha(source / 'evidence-checks.json')}],
                'review_evidence': [{'path': rp(report), 'sha256': sha(report)}],
            })
    expected_entries = set(config['entry_ids'])
    assert {x['id'] for x in tables['lexicon']} == expected_entries
    for name, data in tables.items():
        assert len({x['id'] for x in data}) == len(data)
        dest = B / 'current' / (name + '.jsonl')
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(''.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) + '\n' for x in data), encoding='utf-8')
    control = C / 'production/parallel'
    release = read(control / 'release.json')
    assignment = next(x for x in read(control / 'assignments.json')['assignments'] if x['assignment_id'] == config['assignment_id'])
    required_paths = [control / n for n in ('release.json', 'assignments.json', 'reservations.json', 'delivery.py', 'delivery.schema.json')]
    required_paths += [R / assignment['frozen_assignment'], C / 'tools/validate.py', C / 'schemas/asset.schema.json', C / 'tools/validate_sequences.py']
    deps = {rp(p): sha(p) for p in required_paths}
    pin_checks = []
    for env_path in sorted(B.rglob('assignment.json')):
        if P in env_path.parents:
            continue
        env = read(env_path)
        for name, digest in env['input_hashes'].items():
            source = resolve(name)
            actual = sha(source)
            assert actual == digest, (str(env_path), name)
            pin_checks.append({'assignment': rp(env_path), 'input': name, 'sha256': actual, 'passed': True})
            if not source.is_relative_to(B):
                deps[rp(source)] = actual
    write(B / 'evidence/checkpoint-input-audit.json', {'scope': 'Exact immutable assignment and review bindings; not asset or linguistic validation.', 'passed': True, 'checks_count': len(pin_checks), 'checks': pin_checks})
    write(B / 'ledger-at-delivery.json', ledger)
    uses = {}
    for p in sorted(B.rglob('*.jsonl')):
        if P in p.parents or (B / 'current') in p.parents or p.stem not in tables:
            continue
        for row in rows(p):
            uses.setdefault(row['id'], []).append({'path': rp(p), 'revision': row.get('revision'), 'entry_id': row.get('entry_id', row['id'])})
    write(B / 'id-uses.json', {'reservation_path': 'content/production/parallel/reservations.json', 'reservation_sha256': sha(control / 'reservations.json'), 'uses': uses, 'retired_before_freeze': [{'id': 's000708', 'mapped_to': 's000706', 'reuse_prohibited': True}], 'asset_ids_used': [], 'family_ids_used': [], 'note': 'Supported/taught inventories exclude unresolved candidates; every historical lexical ID use is retained. No independently calculated global next ID.'})
    modspec = importlib.util.spec_from_file_location('pinned_sequences', C / 'tools/validate_sequences.py')
    module = importlib.util.module_from_spec(modspec)
    modspec.loader.exec_module(module)
    selected = [{'id': sid, 'curriculum_status': 'taught_draft'} for i in inventories for sid in i['taught_sense_ids']]
    for key, primary in [('initial-primary', True), ('full-reserve', False)]:
        result = module.check(selected, [], {'version': 'empty-owned-checkpoint', 'edges': []}, [], primary_only=primary)
        assert result['checks_count'] == 15 * len(selected) and result['passed_count'] == 0 and result['passed'] is False
        result['checkpoint_scope'] = 'Selected scoped or frozen objectives, zero lesson assets; unfinalized entry inventories remain separately blocked.'
        result['tool_sha256'] = sha(C / 'tools/validate_sequences.py')
        write(B / ('evidence/families-' + key + '.json'), result)
    kinds = {'listening': 3, 'reading': 3, 'speaking': 3, 'writing': 3, 'introduction': 1}
    quantities = []
    for i in inventories:
        for sid in i['taught_sense_ids']:
            for kind, count in kinds.items():
                count += sum(x['quantity'] for x in release['extra_requirements'] if (x['entry_id'], x['sense_id'], x['type']) == (i['entry_id'], sid, kind))
                quantities.append({'entry_id': i['entry_id'], 'sense_id': sid, 'type': kind, 'required': count, 'authored': 0, 'mechanically_valid': 0, 'model_reviewed': 0, 'accepted_draft': 0, 'remaining': count})
    required = sum(q['required'] for q in quantities)
    assert required == config['selected_initial_asset_requirement']
    if P.exists():
        shutil.rmtree(P)  # Only this run's generated, not-yet-delivered package.
    payload = P / 'files'
    payload.mkdir(parents=True)
    inventory = []
    for p in sorted(B.rglob('*')):
        if not p.is_file() or P in p.parents or (B / 'final-receipts') in p.parents or '__pycache__' in p.parts or p == B / 'ledger.json':
            continue
        assert not p.is_symlink()
        name = rp(p)
        destination = payload / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, destination)
        kind = 'lexical' if p.parent == B / 'current' else 'evidence'
        if p.name == 'review.json':
            kind = 'review'
        inventory.append({'path': name, 'sha256': sha(p), 'kind': kind})
    manifest = {
        'version': '1.0', 'assignment_id': config['assignment_id'], 'author_identity': ledger['run_id'] + '/lead-checkpoint-coordinator',
        'status': 'incomplete', 'dependencies': deps, 'files': inventory,
        'lexical_deltas': {name: rp(B / 'current' / (name + '.jsonl')) for name in tables},
        'assets': None, 'annotations': [], 'family_links': None, 'reviews': [], 'lineage': [], 'mechanical_checks': [],
        'sense_inventory': inventories,
        'progress': {'required': required, 'authored': 0, 'mechanically_valid': 0, 'model_reviewed': 0, 'accepted_draft': 0, 'initial_primary_ready': False, 'full_reserve_ready': False},
        'blocked': config['blockers'], 'remaining': config['remaining'], 'restart': config['restart'],
        'ownership': {'release_id': release['release_id'], 'release_commit': config['release_commit'], 'run_id': ledger['run_id'], 'claim_commit': ledger['claim_commit'], 'token_sha256': config['token_sha256']},
        'frozen_author_assignments': [], 'quantities': quantities, 'canonical_coverage': 0,
        'family_readiness': {'initial_primary': {'structurally_ready': False, 'ready': False}, 'full_reserve': {'structurally_ready': False, 'ready': False}},
    }
    write(P / 'delivery.json', manifest)
    print(json.dumps({'package': str(P), 'required': required, 'authored': 0, 'files': len(inventory), 'input_bindings_checked': len(pin_checks), 'family_checks_per_gate': 15 * len(selected), 'delivery_sha256': sha(P / 'delivery.json')}))

if __name__ == '__main__':
    main()
