import copy
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, 'content/production/starter')
import starter as s

PACKET = Path('content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/packets/REPAIR-602-v2-1.json')
p = s.read(PACKET)
owned = Path(p['owned_path'])

def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

for path_key, hash_key in [('bundle_path','bundle_sha256'), ('semantic_path','semantic_sha256'), ('report_path','report_sha256')]:
    assert file_hash(p[path_key]) == p[hash_key], (path_key, 'input hash drift')

original = s.read(p['semantic_path'])
semantic = copy.deepcopy(original)
intro = semantic['introduction']
assert intro['payload']['meaning_zh'] == '一个人的职业。'
intro['payload']['meaning_zh'] = '维护治安、保护大家安全的人。'
field = next(x for x in intro['field_segments'] if x['path'] == ['payload','meaning_zh'])

def seg(surface, gloss, pinyin):
    return {'surface': surface, 'entry_id': None, 'gloss': gloss, 'pinyin': pinyin}

field['segments'] = [
    seg('维护', 'maintain', 'wei2 hu4'),
    seg('治安', 'public order', 'zhi4 an1'),
    seg('、', None, None),
    seg('保护', 'protect', 'bao3 hu4'),
    seg('大家', 'everyone', 'da4 jia1'),
    seg('安全', 'safety', 'an1 quan2'),
    seg('的', 'modifier linking particle', 'de5'),
    seg('人', 'person', 'ren2'),
    seg('。', None, None),
]
assert ''.join(x['surface'] for x in field['segments']) == intro['payload']['meaning_zh']

changes = [
    {'path': ['introduction','payload','meaning_zh'], 'before': original['introduction']['payload']['meaning_zh'], 'after': intro['payload']['meaning_zh'], 'finding': 'blocking police-officer definition'},
    {'path': ['introduction','field_segments',1,'segments'], 'before': original['introduction']['field_segments'][1]['segments'], 'after': field['segments'], 'finding': 'refresh exact definition annotations'},
]
for kind in ('listening','reading'):
    segments = semantic[kind]['segments']
    assert segments[5]['surface'] == '家' and segments[6]['surface'] == '人'
    before_family = copy.deepcopy(segments[5:7])
    segments[5:7] = [seg('家人', 'family members', 'jia1 ren2')]
    with_segment = next(x for x in segments if x['surface'] == '和')
    assert with_segment['gloss'] == 'and'
    with_segment['gloss'] = 'with'
    changes += [
        {'path':[kind,'segments',5], 'operation':'replace original segments[5:7] with one contextual unit', 'before':before_family, 'after':segments[5], 'finding':'reported family-members gloss'},
        {'path':[kind,'segments',30,'gloss'], 'before':'and', 'after':'with', 'surface':'和', 'context':'和大家一起吃饭', 'finding':'reported contextual with gloss'},
    ]
    # All content other than the reviewer-named annotation list stays byte-equivalent as JSON values.
    assert {k:v for k,v in semantic[kind].items() if k != 'segments'} == {k:v for k,v in original[kind].items() if k != 'segments'}

for kind in ('speaking','writing'):
    assert semantic[kind] == original[kind]
assert {k:v for k,v in intro.items() if k not in ('payload','field_segments')} == {k:v for k,v in original['introduction'].items() if k not in ('payload','field_segments')}
assert {k:v for k,v in intro['payload'].items() if k != 'meaning_zh'} == {k:v for k,v in original['introduction']['payload'].items() if k != 'meaning_zh'}
assert [v for v in intro['field_segments'] if v['path'] != ['payload','meaning_zh']] == [v for v in original['introduction']['field_segments'] if v['path'] != ['payload','meaning_zh']]

output = Path(p['semantic_output'])
assert not output.exists(), 'preserve existing repair output'
output.write_text(json.dumps(semantic, ensure_ascii=False, indent=2) + '\n')
bundle = s.read(p['bundle_path'])
result = s.revise(bundle, p['job'], semantic)
errors = s.validate_bundle(result)
assert errors == [], errors
assert all(a['revision'] == 2 for a in result['assets'])
assert result['objective'] == bundle['objective']
assert len(result['history']) == len(bundle['history']) + 1
assert result['audits'] == bundle['audits']
s.check_revision(result['history'][-1], result)
for path_key, hash_key in [('bundle_path','bundle_sha256'), ('semantic_path','semantic_sha256'), ('report_path','report_sha256')]:
    assert file_hash(p[path_key]) == p[hash_key], (path_key, 'original modified')

handoff = {
    'worker_identity':p['worker_identity'], 'role':'semantic_repair', 'attempt':1,
    'requested_model':p['requested_model'], 'reasoning_effort':p['reasoning_effort'], 'actual_model':None,
    'release_commit':p['release_commit'], 'packet_path':str(PACKET), 'packet_sha256':file_hash(PACKET),
    'semantic_path':str(output), 'semantic_sha256':file_hash(output),
    'source_semantic_sha256':p['semantic_sha256'], 'source_bundle_sha256':p['bundle_sha256'], 'report_sha256':p['report_sha256'],
    'changed_fields':changes,
    'checks':{'released_revise':'passed in memory; no revised bundle written', 'validate_bundle':errors, 'check_revision':'passed', 'all_five_revisions':2, 'objective_preserved':True, 'receptive_text_questions_payloads_preserved':True, 'speaking_writing_semantics_preserved':True, 'input_file_hashes_preserved':True, 'history_predecessor_retained':True, 'prior_audits_retained_without_new_approval':True},
    'in_memory_revision2_bindings':s.bindings(result),
    'uncertainties':['Independent semantic recheck is required; this repair is not self-approval.', 'Listening remains written-script only; no audio was produced or heard.', 'Global lexicon/sense inventory and whole-entry adjudication remain outside this bounded repair.'],
    'ready_for':'fresh independent revision2 recheck after coordinator state transition',
}
handoff_path = owned / 'handoff.json'
assert not handoff_path.exists(), 'preserve existing handoff'
handoff_path.write_text(json.dumps(handoff, ensure_ascii=False, indent=2)+'\n')
print(json.dumps({'semantic_path':str(output),'semantic_sha256':file_hash(output),'handoff_path':str(handoff_path),'handoff_sha256':file_hash(handoff_path),'checks':handoff['checks'],'revision2_bindings':handoff['in_memory_revision2_bindings']},ensure_ascii=False))
