"""Job-local lexical proposal authoring; Python 3.12, standard library only."""
import copy
import gzip
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[4]
ASSIGNMENT = json.loads((JOB / 'assignment.json').read_text())
INPUTS = json.loads((JOB / 'inputs.json').read_text())
D = ASSIGNMENT['dataset_version']
SRC = 'cedict-20261103'
SNAPSHOT = ROOT / INPUTS['source_snapshot']
sha = lambda b: hashlib.sha256(b).hexdigest()
verified = []
for relative, expected in ASSIGNMENT['input_hashes'].items():
    actual = sha((ROOT / relative).read_bytes())
    assert actual == expected, (relative, expected, actual)
    verified.append({'path': relative, 'expected_sha256': expected, 'actual_sha256': actual, 'matched': True})
raw = gzip.decompress(SNAPSHOT.read_bytes())
rows = raw.decode('utf-8').splitlines()
assert sha(raw) == '13d0d4cdf42e4a8ca840a376ede5df75bf4fdfa0e991a7d7653d45e65c2080b1'
artifact_hash = sha(SNAPSHOT.read_bytes())

def ev(n):
    row = rows[n-1]
    return {'source_id': SRC, 'artifact_sha256': artifact_hash, 'line_number_1_based': n,
            'line_text': row, 'line_sha256_utf8_without_newline': sha(row.encode())}

exact = {}
for entry in INPUTS['entries']:
    candidate = entry['lexical_candidates'][0]
    assert rows[candidate['source_line']-1] == candidate['source_row']
    assert sha(candidate['source_row'].encode()) == candidate['row_sha256']
    headword_rows = [i for i, r in enumerate(rows, 1) if not r.startswith('#') and len(r.split()) >= 2 and r.split()[1] == entry['canonical_form']]
    assert headword_rows == [candidate['source_line']]
    exact[entry['id']] = ev(candidate['source_line'])

def base(identifier, entry_id):
    return {'id': identifier, 'entry_id': entry_id, 'dataset_version': D, 'revision': 1,
            'source_refs': [SRC], 'source_evidence': [exact[entry_id]], 'status': 'draft', 'human_review': 'pending',
            'lineage': {'supersedes': None, 'generator': 'ChatGPT', 'prompt_version': ASSIGNMENT['prompt_version'], 'job_id': ASSIGNMENT['job_id']}}

def claim(value, entry_id, kind, field='gloss', notes=None):
    item = {'value': value, 'claim_type': kind,
            'evidence': {'source_id': SRC, 'line_number_1_based': exact[entry_id]['line_number_1_based'], 'field': field},
            'editorial_status': 'editorial_requires_review' if kind == 'editorial_interpretation' else 'source_supported'}
    if notes:
        item['notes'] = notes
    return item

scaffold = {'mastery_presumed': False,
            'support_policy': 'Explicitly teach or contextually gloss every realized non-target word, including foundation vocabulary. Resolve entry IDs at asset authoring; no learner mastery is inferred here.',
            'grammar_policy': 'Teach or scaffold every construction before practice. Listed grammar is a requirement, not a claim of prior mastery; unresolved grammar must be resolved before authoring that pattern.'}
authoring = {'status': 'proposed_for_draft_authoring',
             'required_support': 'Explain in English; use Simplified Chinese and Standard Mandarin. Explicitly scaffold all non-target vocabulary and grammar; no HSK inference.',
             'assessment_boundary': 'Assess the proposed sense in the intended construction, not target-string presence alone. Husband and neutral-tone claims for 男人 are outside the supported scope.'}

sense_specs = [
    ('s000385', 'e000506', 'verb', 'to control',
     'To direct or regulate something, or keep it from going beyond a limit.',
     'Use 控制 when someone directs how something operates or develops, or keeps an action, amount, or emotion within limits. The object and context show what is being controlled.',
     '支配或调节事物，或使行为、数量、情绪等不超过一定限度。',
     ['p000761', 'p000762', 'p000763'],
     ['Direction or governing, regulation of an amount or process, and restraint of oneself or an emotion are proposed related subuses of one control meaning. The source supplies only the broad gloss to control; these subuses are editorial interpretation.',
      'The bare word is proposed as a verb here. English noun control in compounds does not prove a separate Mandarin noun sense of bare 控制.',
      '控制室, 控制权 and the other inspected compounds are separate headwords in the source. Their complete meanings must not be assigned to bare 控制.',
      '控制在 + range is a construction proposal, not a separate dictionary sense or an exact quoted source example.'],
     ['The source does not enumerate object selection, separate subuse frequency, or contextual pronunciation. Sense grouping, POS and constructions require independent editorial review.']),
    ('s000425', 'e000508', 'noun', 'a man; a male; men',
     'A man: an adult male person; the word can refer to men when the context is plural.',
     '男人 names a man or men. English a man, a male, and men describe the same proposed human reference here; the Mandarin word does not change its form just because more than one person is meant.',
     '成年男性；也可以在复数语境中指多个成年男性。',
     ['p000841', 'p000842'],
     ['The three English person glosses are grouped as one proposed lexical sense, rather than treating singular and plural English forms as separate Mandarin meanings.',
      'Adult human reference and the absence of a required plural ending are editorial interpretations. Do not extend the male gloss automatically to animals, children, or adjectival male in every English phrase.',
      'The source classifier field gives 個|个[ge4]. 个 is construction information, not a sense or an alternate form of 男人. Classifier tone in a phrase remains unresolved here.',
      'The exact citation reading in the pinned row is nan2 ren2. A neutral-tone nan2 ren5 reading and a husband meaning are unresolved concerns, not source-supported variants or senses.',
      'The current source-backed proposal must not be treated as an independently approved exhaustive common-sense inventory while the husband concern remains open.'],
     ['Whether a husband sense and a neutral-tone reading should be added cannot be settled from the inspected snapshot; no such target-headword row or target cross-reference was found.',
      'POS, adult-human boundaries, number interpretation and constructions require independent editorial review.'])
]
senses = []
for sid, eid, pos, gloss, definition, learner, zh, patterns, notes, unresolved in sense_specs:
    s = base(sid, eid)
    source_glosses = INPUTS['entries'][0 if eid == 'e000506' else 1]['lexical_candidates'][0]['glosses']
    s.update({'definition_en': definition, 'learner_explanation_en': learner, 'meaning_zh': zh,
              'part_of_speech': pos, 'curriculum_status': 'taught_draft', 'explicit_source_gloss': gloss,
              'claims': [claim(source_glosses, eid, 'retrieved_fact'),
                         claim(definition, eid, 'editorial_interpretation', notes='Original learner paraphrase and sense boundaries; not a dictionary quotation.'),
                         claim(pos, eid, 'editorial_interpretation', notes='CC-CEDICT supplies no exhaustive POS field.')],
              'pattern_ids': patterns,
              'editorial_confidence': {'label': 'provisional', 'calibrated_probability': None,
                                       'reason': 'Exact source row verified; broader lexical interpretation and inventory completeness require independent review.'},
              'usage_notes': notes, 'unresolved_claims': unresolved, 'authoring_guidance': authoring})
    senses.append(s)

pattern_specs = [
    ('p000761', 's000385', 'e000506', 'Control an operation or process',
     'subject + 控制 + object', ['The object identifies what is directed or regulated, such as an operation, device, or process.',
                                'Choose a context where controlling the object is semantically plausible; the source supplies no object list.'],
     ['g-svo'], ['控制 + 设备', '控制 + 速度'], [],
     'The dictionary supports to control. Transitive syntax, the two collocation proposals, and the direction/regulation interpretation are editorial, not attested source examples.'),
    ('p000762', 's000385', 'e000506', 'Restrain oneself or an emotion',
     'subject + 控制 + 自己 / 情绪', ['The intended interpretation is keeping oneself or an emotion within limits.',
                                        '自己 and 情绪 are non-target vocabulary requiring explicit support; do not teach this as a separate quoted source sense.'],
     ['g-svo'], ['控制自己', '控制情绪'], ['The reference of 自己 must be explicitly explained in the realized sentence; no reflexive-grammar prerequisite is allocated in the assignment.'],
     'The broad control gloss motivates this proposed restraint subuse. The exact phrases, reflexive interpretation and object restrictions are editorial and require review.'),
    ('p000763', 's000385', 'e000506', 'Keep something within a specified range',
     'subject + 把 + object + 控制在 + stated range / limit', ['A concrete range or limit must be stated; 在 is part of the proposed limit construction here.',
                                               'Use the same lexical control sense; the construction adds the result or limit.',
                                               'Do not infer that any location expression after 在 gives this meaning.'],
     ['g-svo'], [], ['The 把 disposal construction and 控制在 + range complement require reviewed grammar explanations; ordinary SVO and location 在 alone do not establish them.'],
     'The source gives only to control. Word order, range-complement syntax and use constraints are editorial proposals; this pattern is not ready for asset authoring until its unresolved grammar is resolved.'),
    ('p000841', 's000425', 'e000508', 'Count men with 个',
     'numeral + 个 + 男人', ['The source explicitly names 个 as a classifier for 男人.',
                           'The numeral specifies how many people; scaffold the numeral, classifier function and word order.',
                           'ge4 is the source classifier citation reading; this field does not settle its contextual tone.'],
     [], ['一个男人'], ['Numeral–classifier–noun order requires explicit teaching; no classifier grammar ID is allocated in the assignment.'],
     'The classifier field CL:個|个[ge4] is retrieved. Numeral–classifier syntax, 一个男人 and number interpretation are editorial constructions.'),
    ('p000842', 's000425', 'e000508', 'Identify someone as a man',
     'person subject + 是 + 男人', ['是 links the person to the noun 男人 in this identification pattern.',
                                  'Use a context in which the distinction is relevant; do not interpret 男人 automatically as husband.',
                                  'Do not convert 男人 into a general adjective for every English male phrase.'],
     ['g-shi'], [], [],
     'The person glosses support man reference. 是 identification syntax and usage constraints are editorial, not source-quoted example sentences.')
]
patterns = []
for pid, sid, eid, label, construction, constraints, grammar, collocations, unresolved, scope in pattern_specs:
    p = base(pid, eid)
    p.update({'sense_id': sid, 'label_en': label, 'construction': construction, 'constraints': constraints,
              'grammar_prerequisites': grammar, 'claim_type': 'editorial_interpretation', 'evidence_scope': scope,
              'editorial_status': 'editorial_requires_review', 'collocations': collocations, 'regional_notes': [],
              'scaffold_rules': scaffold, 'unresolved_grammar': unresolved})
    patterns.append(p)

pronunciations = []
for pid, eid, sid, numbered, marked in [('pr000197', 'e000506', 's000385', 'kong4 zhi4', 'kòngzhì'),
                                      ('pr000217', 'e000508', 's000425', 'nan2 ren2', 'nánrén')]:
    p = base(pid, eid)
    p.update({'locale': 'cmn-CN', 'system': 'pinyin', 'citation_form_numbered': numbered,
              'citation_form_diacritic': marked, 'sense_ids': [sid],
              'claims': [claim(numbered, eid, 'retrieved_fact', 'pinyin'),
                         claim(marked, eid, 'normalized_derived', 'pinyin', 'Tone numbers converted to diacritics without changing tones; joined syllables are a display convention. Locale is an editorial target, not a regional attestation by the source.')],
              'contextual_pronunciation': {'status': 'editorial_requires_review',
                  'notes': ['The pinned row supplies citation tones only. Contextual timing, pitch and any variants need review; no audio has been produced.'] +
                           (['Both source syllables have tone 2. No neutral-tone ren5 target row was found; do not silently replace ren2 with ren5 or use this record to teach husband.'] if eid == 'e000508' else
                            ['Both source syllables have tone 4. No independent contextual phonetic claim is made from that transcription.']),
                  'source_support': 'Exact pinned headword citation pinyin only; not an exhaustive list of pronunciation variants or phonetic realizations.'},
              'audio_status': 'not_produced'})
    pronunciations.append(p)

issues = [
    {'id': 'LEX-506-508-I01', 'severity': 'blocking', 'affected_ids': ['e000508', 's000425', 'pr000217'],
     'evidence': 'cedict-20261103 line 75046 and exhaustive exact-headword/substrings searches in the pinned artifact; only nan2 ren2 and man/male/men are supplied. Absence does not disprove a contemporary husband sense or neutral-tone variant.',
     'next_action': 'Lead and independent lexical reviewer must explicitly adjudicate the husband/neutral-tone concern. If permitted evidence remains insufficient, keep whole-entry inventory unresolved and obtain authorization for additional lexical evidence before claiming completeness. If an additional sense or reading is accepted, allocate fresh IDs centrally before authoring it.'},
    {'id': 'LEX-506-508-I02', 'severity': 'major', 'affected_ids': ['p000762', 'p000763', 'p000841'],
     'evidence': 'These editorial patterns require reflexive reference, a range complement, or numeral–classifier order not covered by an allocated grammar prerequisite in the assignment.',
     'next_action': 'Independent reviewer should approve and supply explicit grammar scaffolding before these patterns are used in assets; narrow or omit a pattern if this support is unavailable.'}
]

lexicon = []
for original in INPUTS['entries']:
    e = copy.deepcopy(original)
    eid = e['id']; idx = 0 if eid == 'e000506' else 1
    e.update({'revision': 1, 'part_of_speech': 'verb' if idx == 0 else 'noun',
              'sense_ids': [senses[idx]['id']], 'pronunciation_ids': [pronunciations[idx]['id']],
              'sense_inventory_status': 'proposed_pending_independent_review' if idx == 0 else 'unresolved',
              'homograph_status': 'One exact headword row found in the pinned snapshot; no split proposed from that row. This is not a claim of exhaustive usage coverage.',
              'status': 'draft', 'human_review': 'pending', 'source_evidence': [exact[eid]],
              'lineage': {'supersedes': None, 'generator': 'ChatGPT', 'prompt_version': ASSIGNMENT['prompt_version'], 'job_id': ASSIGNMENT['job_id']},
              'editorial_confidence': 'provisional',
              'deferred_senses': {'status': 'none_confirmed' if idx == 0 else 'unresolved_candidate',
                  'reason': 'Control subuses are proposed within one sense; independent review must confirm the grouping.' if idx == 0 else 'Husband meaning and possible neutral-tone reading remain unverified in the only permitted source. No unsupported record is emitted.',
                  'candidates': [] if idx == 0 else [{'meaning': 'husband', 'pronunciation': 'nan2 ren5 (unverified candidate)', 'source_supported': False, 'issue_id': 'LEX-506-508-I01'}]}})
    assert e['frequency'] == original['frequency']
    assert e['alternate_forms'] == original['alternate_forms']
    assert e['alternate_form_candidates'] == original['alternate_form_candidates']
    lexicon.append(e)

substring_rows = {word: [ev(i) for i, row in enumerate(rows, 1) if not row.startswith('#') and word in row] for word in ['控制', '男人']}
searches = [
    {'query': 'exact simplified headword 控制', 'match_count': 1, 'line_numbers': [48042]},
    {'query': 'exact simplified headword 男人 (all readings)', 'match_count': 1, 'line_numbers': [75046]},
    {'query': 'literal 男人 anywhere in non-comment rows, including gloss cross-references', 'match_count': len(substring_rows['男人']), 'line_numbers': [x['line_number_1_based'] for x in substring_rows['男人']]},
    {'query': 'literal [nan2 ren5] anywhere in non-comment rows', 'match_count': sum('[nan2 ren5]' in r for r in rows if not r.startswith('#'))},
    {'query': 'target-bearing 男人 rows with English husband in row', 'match_count': sum('男人' in r and 'husband' in r.lower() for r in rows if not r.startswith('#'))}
]
for search in searches[-2:]:
    assert search['match_count'] == 0

gloss_dispositions = [
    {'entry_id': 'e000506', 'source_line': 48042, 'gloss': 'to control', 'disposition': 'proposed_taught', 'sense_id': 's000385',
     'rationale': 'One broad lexical meaning; direction/governing, regulation and restraint are editorially grouped subuses. No slash-based split or frequency inference.'},
    {'entry_id': 'e000508', 'source_line': 75046, 'gloss': 'a man', 'disposition': 'proposed_taught', 'sense_id': 's000425', 'rationale': 'Primary English person gloss for the proposed noun sense.'},
    {'entry_id': 'e000508', 'source_line': 75046, 'gloss': 'a male', 'disposition': 'grouped_with_same_sense', 'sense_id': 's000425', 'rationale': 'Proposed human-reference paraphrase; not evidence that 男人 applies to every species or every English adjective male.'},
    {'entry_id': 'e000508', 'source_line': 75046, 'gloss': 'men', 'disposition': 'grouped_with_same_sense', 'sense_id': 's000425', 'rationale': 'English plural counterpart, not an independently demonstrated lexical meaning.'},
    {'entry_id': 'e000508', 'source_line': 75046, 'gloss': 'CL:個|个[ge4]', 'disposition': 'construction_metadata', 'pattern_id': 'p000841', 'rationale': 'Classifier metadata, not a sense, pronunciation of 男人, or alternate form. Preserve source-qualified traditional/simplified classifier and citation reading.'}
]
entry_decisions = [
    {'entry_id': 'e000506', 'proposed_sense_ids': ['s000385'], 'proposed_pronunciation_ids': ['pr000197'],
     'whole_entry_status': 'proposed_pending_independent_review', 'all_source_glosses_accounted': True,
     'common_sense_inventory_claim': 'One control sense proposed; commonness and grouping are editorial, not measured or independently approved.',
     'subuses': [{'label': x, 'disposition': 'grouped_with_s000385', 'claim_type': 'editorial_interpretation'} for x in ['direct/govern', 'regulate an operation or amount', 'restrain oneself or an emotion']],
     'word_vs_construction': 'Bare verb 控制 is the lexical target. Range complements and self-reference are constructions; compounds such as 控制权 are not imported as bare-word noun senses.',
     'deferred_or_unresolved': [], 'additional_ids_required_now': {'sense': 0, 'pronunciation': 0}},
    {'entry_id': 'e000508', 'proposed_sense_ids': ['s000425'], 'proposed_pronunciation_ids': ['pr000217'],
     'whole_entry_status': 'unresolved_husband_and_reading_concern', 'all_source_glosses_accounted': True,
     'common_sense_inventory_claim': 'Source-backed man/male/men grouped; exhaustive common contemporary inventory cannot yet be claimed.',
     'word_vs_construction': '男人 is the noun target; classifier 个 and 是 identification are constructions. Husband cannot be inferred mechanically from a possessive construction.',
     'deferred_or_unresolved': [{'candidate': 'husband', 'reading_candidate': 'nan2 ren5', 'status': 'not_attested_in_permitted_snapshot; not rejected as nonexistent', 'issue_id': 'LEX-506-508-I01'}],
     'additional_ids_required_now': {'sense': 0, 'pronunciation': 0},
     'conditional_additional_id_request': {'sense': 1, 'pronunciation': 1, 'condition': 'Only if independent adjudication accepts husband as an additional sense and nan2 ren5 as an additional reading; lead must allocate IDs first. Do not reuse current IDs or assert source support.'}}
]
metadata = {key: ASSIGNMENT[key] for key in ['job_id', 'batch_id', 'role', 'worker_identity', 'dataset_version', 'source_manifest_version', 'schema_version', 'prompt_version', 'validator_version']}
metadata.update({'configured_model': ASSIGNMENT['model'], 'configured_reasoning_effort': ASSIGNMENT['reasoning_effort'],
                 'actual_model': None, 'actual_model_status': 'Exact runtime model identifier not exposed; developer identifies Codex as GPT-6 based. Assignment configuration is not independent runtime verification.',
                 'role_boundary': 'Lexical author only; no independent review, freeze, acceptance, or publication claimed.'})
evidence = {**metadata, 'verified_input_hashes': verified,
            'snapshot': {'path': INPUTS['source_snapshot'], 'sha256': artifact_hash, 'decompressed_sha256': sha(raw)},
            'exact_target_rows': list(exact.values()), 'search_method': 'Python 3.12 gzip UTF-8 decompression; complete scan of non-comment rows, exact second-column headwords and literal searches; line hashes exclude newline.',
            'searches': searches, 'substring_evidence_rows': substring_rows,
            'negative_evidence_limit': 'No relevant husband or neutral-tone row was found. Dictionary absence is not proof of nonexistence, rarity, regional restriction, or exhaustive inventory completeness.',
            'gloss_dispositions': gloss_dispositions, 'entry_decisions': entry_decisions,
            'attribution': 'CC-CEDICT contributors and MDBG; pinned CC-CEDICT snapshot, CC-BY-SA-4.0. https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.txt.gz ; https://creativecommons.org/licenses/by-sa/4.0/ . Learner wording, grouping and patterns are editorial adaptations, not dictionary quotations.',
            'unresolved_issues': issues}
proposal = {**metadata, 'status': 'proposal_only_pending_independent_review', 'self_approval': False, 'frozen': False,
            'entry_decisions': entry_decisions, 'gloss_dispositions': gloss_dispositions,
            'pronunciation_policy': 'Preserve kong4 zhi4 and nan2 ren2 exactly; mark contextual phonetics unresolved; produce no audio.',
            'unresolved_issues': issues, 'next_action': 'Independent lexical review and lead adjudication before any whole-entry freeze, especially e000508.'}

outputs = {'lexicon.jsonl': lexicon, 'senses.jsonl': senses, 'patterns.jsonl': patterns, 'pronunciations.jsonl': pronunciations,
           'evidence.json': evidence, 'freeze-proposal.json': proposal}
for name, value in outputs.items():
    content = ''.join(json.dumps(row, ensure_ascii=False, separators=(',', ':')) + '\n' for row in value) if name.endswith('.jsonl') else json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    (JOB / name).write_text(content, encoding='utf-8')

# Structural checks are local author checks, not an independent review or freeze.
used = {'entry_ids': [e['id'] for e in lexicon], 'sense_ids': [s['id'] for s in senses],
        'pattern_ids': [p['id'] for p in patterns], 'pronunciation_ids': [p['id'] for p in pronunciations]}
for key, ids in used.items():
    assert len(ids) == len(set(ids)) and set(ids) <= set(ASSIGNMENT[key])
for s in senses:
    assert all(p in used['pattern_ids'] for p in s['pattern_ids'])
for p in patterns:
    assert p['sense_id'] in used['sense_ids'] and p['entry_id'] in used['entry_ids']
assert len(gloss_dispositions) == sum(len(e['lexical_candidates'][0]['glosses']) for e in INPUTS['entries'])
assert len(lexicon) == 2 and len(senses) == 2 and len(pronunciations) == 2
verification = {'python_version_requirement': '3.12', 'input_hashes_matched': True, 'source_line_hashes_matched': True,
                'decompressed_hash_matched': True, 'json_parse': 'passed', 'allocated_ids_only': True,
                'all_source_glosses_dispositioned': True, 'frequency_and_forms_preserved': True,
                'record_counts': {name: len(value) for name, value in outputs.items() if name.endswith('.jsonl')},
                'review_scope': 'Author mechanical checks only; language/editorial correctness not independently reviewed.'}
(JOB / 'verification.json').write_text(json.dumps(verification, ensure_ascii=False, indent=2) + '\n')
manifest = {name: {'sha256': sha((JOB / name).read_bytes()), 'bytes': (JOB / name).stat().st_size} for name in [*outputs, 'verification.json', 'author.py']}
handoff = {**metadata, 'status': 'authored_proposal_pending_independent_review', 'entry_ids': ASSIGNMENT['entry_ids'],
           'input_hashes': ASSIGNMENT['input_hashes'], 'outputs': manifest, 'used_ids': used, 'unused_allocated_ids': {key: sorted(set(ASSIGNMENT[key]) - set(ids)) for key, ids in used.items()},
           'verification': verification, 'entry_decisions': entry_decisions, 'unresolved_issues': issues,
           'blockers': ['Whole-entry completeness for e000508 remains blocked by the unverified husband/neutral-tone concern; the pinned snapshot does not resolve it.'],
           'ready_for_independent_review': True, 'ready_for_freeze': False,
           'additional_id_needs': entry_decisions[1]['conditional_additional_id_request'],
           'lead_actions': ['Review the lexical grouping and editorial patterns independently.', 'Adjudicate e000508 husband/reading concern before claiming whole-entry completeness.', 'Resolve declared grammar support before using affected patterns in assets.'],
           'no_external_sources_used': True, 'audio_produced': False, 'self_review_or_freeze_claimed': False}
(JOB / 'handoff.json').write_text(json.dumps(handoff, ensure_ascii=False, indent=2) + '\n')
for name in [*outputs, 'verification.json', 'handoff.json']:
    data = (JOB / name).read_text()
    if name.endswith('.jsonl'):
        for line in data.splitlines(): json.loads(line)
    else: json.loads(data)
print(json.dumps({'outputs': manifest, 'handoff_sha256': sha((JOB / 'handoff.json').read_bytes()), 'verification': verification}, indent=2))
