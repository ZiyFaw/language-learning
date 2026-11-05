"""Round 1 local lexical pattern repair; writes only this repair directory."""
import copy
import hashlib
import json
import subprocess
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[4]
A = json.loads((JOB / 'assignment.json').read_text())
I = json.loads((JOB / 'inputs.json').read_text())
H = lambda b: hashlib.sha256(b).hexdigest()

def verify_inputs():
    for p, expected in A['input_hashes'].items():
        actual = H((ROOT / p).read_bytes())
        if actual != expected:
            raise SystemExit(f'Pinned hash mismatch; repair stopped: {p}; expected {expected}; actual {actual}')

verify_inputs()
assert sys.version_info[:2] == (3, 12)
PREDECESSOR = ROOT / I['predecessor_patterns']
old_file = PREDECESSOR.read_bytes()
old_lines = old_file.splitlines(keepends=True)
assert len(old_lines) == 5 and all(x.endswith(b'\n') for x in old_lines)
originals = [json.loads(x) for x in old_lines]
assert {x['id'] for x in originals} == set(A['pattern_ids'])

explanations = {
'p000762': {
    'scope': 'Only a simple single clause with one explicit person subject and the object 自己, or the ordinary noun object 情绪. Embedded clauses, long-distance reference and ambiguous omitted subjects are outside this exception.',
    'explanation_en': 'In subject + 控制 + 自己, 自己 means that same subject: the person who does the controlling is also the person being restrained. In subject + 控制 + 情绪, 情绪 means emotions and is an ordinary noun object; it is not the reflexive pronoun.',
    'word_order': 'one explicit subject + 控制 + 自己; alternatively, one explicit subject + 控制 + 情绪',
    'construction_interpretation': 'For the 自己 branch, identify the single subject and connect 自己 back to that subject. The intended meaning is that this person restrains themself; it is not a second person being controlled.',
    'required_vocabulary_support': [{'form': '自己', 'gloss_en': 'oneself; in this restricted clause, the same person as the subject'}, {'form': '情绪', 'gloss_en': 'emotions'}],
    'application_rules': ['Use one overt, unambiguous subject in any later realized 自己 clause and explicitly identify that person as the referent of 自己 before practice.', 'Present the word order and the same-person relation explicitly; do not infer reflexive knowledge from g-svo.', 'Teach or gloss the subject word and all other realized non-target words. Do not generalize this local rule to reported speech, embedded clauses or long-distance reflexives.']
},
'p000763': {
    'scope': 'Only the affirmative frame subject + 把 + an identifiable object + 控制在 + an explicitly stated allowed range or upper limit. General 把 constructions, negation/modal placement and spatial 在 interpretations are outside this exception.',
    'explanation_en': '把 places the affected object before the verb: say who acts, then 把 and the identifiable thing being controlled, then 控制在 and the range or limit. In this frame, the expression after 在 gives the range or limit in which that object is kept. It does not give a physical location.',
    'word_order': 'subject + 把 + identifiable controlled object + 控制在 + stated range or limit',
    'construction_interpretation': 'The subject keeps the object within the stated bounds. 把 marks the following noun phrase as the affected object; 在 connects 控制 to the maintained bounds rather than to a place.',
    'required_vocabulary_support': [{'form': '把', 'gloss_en': 'marker placing the affected object before 控制 in this restricted frame'}, {'form': '控制在', 'gloss_en': 'keep within the following range or limit'}, {'form': 'quantity + 以内', 'gloss_en': 'within the stated quantity limit; the quantity and its unit must be given explicitly'}],
    'application_rules': ['Make the controlled object identifiable from the immediate context and show the position of that object between 把 and 控制在 before practice.', 'For an initial realized clause, use a single concrete quantity-and-unit upper limit followed by 以内. Explain 以内 as within that stated limit, and explicitly gloss the number, unit, object noun and all other non-target words.', 'Use a range only when its endpoints and any comparison expression are explicitly explained. Broader comparison constructions require separate grammar review; ordinary g-svo or locative 在 alone is insufficient.', 'Do not omit the stated bounds or replace them with a place name under this exception.']
},
'p000841': {
    'scope': 'Only a directly counted 男人 noun phrase in numeral + 个 + 男人 order; broader classifier choice, omission, collective expressions and plural morphology are outside this exception.',
    'explanation_en': '个 is the counting word, or classifier, placed between a numeral and 男人. Put the number first, 个 next and 男人 last. The whole phrase means that number of men; 男人 keeps the same written form when the number changes.',
    'word_order': 'numeral + 个 + 男人',
    'construction_interpretation': 'The numeral tells how many people, 个 links that number to the counted noun, and 男人 identifies the people as men. 个 is not an additional man, a plural ending, or a word meaning husband.',
    'required_vocabulary_support': [{'form': '个', 'gloss_en': 'classifier used between a numeral and the counted noun 男人'}, {'form': '一', 'gloss_en': 'one; the numeral in the existing proposed collocation 一个男人'}],
    'application_rules': ['Present the numeral–classifier–noun order and the classifier function explicitly before counting practice; do not assume knowledge of classifiers.', 'Explain the existing collocation 一个男人 as one man, identifying 一 as one, 个 as the classifier and 男人 as man. This is an editorial interpretation, not a source-quoted example sentence.', 'Gloss every numeral actually used and all other realized non-target words; do not infer number-word mastery from frequency or foundation membership.', 'Keep source citation ge4 and target citation nan2 ren2 unchanged. Their contextual tones, including any neutral-tone realization, remain unresolved; this scaffold adds no pronunciation rule or husband objective.']
}}

changes = []
new_lines = []
for line_number, (old, raw) in enumerate(zip(originals, old_lines), 1):
    pid = old['id']
    if pid not in I['affected_ids']:
        new_lines.append(raw)
        changes.append({'id': pid, 'changed': False, 'revision': old['revision'],
                        'predecessor_line_1_based': line_number,
                        'predecessor_record_sha256_utf8_without_newline': H(raw[:-1]),
                        'output_record_sha256_utf8_without_newline': H(raw[:-1]),
                        'preserved_byte_for_byte_including_newline': True})
        continue
    new = copy.deepcopy(old)
    assert old['revision'] == 1
    new['revision'] = 2
    new['lineage'] = {'supersedes': {'path': I['predecessor_patterns'], 'file_sha256': H(old_file),
                                    'record_id': pid, 'revision': 1, 'line_number_1_based': line_number,
                                    'record_sha256_utf8_without_newline': H(raw[:-1])},
                      'generator': 'ChatGPT', 'prompt_version': A['prompt_version'], 'job_id': A['job_id'],
                      'worker_identity': A['worker_identity'], 'repair_round': 1,
                      'review_dependency': {'path': I['review_path'], 'sha256': A['input_hashes'][I['review_path']]}}
    new['scaffold_rules']['grammar_policy'] = 'Before any future practice, present the explicit local explanation and apply its vocabulary and scope rules below. Existing prerequisite IDs still require teaching or scaffolding and never imply mastery. This local exception is a proposal pending independent review; it allocates no grammar ID and authorizes no lesson assets.'
    new['scaffold_rules']['local_grammar_exception'] = {
        'status': 'proposed_pending_independent_review', 'claim_type': 'editorial_interpretation',
        'source_support_boundary': 'Dictionary evidence remains unchanged. This explanation, syntax and construction interpretation are editorial judgments; no additional retrieved grammar evidence is claimed.',
        'new_grammar_ids': [], **explanations[pid]}
    new['unresolved_grammar'] = []
    if pid == 'p000762':
        new['constraints'].append('Within the restricted simple 自己 clause, 自己 refers to its one explicit subject; embedded and long-distance readings are excluded from this local proposal.')
    elif pid == 'p000763':
        new['constraints'].append('把 precedes the identifiable affected object, which is placed before 控制在; the following expression states maintained bounds, not a physical location.')
        new['evidence_scope'] = 'The source gives only to control. Word order, 把 syntax, range-complement interpretation, local scaffolding and use constraints are editorial proposals pending independent recheck; no new source-backed grammar claim or authoring approval is made.'
    else:
        new['constraints'].append('个 links the numeral with the counted 男人 noun: numeral + 个 + 男人 denotes that number of men, with 男人 unchanged for number. This local grammatical explanation is editorial.')
    assert new['source_refs'] == old['source_refs'] and new['source_evidence'] == old['source_evidence']
    for key in ['id', 'entry_id', 'sense_id', 'dataset_version', 'grammar_prerequisites', 'construction', 'status', 'human_review', 'claim_type', 'editorial_status', 'collocations']:
        assert new[key] == old[key], (pid, key)
    out = json.dumps(new, ensure_ascii=False, separators=(',', ':')).encode() + b'\n'
    new_lines.append(out)
    fields = {key: {'old': old.get(key), 'new': new.get(key)} for key in sorted(set(old) | set(new)) if old.get(key) != new.get(key)}
    assert set(fields) <= {'revision', 'lineage', 'constraints', 'scaffold_rules', 'unresolved_grammar', 'evidence_scope'}
    changes.append({'id': pid, 'changed': True, 'old_revision': 1, 'new_revision': 2,
                    'predecessor_path': I['predecessor_patterns'], 'predecessor_file_sha256': H(old_file),
                    'predecessor_line_1_based': line_number,
                    'predecessor_record_sha256_utf8_without_newline': H(raw[:-1]),
                    'output_record_sha256_utf8_without_newline': H(out[:-1]),
                    'changed_fields': fields})

(JOB / 'patterns.jsonl').write_bytes(b''.join(new_lines))
verify_inputs()
assert PREDECESSOR.read_bytes() == old_file
assert sum(c['changed'] for c in changes) == 3
assert [json.loads(x)['id'] for x in new_lines] == [x['id'] for x in originals]
for old, new in zip(old_lines, new_lines):
    obj = json.loads(new)
    if obj['id'] not in I['affected_ids']:
        assert new == old
    else:
        assert obj['revision'] == 2 and obj['human_review'] == 'pending'
        assert obj['scaffold_rules']['mastery_presumed'] is False
        assert obj['scaffold_rules']['local_grammar_exception']['new_grammar_ids'] == []
        assert obj['unresolved_grammar'] == []

meta = {k: A[k] for k in ['job_id', 'batch_id', 'role', 'worker_identity', 'dataset_version', 'source_manifest_version', 'schema_version', 'prompt_version', 'validator_version']}
meta.update({'configured_model': A['model'], 'configured_reasoning_effort': A['reasoning_effort'],
             'actual_runtime_model': None, 'runtime_identity_limit': 'Exact runtime model and effort are not exposed; frozen configuration is recorded without claiming runtime attestation.',
             'assignment_path': str((JOB / 'assignment.json').relative_to(ROOT)), 'assignment_sha256': H((JOB / 'assignment.json').read_bytes()),
             'repair_round': 1})
issues = [
    {'id': 'REPAIR-LEX-506-508-I01', 'severity': 'major', 'affected_ids': I['affected_ids'],
     'evidence': 'Each repaired row contains scaffold_rules.local_grammar_exception with status proposed_pending_independent_review. This author repair cannot supply independent acceptance.',
     'next_action': 'Lead must freeze a new independent recheck packet bound to the exact repaired file hash; obtain reviewer judgment on these three rows before any use.'},
    {'id': 'REPAIR-LEX-506-508-I02', 'severity': 'blocking', 'affected_ids': ['e000508'],
     'evidence': I['review_path'] + ': husband/neutral-tone concern remains unresolved for whole-entry completion; current objective is man with nan2 ren2 only.',
     'next_action': 'Preserve the unresolved whole-entry dependency; add no husband or nan2 ren5 claims without separately permitted evidence and any necessary centrally allocated IDs.'},
    {'id': 'REPAIR-LEX-506-508-I03', 'severity': 'minor', 'affected_ids': ['p000841', 'pr000197', 'pr000217'],
     'evidence': 'Pinned pronunciation records and p000841 citation-tone constraint are unchanged; numeric pinyin does not settle contextual phonetics or audio.',
     'next_action': 'Keep contextual pronunciation unresolved for separate review; do not infer neutral-tone changes from this grammar repair.'}
]
checks = {'python_version': sys.version.split()[0], 'all_16_pinned_inputs_match_before_and_after': True,
          'original_patterns_file_unchanged': True, 'unchanged_rows_byte_identical_including_newline': ['p000761', 'p000842'],
          'changed_revisions': {'p000762': [1, 2], 'p000763': [1, 2], 'p000841': [1, 2]},
          'all_five_original_ids_and_order_preserved': True, 'source_citations_and_grammar_ids_unchanged': True,
          'exact_predecessor_hashes_bound': True, 'pattern_jsonl_parses': True,
          'self_review_or_freeze_claimed': False}
report = {**meta, 'status': 'repair_proposed_pending_independent_recheck', 'input_hashes': A['input_hashes'],
          'predecessor_patterns_path': I['predecessor_patterns'], 'predecessor_patterns_sha256': H(old_file),
          'repaired_patterns_sha256': H((JOB / 'patterns.jsonl').read_bytes()),
          'record_hash_convention': 'SHA-256 over each exact UTF-8 JSONL record without its terminating LF; unchanged byte identity also includes the LF.',
          'changes': changes, 'unchanged_dependency_hashes': {p: A['input_hashes'][p] for p in I['unchanged_dependencies']},
          'checks': checks, 'unresolved_issues': issues,
          'boundaries': {'lexical_sense_boundaries_changed': False, 'new_grammar_ids': [], 'lesson_assets_authored': False,
                         'human_review': 'pending', 'independent_review_performed_by_author': False,
                         'delivery_identity_defect': 'Lead reports a pinned delivery-identity defect; not investigated or repaired in this narrow assignment. This is research handoff work and gives no lesson-authoring authorization.'}}
(JOB / 'repair-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
outputs = {name: {'sha256': H((JOB / name).read_bytes()), 'bytes': (JOB / name).stat().st_size} for name in ['patterns.jsonl', 'repair-report.json', 'repair.py']}
handoff = {**meta, 'status': 'repair_proposed_pending_independent_recheck', 'input_hashes': A['input_hashes'],
           'outputs': outputs, 'changed_pattern_ids': I['affected_ids'], 'byte_identical_pattern_ids': ['p000761', 'p000842'],
           'checks': checks, 'unresolved_issues': issues, 'research_handoff_only': True, 'lesson_authoring_authorized': False,
           'next_action': 'Lead: freeze exact output hashes in an independent repair-recheck envelope. Preserve original immutable outputs, whole-entry 男人 dependencies and delivery-identity block; do not begin lesson authoring from this handoff.'}
(JOB / 'handoff.json').write_text(json.dumps(handoff, ensure_ascii=False, indent=2) + '\n')
for name in ['repair-report.json', 'handoff.json']:
    p = subprocess.run([sys.executable, '-m', 'json.tool', str(JOB / name)], capture_output=True)
    assert p.returncode == 0, p.stderr
verify_inputs()
for name, info in outputs.items():
    assert H((JOB / name).read_bytes()) == info['sha256']
print(json.dumps({'outputs': outputs, 'handoff_sha256': H((JOB / 'handoff.json').read_bytes()), 'checks': checks}, indent=2))
