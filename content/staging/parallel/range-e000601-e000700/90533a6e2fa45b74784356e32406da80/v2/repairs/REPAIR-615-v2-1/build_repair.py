import copy
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, 'content/production/starter')
import starter as s

STARTED_AT = '2026-11-06T08:35:14Z'  # First measured UTC timestamp in this repair session.
PACKET = Path('content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/packets/REPAIR-615-v2-1.json')
p = s.read(PACKET)
item = p['items'][0]
owned = Path(p['owned_path'])

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip() == p['release_commit']
assert s.PROFILE == p['profile'] == 'mandarin-starter-1.0.1'
assert p['template_id'] == item['job']['template_id'] == 'starter-five-v2'
pins = [('bundle_path', 'bundle_sha256'), ('semantic_path', 'semantic_sha256'), ('review_path', 'review_sha256')]
for path, digest in pins:
    assert sha(item[path]) == item[digest], path
bundle = s.read(item['bundle_path'])
assert item['job']['predecessor_sha256'] == s.digest({k: bundle[k] for k in ('objective', 'job', 'assets')})
assert item['job']['objective_sha256'] == s.objective_hash(bundle['objective'])
source = s.read(item['semantic_path'])
semantic = copy.deepcopy(source)

# Reuse contextual tokens only where their meaning and reading are unchanged.
lex = {}
for module in source.values():
    for tokens in [module['segments']] + [f['segments'] for f in module['field_segments']]:
        for token in tokens:
            lex.setdefault(token['surface'], token)
new_words = {
    '食品店': ('food shop', 'shi2 pin3 dian4'),
    '工作': ('work', 'gong1 zuo4'),
    '要': ('need to', 'yao4'),
    '盒': ('box; classifier for boxed contents', 'he2'),
    '鸡肉': ('chicken meat', 'ji1 rou4'),
    '贴': ('affix; stick on', 'tie1'),
    '标签': ('label', 'biao1 qian1'),
    '一': ('one', 'yi4'),
    '两': ('two', 'liang3'),
    '另一': ('the other', 'ling4 yi4'),
    '用': ('use', 'yong4'),
    '写出': ('write out', 'xie3 chu1'),
    '第一': ('first', 'di4 yi1'),
    '内容': ('contents', 'nei4 rong2'),
    '不同': ('different', 'bu4 tong2'),
    '食物名': ('food noun; food name', 'shi2 wu4 ming2'),
    '了': ('change-of-state particle', 'le5'),
    '没有': ('does not have', 'mei2 you3'),
    '语法': ('grammar', 'yu3 fa3'),
    '错误': ('error', 'cuo4 wu4'),
    '本题': ('this exercise', 'ben3 ti2'),
    '练习': ('practice', 'lian4 xi2'),
    '所以': ('so; therefore', 'suo3 yi3'),
    '这里': ('here', 'zhe4 li3'),
    '加': ('add', 'jia1'),
    '要求': ('require', 'yao1 qiu2'),
    '在食物名前': ('before the food noun', 'zai4 shi2 wu4 ming2 qian2'),
}
for word, (gloss, pinyin) in new_words.items():
    lex[word] = {'surface': word, 'entry_id': None, 'gloss': gloss, 'pinyin': pinyin}
for char in '“”＋；':
    lex[char] = {'surface': char, 'entry_id': None, 'gloss': None, 'pinyin': None}
lex['的'] = {'surface': '的', 'entry_id': None, 'gloss': 'modifier marker', 'pinyin': 'de5'}
lex['生黄瓜'] = {'surface': '生黄瓜', 'entry_id': None, 'gloss': 'raw cucumber (grammatical direct form, outside this exercise’s chosen construction)', 'pinyin': 'sheng1 huang2 gua1'}

def tokens(marked):
    return [copy.deepcopy(lex[word]) for word in marked.split('|')]

def field(module, path, marked):
    segs = tokens(marked)
    current = module
    for key in path[:-1]:
        current = current[key]
    current[path[-1]] = ''.join(t['surface'] for t in segs)
    matches = [f for f in module['field_segments'] if f['path'] == path]
    if matches:
        assert len(matches) == 1
        matches[0]['segments'] = segs
    else:
        module['field_segments'].append({'path': path, 'segments': segs})

# Keep the receptive text, meaning contrast, unique B key and adaptation exact.
for kind in ('listening', 'reading'):
    module = semantic[kind]
    field(module, ['payload', 'questions', 0, 'options', 0, 'text', 'zh'], '土豆|已经|做熟|了|。')
    field(module, ['payload', 'questions', 0, 'options', 2, 'text', 'zh'], '土豆|已经|坏|了|。')
    module['payload']['questions'][0]['prompt']['en'] = 'Are the potatoes the teacher mentions cooked, uncooked, or spoiled?'

speaking = semantic['speaking']
field(speaking, ['payload', 'goal', 'zh'], '说|你|想|吃|什么|，|在食物名前|用|“|生|的|”|。')
speaking['payload']['goal']['en'] = 'Say what you want to eat, using 生的 before the food noun.'
speaking['payload']['common_mistakes'][0]['explanation'] = {
    'en': '我想吃生黄瓜 is grammatical. This exercise practices 生的 + food noun, so the correction adds 的 to match the requested form.',
    'zh': '',
}
field(speaking, ['payload', 'common_mistakes', 0, 'explanation', 'zh'], '“|我|想|吃|生黄瓜|”|没有|语法|错误|。|本题|练习|“|生|的|＋|食物名|”|，|所以|这里|加|“|的|”|。')
mistake_field = next(f for f in speaking['field_segments'] if f['path'] == ['payload', 'common_mistakes', 0, 'mistake'])
mistake_field['segments'] = tokens('我|想|吃|生黄瓜|。')

writing = semantic['writing']
field(writing, ['payload', 'task', 'zh'], '你|在|食品店|工作|，|要|给|两|盒|鸡肉|贴|标签|。|一|盒|还没有|做熟|，|另一|盒|已经|做熟|了|。|请|用|“|生|的|＋|食物名|”|写出|第一|盒|的|内容|，|再|说明|为什么|两|盒|要|用|不同|的|标签|。')
writing['payload']['task']['en'] = 'You work in a food shop and need to label two boxes of chicken. One box has not been cooked; the other has been cooked. Use 生的 + food noun to state what is in the first box, then explain why the two boxes need different labels.'
field(writing, ['payload', 'expectations', 'zh'], '用|“|生|的|＋|食物名|”|写出|第一|盒|的|内容|，|说明|两|盒|用|不同|标签|的|原因|。')
writing['payload']['expectations']['en'] = 'Use 生的 + food noun for the first box and give a reason for using different labels for the two boxes.'
writing['text'] = '第一盒里是生的鸡肉。两盒要用不同的标签，因为鸡肉的状态不同。'
writing['segments'] = tokens('第一|盒|里|是|生|的|鸡肉|。|两|盒|要|用|不同|的|标签|，|因为|鸡肉|的|状态|不同|。')
writing['payload']['reference_response'] = writing['text']
writing['payload']['reference_explanation'] = 'The first sentence uses 生的 + 鸡肉 to identify the uncooked chicken. The second explains the labeling decision through the different preparation states of the two boxes. It makes no claim that rawness means spoilage, danger, or a recommendation to eat the food.'
writing['payload']['acceptable_variation'] = ['Other natural labels using 生的 + a food noun and relevant reasons for distinguishing the boxes are acceptable.']
writing['payload']['common_failures'] = ['Omitting the reason scores content 0.', 'A thin reason scores content at most 1.', 'The target form is required in both language versions of this task; direct 生 + food forms may be grammatical but do not fulfill this exercise’s selected construction.']
writing['payload']['content_guidance'] = {
    '0': 'Missing required reason, off-task, or no requested label information.',
    '1': 'Relevant label information with a thin or unclear stated reason for using different labels.',
    '2': 'Identifies the first box and gives a clear reason for using different labels for the boxes.',
}
writing['payload']['usage_guidance'] = {
    '0': '生 absent or used in the wrong sense.',
    '1': 'Raw-food meaning recognizable, but the requested 生的 + food noun construction is not supplied accurately.',
    '2': 'The raw-food meaning and requested 生的 + food noun construction are used accurately.',
}

assert semantic['introduction'] == source['introduction']
assert semantic['listening']['text'] == source['listening']['text']
assert semantic['reading']['text'] == source['reading']['text']
assert semantic['listening']['payload']['questions'] == semantic['reading']['payload']['questions']
assert writing['text'] == writing['payload']['reference_response']
for kind, module in semantic.items():
    assert ''.join(t['surface'] for t in module['segments']) == module['text'], kind
    for f in module['field_segments']:
        value = module
        for key in f['path']:
            value = value[key]
        assert ''.join(t['surface'] for t in f['segments']) == value, (kind, f['path'])

def differences(before, after, path=()):
    if type(before) != type(after):
        return [{'path': list(path), 'before': before, 'after': after}]
    if isinstance(before, dict):
        result = []
        for key in sorted(before.keys() | after.keys()):
            if key not in before or key not in after:
                result.append({'path': list(path + (key,)), 'before': before.get(key), 'after': after.get(key)})
            else:
                result += differences(before[key], after[key], path + (key,))
        return result
    if isinstance(before, list) and before != after:
        return [{'path': list(path), 'before': before, 'after': after}]
    return [] if before == after else [{'path': list(path), 'before': before, 'after': after}]

# Save first; all authoring, assembly and lineage checks below consume a fresh read.
output = Path(item['output'])
s.save(output, semantic)
saved = s.read(output)
assert saved == semantic
saved_sha = sha(output)
predecessor = s.read(item['bundle_path'])
result = s.revise(predecessor, item['job'], saved)
errors = s.validate_bundle(result)
assert not errors, errors
s.check_revision(result['history'][-1], result)
assert result['objective'] == predecessor['objective']
assert result['history'] == predecessor['history'] + [{k: predecessor[k] for k in ('objective', 'job', 'assets')}]
assert result['audits'] == predecessor['audits']
assert result['flags'] == predecessor['flags']
assert all(a['revision'] == 2 for a in result['assets'])
assert item['job']['allocations'] == predecessor['job']['allocations']
assert all(a['status']['mechanical'] == 'passed' for a in result['assets'])
for path, digest in pins:
    assert sha(item[path]) == item[digest], path
assert sha(output) == saved_sha

finished = datetime.datetime.now(datetime.timezone.utc)
handoff = {
    'worker_identity': p['job_id'], 'role': p['role'], 'attempt': p['attempt'],
    'requested_model': p['requested_model'], 'reasoning_effort': p['reasoning_effort'], 'actual_model': None,
    'release_commit': p['release_commit'], 'profile': p['profile'], 'template_id': p['template_id'],
    'started_at': STARTED_AT, 'finished_at': finished.isoformat(),
    'elapsed_seconds': (finished - datetime.datetime.fromisoformat(STARTED_AT.replace('Z', '+00:00'))).total_seconds(),
    'packet_path': str(PACKET), 'packet_sha256': sha(PACKET),
    'semantic_path': str(output), 'semantic_sha256': saved_sha,
    'source_semantic_sha256': item['semantic_sha256'], 'source_bundle_sha256': item['bundle_sha256'],
    'review_sha256': item['review_sha256'], 'objective_sha256': s.objective_hash(result['objective']),
    'job': item['job'], 'job_sha256': s.digest(item['job']),
    'changed_fields': differences(source, saved),
    'findings_addressed': [
        'AUD-e000615-writing-bilingual-target-r1: both task and expectations now require 生的 + food noun in Chinese and English, aligned with target rubric.',
        'AUD-e000615-writing-family-reuse-r1: replaced school-potato meal preparation with food-shop chicken-box labeling and a reason about differing preparation states.',
        'AUD-e000615-listening-option-naturalness-r1 and AUD-e000615-reading-option-naturalness-r1: added final 了 to A/C and simplified the English question identically in both modalities.',
        'AUD-e000615-speaking-scope-cue-r1 and AUTH-e000615-speaking-1-r1: explicit Chinese target goal and bilingual hidden explanation say the direct form is grammatical and this correction practices the selected form only.',
    ],
    'four_family_comparison': {
        'introduction': {'family_id': 'f-000615-introduction-001', 'situation': 'Xiaowang prepares raw carrots for guests at home; explanatory example.', 'changed': False},
        'receptive': {'family_id': 'f-000615-listening-001', 'situation': 'Teacher identifies raw potatoes during school lunch preparation; learner distinguishes preparation state.', 'linked_modalities': ['listening', 'reading']},
        'speaking': {'family_id': 'f-000615-speaking-001', 'situation': 'Restaurant salad order with a stated preference for raw cucumber; learner states desired food.'},
        'writing': {'family_id': 'f-000615-writing-001', 'situation': 'Food-shop worker labels raw versus cooked chicken boxes and explains using different labels; no meal-preparation or preference decision.'},
        'pairwise_assessment': 'Compared all six pairs across the four families: differing actors, food, setting, communicative purpose and task facts. The new writing task shares only the objective-level raw-food modifier with the other families; no target sentence or practice answer is reused. L/R retain the intentional shared family and adaptation link.',
    },
    'checks': {
        'exact_input_hashes_before_and_after': True, 'release_head_matches_packet': True,
        'saved_semantic_read_with_starter_read_before_revise': True,
        'saved_semantic_sha256_unchanged_after_validation': True,
        'starter_revise': 'passed using freshly read predecessor and freshly read saved semantic bytes',
        'validate_bundle_errors': errors, 'check_revision': 'passed', 'all_five_revisions': 2,
        'exact_predecessor_job_pin': True, 'objective_and_stable_allocations_preserved': True,
        'history_audits_and_flags_preserved': True, 'field_segments_reproduce_exact_fields': True,
        'receptive_text_unchanged_questions_exact_and_reading_adaptation_retained': True,
        'revised_bundle_written': False,
    },
    'in_memory_revision2_bindings': s.bindings(result),
    'in_memory_revision2_bundle_digest': s.digest(result),
    'specific_unresolved_concerns': [],
    'limitations': ['Mechanical success is not semantic approval. Fresh independent audit of all five revised records is required.', 'Retained historical findings and audits are unchanged and do not approve revision 2.', 'Listening remains an unaudited written script; no audio was produced or heard.'],
    'ready_for': 'fresh independent audit; unresolved failures after this one repair attempt must be quarantined by coordinator',
}
s.save(Path(p['handoff_path']), handoff)
print(json.dumps({'semantic_sha256': saved_sha, 'handoff_sha256': sha(p['handoff_path']), 'finished_at': handoff['finished_at'], 'checks': handoff['checks'], 'bindings': handoff['in_memory_revision2_bindings']}, ensure_ascii=False))
