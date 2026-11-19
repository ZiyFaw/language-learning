"""One formal semantic repair; revised bundle exists only in memory."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path('/workspace/language-learning')
sys.path.insert(0, str(ROOT / 'content/production/starter'))
import starter

RUN = ROOT / 'content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2'
packet = starter.read(RUN / 'packets/REPAIR-666-v2.json')
item = packet['items'][0]
assert starter.file_hash(ROOT / packet['source_semantic']) == packet['source_semantic_sha256']
assert starter.file_hash(ROOT / item['bundle_path']) == item['bundle_sha256']
assert starter.file_hash(RUN / 'handoffs/AUTH-666-670-v2.json') == 'a00138e7bc11e253b9d028f05f9c98488099c34d21adc4b32b5a142a667aea4f'
predecessor = starter.read(ROOT / item['bundle_path'])
report = starter.read(ROOT / packet['review_path'])
assert report == predecessor['audits'][-1]['report']
assert report['bindings'] == starter.bindings(predecessor)
assert starter.digest({k: predecessor[k] for k in ('objective', 'job', 'assets')}) == item['job']['predecessor_sha256']
source = starter.read(ROOT / packet['source_semantic'])
semantic = copy.deepcopy(source)


def s(surface, pinyin=None, gloss=None, entry_id=None):
    return dict(surface=surface, pinyin=pinyin, gloss=gloss, entry_id=entry_id)


def replace_zh(asset, path, segments):
    obj = asset
    for key in path[:-1]:
        obj = obj[key]
    obj[path[-1]] = ''.join(t['surface'] for t in segments)
    next(f for f in asset['field_segments'] if f['path'] == path)['segments'] = copy.deepcopy(segments)


for kind in ('listening', 'reading'):
    asset = semantic[kind]
    base = ['payload', 'questions', 0]
    q = asset['payload']['questions'][0]
    replace_zh(asset, base + ['prompt', 'zh'], [
        s('店员', 'dian4 yuan2', 'shop assistant'),
        s('怎样', 'zen3 yang4', 'how'),
        s('描述', 'miao2 shu4', 'describe'),
        s('两者', 'liang3 zhe3', 'the two items'),
        s('的', 'de5', 'modifier marker'),
        s('颜色', 'yan2 se4', 'color'), s('？')])
    q['prompt']['en'] = 'How does the shop assistant describe the colors of the two items?'
    # A already expresses the selected relation; all alternatives now concern color.
    replace_zh(asset, base + ['options', 1, 'text', 'zh'], [
        s('两者', 'liang3 zhe3', 'the two items'),
        s('颜色', 'yan2 se4', 'color'),
        s('不同', 'bu4 tong2', 'different'), s('。')])
    q['options'][1]['text']['en'] = 'Their colors differ.'
    replace_zh(asset, base + ['options', 2, 'text', 'zh'], [
        s('两者', 'liang3 zhe3', 'the two items'),
        s('颜色', 'yan2 se4', 'color'),
        s('是否', 'shi4 fou3', 'whether'),
        s('一样', 'yi1 yang4', 'the same'),
        s('不清楚', 'bu4 qing1 chu5', 'unclear'), s('。')])
    q['options'][2]['text']['en'] = 'Whether their colors match is unclear.'
    replace_zh(asset, base + ['explanation', 'zh'], [
        s('同样', 'tong2 yang4', 'the same (specified color)', 'e000666'),
        s('的', 'de5', 'modifier marker'),
        s('颜色', 'yan2 se4', 'color'),
        s('表示', 'biao3 shi4', 'indicate'),
        s('两者', 'liang3 zhe3', 'the two items'),
        s('颜色', 'yan2 se4', 'color'),
        s('一样', 'yi1 yang4', 'the same'), s('。')])
    q['explanation']['en'] = '同样的颜色 states that their colors match.'

semantic['speaking']['payload']['common_mistakes'][0]['explanation_en'] = (
    'The correction supplies the modifier marker 的 required by this task\'s selected '
    '同样的颜色 construction. The omitted-的 response does not demonstrate that '
    'selected form; this is not a claim that every omission of 的 is ungrammatical '
    'in Mandarin.'
)

# Final contextual, bilingual and family checks before sealing the only attempt.
assert semantic['introduction'] == source['introduction']
assert semantic['writing'] == source['writing']
for kind in ('listening', 'reading', 'speaking'):
    assert semantic[kind]['text'] == source[kind]['text']
    assert semantic[kind]['segments'] == source[kind]['segments']
for kind in ('listening', 'reading'):
    q = semantic[kind]['payload']['questions'][0]
    assert q['answer'] == 'A' and q['target_dependent'] is True
    assert all('颜色' in o['text']['zh'] for o in q['options'])
    assert '相同' not in q['prompt']['zh'] and '一样' not in q['prompt']['zh']
    assert q['evidence_quote'] == '帽子和围巾有同样的颜色'
    assert semantic[kind]['payload']['pinyin'] == source[kind]['payload']['pinyin']
    assert semantic[kind]['payload']['translation_en'] == source[kind]['payload']['translation_en']
assert semantic['listening']['payload']['questions'] == semantic['reading']['payload']['questions']
revised = starter.revise(predecessor, item['job'], semantic)
assert not starter.validate_bundle(revised)
assert all(a['revision'] == 2 for a in revised['assets'])
assert revised['objective'] == predecessor['objective']
for old, new in zip(predecessor['assets'], revised['assets']):
    assert (old['id'], old['content_family_id'], old['pattern_ids'], old['sense_id']) == (
        new['id'], new['content_family_id'], new['pattern_ids'], new['sense_id'])
starter.save(ROOT / item['output'], semantic)
handoff = {
    'job_id': packet['job_id'], 'worker_identity': packet['job_id'],
    'requested_model': packet['requested_model'], 'actual_model': None,
    'reasoning_effort': packet['reasoning_effort'], 'attempt': 1,
    'status': 'one formal semantic repair delivered; coordinator applies revision and obtains fresh independent blind review',
    'selected_outputs': [{'entry_id': item['entry_id'], 'path': item['output'],
                          'sha256': starter.file_hash(ROOT / item['output'])}],
    'bound_inputs': {
        'source_semantic_sha256': packet['source_semantic_sha256'],
        'bundle_sha256': item['bundle_sha256'],
        'predecessor_sha256': item['job']['predecessor_sha256'],
        'actual_audit_path': packet['review_path'],
        'actual_audit_sha256': starter.file_hash(ROOT / packet['review_path']),
        'author_handoff_sha256': starter.file_hash(RUN / 'handoffs/AUTH-666-670-v2.json')},
    'changes': [
        'Both receptive prompts neutrally ask how the colors are described, without a premise that they match. All options concern the same color feature: matching, different, or unclear whether matching. The target relation alone selects A; neutral shop, price, mother, bench and weather details give no independent color relation.',
        'Chinese question, distractors and explanation have synchronized contextual segments with numbered pinyin and English equivalents. Target remains tong2 yang4; passage scripts, translations and pinyin are retained.',
        'Speaking omitted-的 feedback explicitly distinguishes this selected practice form from a claim of general ungrammaticality. Chinese learner utterance and correction remain concrete, with explanation in a separate English metalinguistic field.'
    ],
    'validation': {
        'exact_input_hashes_and_audit_bindings_checked': True,
        'starter_revise_exact_predecessor_and_job_in_memory': 'passed',
        'starter_validate_bundle_in_memory': 'passed',
        'objective_ids_families_and_four_scenarios_preserved': True,
        'introduction_and_writing_unchanged': True,
        'independent_approval_claimed': False,
        'current_bundle_written': False},
    'remaining': 'Fresh independent blind/reveal audit and application of revision 2 are coordinator-owned. Audio and renderer enforcement were not inspected.',
    'scope': 'Only owned repair script, semantic output and this handoff written. No shared tools, current bundles, branch, commit, worker or self-approval edits.'
}
starter.save(ROOT / packet['handoff_path'], handoff)
print(json.dumps({'path': item['output'], 'sha256': starter.file_hash(ROOT / item['output']),
                  'handoff_path': packet['handoff_path'],
                  'handoff_sha256': starter.file_hash(ROOT / packet['handoff_path'])}))
