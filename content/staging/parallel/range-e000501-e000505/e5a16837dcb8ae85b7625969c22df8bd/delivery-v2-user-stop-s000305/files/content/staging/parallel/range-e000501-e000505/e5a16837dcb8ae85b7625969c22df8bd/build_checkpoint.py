#!/usr/bin/env python3
"""Assemble this run's incomplete checkpoint; never modify shared content."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parent
REPO = BASE.parents[4]
CONTENT = REPO / 'content'
RUN = BASE.name
AID = BASE.parent.name
RELEASE = '4b74a99aa07b5ddd8ff6ea357b440bb352835ad8'
PREFIX = 'range501-505-e5a16837-'
ENTRIES = [f'e{x:06d}' for x in range(501, 506)]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def load(p):
    return json.loads(p.read_text())

def rows(p):
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]

def write(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def rel(p):
    return p.relative_to(REPO).as_posix()

def content_rel(p):
    return p.relative_to(CONTENT).as_posix()

def evidence(p):
    return {'path': rel(p), 'sha256': sha(p)}

def main():
    assert (REPO / 'content/production/parallel/release.json').is_file()
    now = datetime.now(timezone.utc).isoformat()
    release = load(CONTENT / 'production/parallel/release.json')
    reservation = next(x for x in load(CONTENT / 'production/parallel/reservations.json')['reservations'] if x['assignment_id'] == AID)
    pools = {x['entry_id']: x for x in reservation['entry_pools']}
    lexical_rows = {k: [] for k in ('lexicon', 'senses', 'patterns', 'pronunciations')}
    decisions = {}
    review_by_entry = {}
    review_receipts = []
    for suffix in ('lex501503', 'lex502'):
        author_dir = BASE / (PREFIX + suffix)
        review_dir = BASE / (PREFIX + 'review' + suffix)
        report_path = review_dir / 'review.json'
        report = load(report_path)
        assert report['all_reviewed_output_hashes_match_envelope'] is True
        assert report['procedural_independence']['reviewer'] != report['procedural_independence']['author']
        for name, digest in report['reviewed_output_hashes'].items():
            assert sha(CONTENT / name) == digest, name
        for decision in report['entry_decisions']:
            assert decision['decision'] == 'frozen_for_draft', decision
            assert decision['inventory_finalized'] is True, decision
            decisions[decision['entry_id']] = decision
            review_by_entry[decision['entry_id']] = report_path
        for table in lexical_rows:
            lexical_rows[table].extend(rows(author_dir / (table + '.jsonl')))
        review_receipts.append(evidence(report_path))
    assert set(decisions) == {'e000501', 'e000502', 'e000503'}
    senses = sorted(lexical_rows['senses'], key=lambda r: r['id'])
    assert len(senses) == 5
    for table, key in [('senses', 'sense_ids'), ('patterns', 'pattern_ids'), ('pronunciations', 'pronunciation_ids')]:
        ids = [r['id'] for r in lexical_rows[table]]
        assert len(ids) == len(set(ids))
        for row in lexical_rows[table]:
            assert row['id'] in pools[row['entry_id']][key]
    for row in senses:
        assert row['id'] in decisions[row['entry_id']]['frozen_sense_ids']

    # Stage reviewed records as original evidence only. No author envelope is
    # invented merely to get the integrator to import lexical rows.
    write(BASE / 'id-usage.json', {
        'release_commit': RELEASE, 'run_id': RUN,
        'reservation': evidence(CONTENT / 'production/parallel/reservations.json'),
        'entries': [{
            'entry_id': eid,
            'reserved_ids': {k: pools[eid][k] for k in ('sense_ids', 'pattern_ids', 'pronunciation_ids', 'asset_ids', 'family_ids')},
            'used_sense_ids': [r['id'] for r in lexical_rows['senses'] if r['entry_id'] == eid],
            'used_pattern_ids': [r['id'] for r in lexical_rows['patterns'] if r['entry_id'] == eid],
            'used_pronunciation_ids': [r['id'] for r in lexical_rows['pronunciations'] if r['entry_id'] == eid],
            'used_asset_ids': [], 'used_family_ids': [],
            'use_status': 'independently_reviewed_lexical_evidence' if eid in decisions else 'not_allocated_to_local_job',
        } for eid in ENTRIES],
        'central_reservations_changed': False, 'pool_exhaustion': [],
    })

    sys.path.insert(0, str(CONTENT / 'tools'))
    from validate_sequences import check
    canonical_assets = [a for p in sorted((CONTENT / 'batches').rglob('assets.jsonl')) for a in rows(p)]
    assert not any(a.get('entry_id') in ENTRIES for a in canonical_assets)
    links = load(CONTENT / 'manifests/family-links.json')
    readiness = {
        'created_at': now, 'scope': [s['id'] for s in senses],
        'owned_authored_assets': 0,
        'method': 'Unchanged validate_sequences.check called in memory with canonical assets/family links and the exact independently reviewed owned sense rows; no global report writes.',
        'validator': evidence(CONTENT / 'tools/validate_sequences.py'),
        'family_manifest': evidence(CONTENT / 'manifests/family-links.json'),
        'initial_primary': check(senses, canonical_assets, links, primary_only=True),
        'full_reserve': check(senses, canonical_assets, links, primary_only=False),
        'unresolved_entry_inventories': ['e000504', 'e000505'],
        'actual_prior_exposure_history': None,
    }
    for k in ('initial_primary', 'full_reserve'):
        assert readiness[k]['checks_count'] == 75
        assert readiness[k]['passed_count'] == 0
        assert readiness[k]['passed'] is False
    write(BASE / 'family-readiness.json', readiness)

    quantities = []
    for sense in senses:
        for kind, count in [('listening', 3), ('reading', 3), ('speaking', 3), ('writing', 3), ('introduction', 1)]:
            quantities.append({'entry_id': sense['entry_id'], 'sense_id': sense['id'], 'type': kind, 'required': count, 'authored': 0, 'mechanically_valid': 0, 'model_reviewed': 0, 'accepted_draft': 0, 'remaining': count})
    known = sum(q['required'] for q in quantities)
    assert known == 65
    summary = {
        'release_commit': RELEASE, 'run_id': RUN, 'assignment_id': AID,
        'state': 'blocked_incomplete_checkpoint', 'observed_at': now,
        'entries': [{'entry_id': eid, 'form': form, 'source_rank': 521 + n, 'teaching_order_rank': 500 + n,
                     'lexical_inventory_reviewed': eid in decisions, 'initial_written_scope_complete': False,
                     'taught_sense_ids': decisions.get(eid, {}).get('frozen_sense_ids', [])}
                    for n, (eid, form) in enumerate(zip(ENTRIES, ['具有', '学', '实现', '怎样', '据']))],
        'lexical': {'entries_researched': 3, 'independently_reviewed_common_inventories': 3,
                    'frozen_objectives': 5, 'patterns': len(lexical_rows['patterns']),
                    'pronunciations': len(lexical_rows['pronunciations']), 'review_receipts': review_receipts,
                    'all_selected_source_glosses_accounted': True, 'human_approved': 0},
        'written_assets': {'required_for_frozen_objectives': known, 'remaining_for_frozen_objectives': known,
                           'unresearched_entry_minimum': 26, 'assignment_minimum_remaining': known + 26,
                           'exact_assignment_total': None,
                           'exact_total_note': 'Final taught sense inventories for 怎样 and 据 are unresolved; 91 is a lower bound, not a final quota.',
                           'authored': 0, 'mechanically_valid': 0, 'independently_model_reviewed': 0,
                           'accepted_draft': 0, 'human_approved': 0, 'integrated': 0, 'published': 0},
        'readiness': {'initial_primary': False, 'full_reserve': False, 'application_ready': False, 'publishable': False},
        'blocking_findings': ['IDENTITY-001'],
        'nonblocking_tool_limitation': 'PATH-001 is limited to production_packets CLI. Use the release-documented coordinator blind/answers/reveal process at original owned paths; no shared helper change is required for that workaround.',
        'cohort_rule': 'Do not open 504–505 until 501–503 initial draft scope is complete. First-cohort research is preserved; lesson production remains blocked by delivery provenance.',
        'package_semantics': 'Checkpoint evidence only. lexical_deltas and assets are null; the independently reviewed original lexical records and freezes are preserved in files as evidence. This manifest is not an integration candidate; update_scope would require taught lexical rows in canonical state.',
        'out_of_scope_changes': [], 'usage': None, 'monetary_cost': None,
        'audio_produced': False, 'canonical_coverage_delta': 0,
    }
    write(BASE / 'checkpoint-summary.json', summary)

    source = CONTENT / 'production/parallel/inputs/range-e000501-e000505.json'
    inventory = [{
        'entry_id': eid, 'supported_sense_ids': decisions.get(eid, {}).get('frozen_sense_ids', []),
        'taught_sense_ids': decisions.get(eid, {}).get('frozen_sense_ids', []),
        'deferred_senses': [], 'finalized': eid in decisions,
        'source_evidence': [evidence(source)],
        'review_evidence': [evidence(review_by_entry[eid])] if eid in review_by_entry else [],
    } for eid in ENTRIES]
    deps = dict(release['input_hashes'])
    for name in ['content/production/parallel/release.json', 'content/production/parallel/assignments.json', 'content/production/parallel/reservations.json', 'content/production/parallel/frozen/range-e000501-e000505.json', 'content/tools/validate.py', 'content/schemas/asset.schema.json']:
        deps[name] = sha(REPO / name)
    # Every consumed envelope pin is either copied under its unchanged original
    # path or is an exact immutable repository dependency.
    pin_receipts = []
    for p in sorted(BASE.rglob('assignment*.json')):
        if 'delivery' in p.relative_to(BASE).parts:
            continue
        job = load(p)
        for name, digest in job.get('input_hashes', {}).items():
            full = REPO / name if name.startswith('content/') else CONTENT / name
            assert sha(full) == digest, (p, name)
            if not full.is_relative_to(BASE):
                deps[rel(full)] = digest
        pin_receipts.append({'path': rel(p), 'sha256': sha(p), 'input_count': len(job.get('input_hashes', {})), 'passed': True})
    for name, digest in deps.items():
        assert sha(REPO / name) == digest, name
    write(BASE / 'checkpoint-checks.json', {
        'observed_at': now, 'assignment_pin_checks': pin_receipts,
        'lexical_review_output_bindings': 'passed', 'reserved_lexical_ids': 'passed',
        'reviewed_sense_count': len(senses), 'reviewed_pattern_count': len(lexical_rows['patterns']),
        'duplicate_owned_ids': [], 'asset_checks_applicable': False,
        'asset_checks_note': 'No lesson assets exist; lexical and package checks are not asset mechanical validation.',
    })
    claim = load(BASE / 'claim.json')
    owner = claim['ledger']['claims'][AID]
    manifest = {
        'version': '1.0', 'assignment_id': AID, 'author_identity': RUN + '-lead-checkpoint',
        'status': 'incomplete', 'dependencies': deps, 'files': [],
        'lexical_deltas': {k: None for k in lexical_rows}, 'assets': None,
        'annotations': [], 'family_links': None, 'reviews': [], 'lineage': [], 'mechanical_checks': [],
        'sense_inventory': inventory,
        'progress': {'required': known, 'authored': 0, 'mechanically_valid': 0, 'model_reviewed': 0,
                     'accepted_draft': 0, 'initial_primary_ready': False, 'full_reserve_ready': False},
        'blocked': [
            {'id': 'IDENTITY-001', 'severity': 'blocking',
             'finding': 'The pinned delivery validator requires every asset-author envelope to equal a single package author_identity. The required separate actual author workers across bounded unrelated batches cannot be represented honestly in one complete assignment package.',
             'next_action': 'Integration owner must provide a reviewed common author-provenance resolution or versioned additive amendment. Preserve the original release and consumed hashes; reconcile explicitly before lesson dispatch. See protocol-review/proposal-addendum.md and protocol-adjudication.json.'},
            *[{'id': eid, 'severity': 'blocking', 'finding': 'Whole-entry common sense inventory has not been researched or independently reviewed; no objective or lesson asset is claimed.',
               'next_action': 'After IDENTITY-001 is resolved and cohort 501–503 is completed, use the reserved pool for this entry, perform pinned lexical research and fresh independent review, freeze objectives, then author the full per-sense scope.'} for eid in ['e000504', 'e000505']],
        ],
        'remaining': ['65 written assets for five independently reviewed objectives: 15 listening, 15 reading, 15 speaking, 15 writing and 5 introductions; all remain unauthored.',
                      '怎样 e000504 and 据 e000505 need lexical research and independent review, then at least 26 more written assets. Assignment remaining lower bound is 91; exact total awaits these inventories.',
                      'All lesson annotation, mechanical validation, independent asset review, acceptance and family checks remain. No canonical integration, human approval, audio or publication occurred.'],
        'restart': load(BASE / 'restart.json')['commands'],
        'ownership': {'release_id': release['release_id'], 'release_commit': RELEASE, 'run_id': RUN,
                      'claim_commit': claim['sha'], 'token_sha256': owner['token_sha256']},
        'frozen_author_assignments': [], 'quantities': quantities, 'canonical_coverage': 0,
        'family_readiness': {k: {'structurally_ready': False, 'ready': False} for k in ('initial_primary', 'full_reserve')},
    }
    package = BASE / 'delivery'
    if package.exists():
        shutil.rmtree(package)
    package.mkdir()
    excluded = {'delivery', '__pycache__'}
    for p in sorted(BASE.rglob('*')):
        if not p.is_file() or any(x in excluded for x in p.relative_to(BASE).parts):
            continue
        if p.name in ('delivery-validation.json', 'ownership-final.json', 'final-receipt.json'):
            continue
        dest = package / 'files' / rel(p)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dest)
        manifest['files'].append({'path': rel(p), 'sha256': sha(p), 'kind': 'evidence'})
    write(package / 'delivery.json', manifest)
    sys.path.insert(0, str(CONTENT / 'production/parallel'))
    from delivery import validate
    errors = validate(package, REPO)
    write(BASE / 'delivery-validation.json', {'command': f'python content/production/parallel/delivery.py {rel(package)} --repo .',
          'delivery_sha256': sha(package / 'delivery.json'), 'validator': evidence(CONTENT / 'production/parallel/delivery.py'),
          'schema': evidence(CONTENT / 'production/parallel/delivery.schema.json'),
          'status': 'passed' if not errors else 'failed', 'errors': errors, 'checked_at': now,
          'interpretation': 'Valid incomplete checkpoint package only; not canonical integration, asset acceptance, human approval or publication.'})
    print(json.dumps({'files': len(manifest['files']), 'required_frozen': known, 'assignment_minimum_remaining': known + 26,
                      'delivery_sha256': sha(package / 'delivery.json'), 'validation_errors': errors}))
    if errors:
        raise SystemExit(1)

if __name__ == '__main__':
    main()
