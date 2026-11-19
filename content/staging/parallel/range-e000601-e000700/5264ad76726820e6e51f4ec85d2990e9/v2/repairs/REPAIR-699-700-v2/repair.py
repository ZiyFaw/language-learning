"""One formal repair attempt for each exact bound predecessor; bundles stay in memory."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path('/workspace/language-learning')
sys.path.insert(0, str(ROOT / 'content/production/starter'))
import starter

RUN = ROOT / 'content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2'
packet = starter.read(RUN / 'packets/REPAIR-699-700-v2.json')
original_packet = starter.read(ROOT / packet['original_packet'])
assert starter.file_hash(ROOT / 'content/production/starter/starter.py') == original_packet['validator_sha256']


def token(surface, pinyin=None, gloss=None, entry_id=None):
    return dict(surface=surface, pinyin=pinyin, gloss=gloss, entry_id=entry_id)


def field(asset, path):
    return next(f for f in asset['field_segments'] if f['path'] == path)['segments']


def replace_field(asset, path, segments):
    obj = asset
    for key in path[:-1]:
        obj = obj[key]
    obj[path[-1]] = ''.join(t['surface'] for t in segments)
    next(f for f in asset['field_segments'] if f['path'] == path)['segments'] = copy.deepcopy(segments)


def de_after(segments, preceding, gloss):
    matches = [i for i, t in enumerate(segments) if t['surface'] == '的' and i and segments[i - 1]['surface'] == preceding]
    assert len(matches) == 1, (preceding, matches)
    segments[matches[0]]['gloss'] = gloss


selected = []
bound_inputs = []
prepared = []
for item in packet['items']:
    for path_key, hash_key in [('bundle_path', 'bundle_sha256'), ('source_semantic', 'source_semantic_sha256'), ('review_path', 'review_sha256')]:
        assert starter.file_hash(ROOT / item[path_key]) == item[hash_key]
    predecessor = starter.read(ROOT / item['bundle_path'])
    report = starter.read(ROOT / item['review_path'])
    assert report == predecessor['audits'][-1]['report']
    assert report['bindings'] == starter.bindings(predecessor)
    assert starter.digest({k: predecessor[k] for k in ('objective', 'job', 'assets')}) == item['job']['predecessor_sha256']
    frozen = next(i for i in original_packet['items'] if i['entry_id'] == item['entry_id'])
    assert frozen['objective'] == predecessor['objective']
    source = starter.read(ROOT / item['source_semantic'])
    semantic = copy.deepcopy(source)

    if item['entry_id'] == 'e000699':
        for kind in ('listening', 'reading'):
            asset = semantic[kind]
            assert asset['payload']['pinyin'].count('kong4 bai2') == 1
            asset['payload']['pinyin'] = asset['payload']['pinyin'].replace('kong4 bai2', 'kong1 bai2')
            for segments in [asset['segments']] + [f['segments'] for f in asset['field_segments']]:
                for t in segments:
                    if t['surface'] == '空白':
                        assert t['pinyin'] == 'kong4 bai2'
                        t['pinyin'] = 'kong1 bai2'
            de_after(asset['segments'], '旁边', 'links the location modifier beside it to the following name and date fields')
            asset['payload']['support_notes'].append(
                'g-possessive-de also links the location modifier 旁边 (beside it) to 姓名、日期: the name and date fields beside the stated line. 空白 means blank and is kong1 bai2 here.'
            )
        task_segments = field(semantic['writing'], ['payload', 'task', 'zh'])
        de_after(task_segments, '留空', 'links filling rather than leaving blank to the following reason: reason for that action')
        semantic['writing']['payload']['support_notes'].append(
            'g-possessive-de modifier scaffold: [填写而不是留空] + 的 + 理由 means a reason for filling the field rather than leaving it blank. 填写 and 留空 are the contrasted actions; 的 attaches this action phrase to the head noun 理由, not a possessor or source. This requests the justification for filling, not an explanation of why a blank already occurred.'
        )
        # All accepted label readings, blood readings, target morphemes and texts stay exact.
        assert semantic['introduction'] == source['introduction']
        assert semantic['speaking'] == source['speaking']
        for kind in semantic:
            assert semantic[kind]['text'] == source[kind]['text']
        for kind in ('listening', 'reading'):
            assert semantic[kind]['payload']['questions'] == source[kind]['payload']['questions']
            assert semantic[kind]['payload']['translation_en'] == source[kind]['payload']['translation_en']
            assert 'kong4 bai2' not in json.dumps(semantic[kind], ensure_ascii=False)
        assert report['resolved_flag_ids'] == [d['flag_id'] for d in report['flag_dispositions']]
        assert len(report['resolved_flag_ids']) == 5

    else:
        intro = semantic['introduction']
        replace_field(intro, ['payload', 'meaning_zh'], [
            token('雨', 'yu3', 'rain'),
            token('等', 'deng3', 'and other such; marks rain as an example in the source list'),
            token('来源', 'lai2 yuan2', 'sources'),
            token('发出', 'fa1 chu1', 'emit'),
            token('的', 'de5', 'links the preceding emitting-source clause to the following sound noun'),
            token('声响', 'sheng1 xiang3', 'audible sound'), token('。')])
        intro_scaffold = (
            'g-possessive-de modifier scaffold, distinct from source-noun + 的 + 声音: '
            '[雨等来源 + 发出] + 的 + 声响 means an audible sound that sources such as rain emit. '
            '雨等来源 is the clause subject, 发出 its verb, and 声响 the modified head noun, understood as the emitted object. '
            '的 attaches that preceding clause to 声响; it does not mark a possessor. 等 deng3 is list-ending and other such / such as, not wait. '
            '声响 sheng1 xiang3 is non-target support meaning audible sound. This definition does not introduce a new mapped target construction.'
        )
        intro['payload']['usage_notes'].append(intro_scaffold)
        intro['payload']['pronunciation_notes'].append(intro_scaffold)
        relative_gloss = 'links the preceding I choose clause to theme: the theme that I choose'
        for kind in ('listening', 'reading'):
            asset = semantic[kind]
            de_after(asset['segments'], '今天', 'links the time modifier today to exhibition: today’s exhibition')
            de_after(asset['segments'], '选', relative_gloss)
            qpath = ['payload', 'questions', 0]
            q = asset['payload']['questions'][0]
            de_after(field(asset, qpath + ['prompt', 'zh']), '选', relative_gloss)
            emitted_sound = [
                token('钟', 'zhong1', 'clock'), token('发出', 'fa1 chu1', 'emit'),
                token('的', 'de5', 'links the preceding clock emits clause to the following sound noun'),
                token('声响', 'sheng1 xiang3', 'audible sound')]
            replace_field(asset, qpath + ['options', 1, 'text', 'zh'], emitted_sound)
            q['options'][1]['text']['en'] = 'The sound emitted by a clock'
            replace_field(asset, qpath + ['explanation', 'zh'], [
                token('钟', 'zhong1', 'clock'),
                token('的', 'de5', 'links the stated source to its sound'),
                token('声音', 'sheng1 yin1', 'audible sound from the stated inanimate source', 'e000700'),
                token('指', 'zhi3', 'refer to')] + copy.deepcopy(emitted_sound) + [token('。')])
            q['explanation']['en'] = '钟的声音 refers to the audible sound emitted by a clock, rather than its outward shape or color.'
            scaffold = (
                'g-possessive-de modifier scaffolds: 今天 + 的 + 展览 is today’s exhibition (time modifier). '
                '[我 + 选] + 的 + 主题 means the theme that I choose: 我 is the clause subject, 选 is choose, '
                '主题 is the head noun understood as the chosen object, and 的 attaches the clause 我选 to it. '
                '我选的主题 + 是 + [钟的声音] identifies that chosen theme; 我选的主题 + 是 + 什么 asks its identity. '
                '[钟 + 发出] + 的 + 声响 means the audible sound that a clock emits: 钟 is the clause subject, '
                '发出 fa1 chu1 is emit, 声响 sheng1 xiang3 is the modified noun and understood emitted object. '
                'These clause-modifying 的 uses differ from 钟 + 的 + 声音, where the source noun directly identifies the sound source. '
                '声响 is a supported synonym in the meaning contrast, never mapped to the target entry. '
                'g-question-word supports 什么 in the identity-question position after 是.'
            )
            asset['payload']['support_notes'].append(scaffold)
            if 'pronunciation_notes' in asset['payload']:
                asset['payload']['pronunciation_notes'].append(scaffold)
            if 'g-question-word' not in asset['grammar_prerequisites']:
                asset['grammar_prerequisites'].append('g-question-word')
        # Contextual noun uses of 选择 in the task and expectations are nominal choices.
        for path in (['payload', 'task', 'zh'], ['payload', 'expectations', 'zh']):
            ts = field(semantic['writing'], path)
            for i, t in enumerate(ts):
                if t['surface'] == '选择' and i and ts[i - 1]['surface'] == '说明':
                    t['gloss'] = 'choice'
        assert semantic['speaking'] == source['speaking']
        for kind in semantic:
            assert semantic[kind]['text'] == source[kind]['text']
        for kind in ('listening', 'reading'):
            assert semantic[kind]['payload']['pinyin'] == source[kind]['payload']['pinyin']
            assert semantic[kind]['payload']['translation_en'] == source[kind]['payload']['translation_en']
            assert semantic[kind]['payload']['questions'][0]['evidence_quote'] == '我选的主题是钟的声音。'
            assert semantic[kind]['payload']['questions'][0]['answer'] == 'B'
            assert semantic[kind]['payload']['questions'][0]['target_dependent'] is True
        assert '可听见的内容' not in json.dumps(semantic, ensure_ascii=False)

    assert semantic['listening']['text'] == semantic['reading']['text']
    assert semantic['listening']['payload']['questions'] == semantic['reading']['payload']['questions']
    assert semantic['writing']['payload']['content_guidance'] == source['writing']['payload']['content_guidance']
    assert semantic['writing']['payload']['usage_guidance'] == source['writing']['payload']['usage_guidance']
    assert semantic['writing']['payload']['reference_response'].count('。') == 2
    for kind, asset in semantic.items():
        for segments in [asset['segments']] + [f['segments'] for f in asset['field_segments']]:
            for t in segments:
                if t['entry_id']:
                    assert t['entry_id'] == item['entry_id']
                    assert t['pinyin'] == predecessor['objective']['pronunciation']['pinyin_numbered']
                    assert t['surface'] == ('型' if item['entry_id'] == 'e000699' else '声音')
    # Exactly one formal revise invocation for this item; no bundle is written.
    revised = starter.revise(predecessor, item['job'], semantic)
    assert not starter.validate_bundle(revised)
    assert revised['objective'] == predecessor['objective']
    assert all(a['revision'] == 2 for a in revised['assets'])
    for old, new in zip(predecessor['assets'], revised['assets']):
        assert (old['id'], old['content_family_id'], old['pattern_ids'], old['sense_id']) == (new['id'], new['content_family_id'], new['pattern_ids'], new['sense_id'])
    prepared.append((item, semantic))
    bound_inputs.append({k: item[k] for k in ('entry_id', 'bundle_path', 'bundle_sha256', 'source_semantic', 'source_semantic_sha256', 'review_path', 'review_sha256')} | {'predecessor_sha256': item['job']['predecessor_sha256']})

# All semantic and mechanical checks are complete before sealing either selected source.
for item, semantic in prepared:
    assert not (ROOT / item['output']).exists()
    starter.save(ROOT / item['output'], semantic)
    selected.append({'entry_id': item['entry_id'], 'path': item['output'], 'sha256': starter.file_hash(ROOT / item['output'])})

handoff = {
    'job_id': packet['job_id'], 'worker_identity': packet['job_id'],
    'requested_model': packet['requested_model'], 'actual_model': None,
    'reasoning_effort': packet['reasoning_effort'], 'attempt': 1,
    'status': 'one formal repair attempt per entry sealed; coordinator-owned fresh blind audit required',
    'selected_outputs': selected, 'bound_inputs': bound_inputs,
    'changes': {
        'e000699': [
            'Both receptive 空白 tokens and complete passage pinyin now use kong1 bai2. Texts, English, questions, targets, ABO letter IPA convention, 血 xue4 and contiguous morpheme spans are retained.',
            'The complete reread also corrected the concrete location-modifier 的 in 旁边的姓名、日期 and the action-modifier 的 in 填写而不是留空的理由, with explicit corresponding modifier scaffolds. Accepted ABO findings and five resolved flag dispositions remain predecessor evidence, not newly adjudicated here.'
        ],
        'e000700': [
            'Introduction 等 deng3 now means and other such / such as. 雨等来源发出的声响 replaces the strained two-modifier 内容 definition; relative-clause 的 has an accurate clause-link gloss and complete scaffold.',
            'Both receptive 我选的主题 clauses and identity questions have correct relative-clause glosses and explicit subject/verb/head-noun/object-gap support. 今天的展览 receives its time-modifier gloss. g-question-word is declared for 什么.',
            'Correct option and explanation use natural 钟发出的声响 with explicit clause support, contextual pinyin and synchronized English. Sound/shape/color contrast, key B, passage, full passage pinyin, translation and unique evidence are preserved. Source + 的 + 声音 remains distinct from the support relative clauses.',
            'Writing 选择 after 说明 has noun gloss choice; productive reference, causal reason, exact two sentences, exposure metadata and independent content/usage rubric behavior remain unchanged.'
        ]
    },
    'target_dependency': {
        'e000699': 'AB型血 expresses a blood category, selecting A kind against B quantity and C sample serial number. The hospital document and blank adjacent fields do not themselves choose among these information relations; target 型 contributes type. Accepted labels and 血 scaffolds remain exact.',
        'e000700': '钟的声音 selects audible sound (B), against the same clock’s outward shape (A) and color (C). Exhibition, form, poster, catalog and later discussion details do not select one clock property. All choices remain plausible for an exhibition without interpreting 声音; the correct choice paraphrases the meaning with supported 声响 instead of copying the target.'
    },
    'four_situations_and_comparison': {
        'e000699': 'Introduction: A型血 vocabulary example. Receptive: infer the type of information on one AB line of a hospital document with adjacent fields blank. Speaking: tell a drill partner fictional Xiao’an’s B information while playing a first-aid volunteer. Writing: fill a fictional character file with O and justify filling it. Intro versus each practice module differs in facts and activity; receptive versus speaking differs in document interpretation versus oral drill reporting; receptive versus writing differs in hospital document inference versus fictional-file composition with reason; speaking versus writing differs in drill role-play reporting versus fictional-file choice justification. These previously reviewed situations and families are preserved.',
        'e000700': 'Introduction: rain-source noun phrase. Receptive: choose the clock-related theme of an exhibition with poster/catalog responsibilities. Speaking: name a wind item for a toy catalog. Writing: choose train sound for a game menu and justify it with the story’s station setting. Intro versus each practice module differs in source and activity; receptive versus speaking differs in exhibition-theme comprehension versus toy naming; receptive versus writing differs in exhibition design versus game/story selection and justification; speaking versus writing differs in toy naming versus game-menu choice with causal explanation. All four situations and stable families are preserved.'
    },
    'validation': {
        'exact_source_bundle_report_hashes_and_bound_audits': 'passed',
        'starter_revise_exact_predecessor_exact_job_once_per_entry_in_memory': 'passed',
        'starter_validate_bundle_in_memory': 'passed for both entries',
        'frozen_objectives_stable_ids_families_and_all_five_revisions': 'preserved; revised packs would be revision 2',
        'all_five_records_contextual_readings_roles_bilingual_openings_exposure_reasons_rubrics_reread': True,
        'independent_approval_claimed': False, 'current_bundles_written': False,
        'audio_or_renderer_enforcement_inspected': False
    },
    'remaining': 'Coordinator applies the selected semantic sources and obtains fresh independent blind/reveal reviews. No self-approval is supplied. Non-target grammar and support edits require that concrete review; no new objective or broad construction inventory is claimed.',
    'scope': 'Owned repair script, two semantic files, and exact declared handoff only. No workers, shared/current/ledger edits, commits or pushes.'
}
assert not (ROOT / packet['handoff_path']).exists()
starter.save(ROOT / packet['handoff_path'], handoff)
print(json.dumps({'selected_outputs': selected, 'handoff_path': packet['handoff_path'], 'handoff_sha256': starter.file_hash(ROOT / packet['handoff_path'])}))
