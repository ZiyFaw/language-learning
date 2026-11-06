"""One bounded semantic repair; writes only new owned artifacts, no approval."""
from pathlib import Path
import copy
import datetime
import hashlib
import json
import sys

ROOT = Path('/workspace/mandarin-starter-v2-d9ee1b41')
sys.path.insert(0, str(ROOT / 'content/production/starter'))
import starter as s

BASE = ROOT / 'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'
PACKET = BASE / 'packets/REPAIR-634-v2-1.json'
OWN = BASE / 'repairs/REPAIR-634-v2-1'
FIRST_RECORDED_WORK_AT = '2026-11-06T11:12:41.392160Z'

def rel(path):
    return str(path.relative_to(ROOT))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

packet = s.read(PACKET)
row = packet['items'][0]
job = row['job']
inputs = {name: ROOT / row[name] for name in ('bundle_path', 'semantic_path', 'review_path')}
for name, key in [('bundle_path', 'bundle_sha256'), ('semantic_path', 'semantic_sha256'), ('review_path', 'review_sha256')]:
    assert sha(inputs[name]) == row[key], name
protected = list(inputs.values()) + [PACKET, BASE / 'objectives/frozen/e000634.json',
    ROOT / 'content/specifications/product.md', ROOT / 'content/production/starter/guide-1.0.md',
    ROOT / 'content/production/starter/README.md', ROOT / 'content/production/starter/starter.py',
    ROOT / 'content/production/starter/receptive-directions-v1.json', ROOT / 'content/tools/field_coverage.py']
before_hashes = {rel(p): sha(p) for p in protected}
old = s.read(inputs['bundle_path'])
source = s.read(inputs['semantic_path'])
assert not s.validate_bundle(old)
assert s.assemble(old['objective'], old['job'], source)['assets'] == old['assets']
assert s.read(BASE / 'objectives/frozen/e000634.json') == old['objective']
assert s.digest({k: old[k] for k in ('objective', 'job', 'assets')}) == job['predecessor_sha256']

semantic = copy.deepcopy(source)
p = semantic['writing']['payload']
p['usage_guidance']['2'] = 'Natural photograph-as-evidence subject + 证明 + the supplied affirmative 有 claim, with correct target sense, construction and register. A missing or defective separate reason alone does not lower this score.'
p['common_failures'][0] = 'Omitting the required reason gives content 0. The otherwise correct target-only response “这张照片证明以前这里有一座桥。” receives content 0 and usage 2; feedback asks the learner to add a reason connecting the photograph’s date and site to the historical claim.'
p['common_failures'].append('Score the two dimensions independently. A reason-placement or reason-grammar problem affects content if it obscures the reasoning; unrelated grammar receives feedback. It affects usage only if it changes or obscures the target sense or construction, or makes the target register inappropriate.')

def differences(a, b, path=()):
    if isinstance(a, dict) and isinstance(b, dict):
        return sum((differences(a.get(k), b.get(k), path + (k,)) for k in sorted(set(a) | set(b))), [])
    if isinstance(a, list) and isinstance(b, list):
        return sum((differences(a[i] if i < len(a) else None, b[i] if i < len(b) else None, path + (i,)) for i in range(max(len(a), len(b)))), [])
    return [] if a == b else [{'path': list(path), 'before': a, 'after': b}]

changes = differences(source, semantic)
assert [c['path'] for c in changes] == [
    ['writing', 'payload', 'common_failures', 0],
    ['writing', 'payload', 'common_failures', 3],
    ['writing', 'payload', 'usage_guidance', '2'],
]
semantic_path = ROOT / row['output']
s.save(semantic_path, semantic)
saved_semantic = s.read(semantic_path)
assert saved_semantic == semantic
# Required check operates on saved source bytes and the exact pinned predecessor.
revised = s.revise(s.read(inputs['bundle_path']), job, saved_semantic)
errors = s.validate_bundle(revised)
assert not errors, errors
dry_path = OWN / 'e000634-dry-revised-r2.json'
s.save(dry_path, revised)
saved_revised = s.read(dry_path)
saved_errors = s.validate_bundle(saved_revised)
assert not saved_errors, saved_errors
assert saved_revised == s.revise(s.read(inputs['bundle_path']), job, s.read(semantic_path))
assert len(saved_revised['assets']) == 5 and all(a['revision'] == 2 for a in saved_revised['assets'])
assert saved_revised['objective'] == old['objective']
assert saved_revised['history'] == old['history'] + [{k: old[k] for k in ('objective', 'job', 'assets')}]
assert saved_revised['audits'] == old['audits'] and saved_revised['flags'] == old['flags']
for kind in ('introduction', 'listening', 'reading', 'speaking'):
    assert saved_semantic[kind] == source[kind]
for kind in s.TYPES:
    prior = next(a for a in old['assets'] if a['type'] == kind)
    after = next(a for a in saved_revised['assets'] if a['type'] == kind)
    assert prior['id'] == after['id'] and prior['content_family_id'] == after['content_family_id']
    assert prior['tokens'] == after['tokens'] and prior['field_annotations'] == after['field_annotations']
    if kind != 'writing':
        assert all(prior[k] == after[k] for k in prior if k not in ('revision', 'lineage', 'provenance'))
assert all(sha(ROOT / p) == h for p, h in before_hashes.items())

checks = {
    'packet_and_exact_input_hashes_match': True,
    'source_reproduces_all_five_current_assets_exactly': True,
    'saved_semantic_sha256': sha(semantic_path),
    'saved_byte_method': 'starter.read(saved semantic-r2) -> starter.revise(exact pinned current, repair job, saved semantic) -> starter.validate_bundle; save dry r2 -> read -> validate_bundle -> equality with fresh saved-byte revise',
    'revise_validate_bundle_errors': errors,
    'saved_dry_bundle_validate_bundle_errors': saved_errors,
    'all_five_revisions': {a['id']: a['revision'] for a in saved_revised['assets']},
    'r2_bindings': s.bindings(saved_revised),
    'frozen_objective_stable_ids_families_and_exact_directions_preserved': True,
    'all_canonical_and_field_annotations_identical_to_predecessor': True,
    'other_four_semantic_modules_identical_to_source': True,
    'other_four_assets_equal_except_revision_lineage_and_repair_provenance': True,
    'reference_and_bilingual_tasks_unchanged': True,
    'hidden_help_metadata_preserved': True,
    'original_and_flagged_audits_preserved_exactly': True,
    'predecessor_snapshot_and_flags_preserved_exactly': True,
    'protected_files_sha256_unchanged': before_hashes,
    'independent_review_performed_by_repairer': False,
}
validation_path = OWN / 'e000634-validation-r2.json'
s.save(validation_path, checks)
handoff = {
    'job_id': packet['job_id'], 'worker_identity': packet['job_id'], 'role': packet['role'],
    'requested_model': packet['requested_model'], 'actual_model': None,
    'actual_model_limitation': 'Runtime did not expose a routed model identifier; requested model is not attested.',
    'reasoning_effort': 'high', 'first_recorded_work_at': FIRST_RECORDED_WORK_AT,
    'timing_basis': 'First recorded shell UTC timestamp during this repair; earlier read duration was not measured.',
    'completed_at': datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00', 'Z'),
    'attempt': 1, 'repair_limit': 1, 'profile': packet['profile'], 'template_id': packet['template_id'],
    'release_commit': packet['release_commit'], 'packet_path': rel(PACKET), 'packet_sha256': sha(PACKET),
    'input_bindings': {name: {'path': rel(path), 'sha256': sha(path)} for name, path in inputs.items()},
    'objective_sha256': s.objective_hash(old['objective']), 'job': job,
    'predecessor_sha256': job['predecessor_sha256'],
    'semantic_outputs': [{'entry_id': row['entry_id'], 'path': rel(semantic_path), 'sha256': sha(semantic_path), 'revision': 2}],
    'owned_artifacts': [{'path': rel(path), 'sha256': sha(path)} for path in [Path(__file__), dry_path, validation_path]],
    'actual_changes': changes,
    'mechanical_validation': checks,
    'independent_dimension_examples': [
        {'response': '这张照片证明以前这里有一座桥。', 'content': 0, 'usage': 2, 'basis': 'Exact natural target sentence; required separate reason is absent. Feedback asks for date-and-site reasoning.'},
        {'response': '这张照片证明以前这里有一座桥。因为照片的日期是一九八〇年。', 'content': 1, 'usage': 2, 'basis': 'Natural target sentence; date-only reason is thin because the site link is absent.'},
        {'response': source['writing']['text'], 'content': 2, 'usage': 2, 'basis': 'Unchanged hidden reference supplies the target frame and date-and-site reason.'},
    ],
    'reason_scope_and_feedback': 'The separate 因为 sentence justifies using the photograph as evidence for historical bridge existence; it does not explain bridge construction. Missing reason remains content 0, thin reason content 1. Reason placement/grammar affects content only when it obscures reasoning, while unrelated grammar receives feedback; usage changes only for target sense, construction or register defects.',
    'target_dependency_evidence': {
        'receptive_text_and_question_unchanged': True,
        'tested_distinction': 'The same record establishes, merely repeats, or questions the same six-book crate claim.',
        'masking_check': 'Without 证明 the date, crate number, signature and colleague reading the record do not settle that relation or independently verify six books. All options hold the record and claim constant.',
        'hidden_help': 'Target gloss, full passage translation and explanation remain post_submission_only; showing them makes the attempt assisted meaning practice. No renderer was inspected.',
    },
    'preserved_evidence': 'Exact predecessor snapshot, both original/flagged-case audit artifacts, all flags, frozen objective, original/source/report bytes, IDs/families/directions, annotations and hidden reference retained. Old audit findings bind r1 and are not approval of r2.',
    'remaining_uncertainties': ['Fresh independent full-five recheck of the repaired pack is required; this repairer supplied no audit or approval.', 'Downstream renderer enforcement of hidden-help boundaries remains unverified; no audio, human editorial or publication approval is claimed.'],
    'status': 'one_bounded_repair_saved_mechanically_validated_pending_fresh_independent_recheck',
    'independent_approval': False,
    'stop_state': 'Handoff only; no current, ledger, shared, predecessor, review, Git, remote or second-repair edits.',
}
s.save(ROOT / packet['handoff_path'], handoff)
print(json.dumps({'semantic_path': rel(semantic_path), 'semantic_sha256': sha(semantic_path), 'handoff_path': packet['handoff_path'], 'handoff_sha256': sha(ROOT / packet['handoff_path']), 'r2_revisions': checks['all_five_revisions'], 'validate_bundle_errors': saved_errors, 'changed_fields': [c['path'] for c in changes]}, ensure_ascii=False))
