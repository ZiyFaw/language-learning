"""One bounded semantic repair; only writes new owned files, never current bundles."""
import copy
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[8]
sys.path.insert(0, str(ROOT / 'content/production/starter'))
import starter

PACKET = ROOT / 'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/packets/REPAIR-611-612-v2-1.json'
p = starter.read(PACKET)
out = ROOT / p['owned_path']
started = dt.datetime.now(dt.timezone.utc)
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip() == p['release_commit']
for item in p['items']:
    for kind in ('bundle', 'semantic', 'review'):
        assert starter.file_hash(ROOT / item[kind+'_path']) == item[kind+'_sha256']

def changes(before, after, path=()):
    if isinstance(before, dict) and isinstance(after, dict) and before.keys() == after.keys():
        return [d for k in before for d in changes(before[k], after[k], path+(k,))]
    return [] if before == after else [{'path': list(path), 'before': before, 'after': after}]

def setup_lexicon(semantic):
    lex = {}
    for asset in semantic.values():
        for segments in [asset['segments']] + [f['segments'] for f in asset['field_segments']]:
            for token in segments:
                lex[token['surface']] = copy.deepcopy(token)
    return lex

NEW = '''
我|wo3|I
有|you3|have; there are
是|shi4|is
工作|gong1 zuo4|work
要|yao4|need to
范围|fan4 wei2|comparison set
图书馆|tu2 shu1 guan3|library
负责|fu4 ze2|be responsible for
扫描|sao3 miao2|scan
旧书|jiu4 shu1|old books
上周|shang4 zhou1|last week
同事|tong2 shi4|colleague
打电话|da3 dian4 hua4|call by phone
来|lai2|here; toward the speaker
以为|yi3 wei2|mistakenly think
新|xin1|new
吗|ma5|yes/no question particle
用|yong4|use
纠正|jiu1 zheng4|correct
误解|wu4 jie3|misunderstanding
明确|ming2 que4|explicitly
说出|shuo1 chu1|state
制定计划|zhi4 ding4 ji4 hua4|draw up a plan
这句话|zhe4 ju4 hua4|this sentence
语法|yu3 fa3|grammar
正确|zheng4 que4|correct
但|dan4|but
符合|fu2 he2|match
这里|zhe4 li3|here
情况|qing2 kuang4|situation
不是|bu2 shi4|is not
不|bu4|not
没有|mei2 you3|have not
任何|ren4 he2|any
其他|qi2 ta1|other
这条街|zhe4 tiao2 jie1|this street
很多|hen3 duo1|many
邮政大楼|you2 zheng4 da4 lou2|postal building
送货员|song4 huo4 yuan2|delivery worker
送|song4|deliver
包裹|bao1 guo3|parcel
到|dao4|to
电话里|dian4 hua4 li3|over the phone
帮助|bang1 zhu4|help
他|ta1|him
找|zhao3|find
看不清|kan4 bu5 qing1|cannot see clearly
楼名|lou2 ming2|building name
一个|yi2 ge5|one
关于|guan1 yu2|about
线索|xian4 suo3|clue
给|gei3|give; for
说说|shuo1 shuo5|say a little about
不表示|bu4 biao3 shi4|does not mean
只有|zhi3 you3|only
一座|yi2 zuo4|one (building)
这样|zhe4 yang4|this way
高|gao1|tall
一张|yi4 zhang1|one (note)
开会|kai1 hui4|hold a meeting
便条|bian4 tiao2|note
并且|bing4 qie3|and
'''

def add_new(lex):
    for line in NEW.strip().splitlines():
        surface, pinyin, gloss = line.split('|')
        lex[surface] = dict(surface=surface, pinyin=pinyin, gloss=gloss, entry_id=None)
    for c in '。“”，？：、':
        lex[c] = dict(surface=c, pinyin=None, gloss=None, entry_id=None)

def seg(lex, marked):
    return [copy.deepcopy(lex[s]) for s in marked.split('|')]

def field(asset, lex, path, marked):
    obj = asset
    for key in path[:-1]:
        obj = obj[key]
    obj[path[-1]] = marked.replace('|', '')
    for f in asset['field_segments']:
        if f['path'] == path:
            f['segments'] = seg(lex, marked)
            return
    asset['field_segments'].append({'path': path, 'segments': seg(lex, marked)})

def speaking(asset, lex, scenario, goal, opening, response, en_scenario, en_goal, en_opening, en_response, mistake, explanation):
    for key, marked, en in [('scenario',scenario,en_scenario),('goal',goal,en_goal),('opening',opening,en_opening),('example_response',response,en_response)]:
        asset['payload'][key]['en'] = en
        field(asset, lex, ['payload',key,'zh'], marked)
    asset['text'] = response.replace('|','')
    asset['segments'] = seg(lex, response)
    asset['payload']['example_response']['pinyin'] = ' '.join(t['pinyin'] or t['surface'] for t in asset['segments'])
    field(asset, lex, ['payload','common_mistakes',0,'mistake'], mistake)
    field(asset, lex, ['payload','common_mistakes',0,'correction'], response)
    asset['payload']['common_mistakes'][0]['explanation'] = {'en': explanation[0], 'zh': ''}
    field(asset, lex, ['payload','common_mistakes',0,'explanation','zh'], explanation[1])

entries = []
for item in p['items']:
    original = starter.read(ROOT / item['semantic_path'])
    semantic = copy.deepcopy(original)
    lex = setup_lexicon(semantic)
    add_new(lex)
    if item['entry_id'] == 'e000611':
        # Narrow only concrete readings in this bundle, including matching intro/writing occurrences.
        for asset in semantic.values():
            for tokens in [asset['segments']] + [f['segments'] for f in asset['field_segments']]:
                for t in tokens:
                    if t['surface'] == '做': t['gloss'] = 'do'
                    if t['surface'] == '上' and t['gloss'] == 'at (a meeting); on': t['gloss'] = 'meeting-location marker'
        a = semantic['speaking']
        speaking(a, lex,
            '你|在|图书馆|工作|，|负责|扫描|旧书|。|旧书|扫描|计划|上周|已经|确定|。|你|今天|按|计划|扫描|。|同事|打电话|来|，|以为|你|今天|制定|新|计划|。',
            '用|执行|纠正|同事|的|误解|，|说|你|今天|做|什么|。|明确|说出|旧书|扫描|计划|。',
            '你|今天|制定|新|计划|吗|？',
            '我|今天|执行|旧书|扫描|计划|。',
            'You work in a library scanning old books. The old-book scanning plan was settled last week. Today you are scanning according to that plan. A colleague calls, mistakenly thinking you are drawing up a new plan today.',
            'Use 执行 to correct your colleague’s misunderstanding and say what you are doing today. Explicitly name the old-book scanning plan.',
            'Are you drawing up a new plan today?',
            'Today I am carrying out the old-book scanning plan.',
            '我|今天|制定|旧书|扫描|计划|。',
            ('This sentence is grammatical but misreports the phase of work in this situation. The plan already exists; 执行 reports putting it into action, without claiming completion.',
             '这句话|语法|正确|，|但|不|符合|这里|的|情况|。|计划|已经|确定|，|你|今天|执行|这个|计划|，|不是|制定|新|计划|。'))
        # Explicit question particle is part of the new telephone cue.
        a['grammar_prerequisites'].append('g-question-ma')
        # setup_lexicon preceded the contextual narrowing; keep new 做 contextual too.
        for f in a['field_segments']:
            for t in f['segments']:
                if t['surface'] == '做': t['gloss'] = 'do'
    else:
        for asset in semantic.values():
            for tokens in [asset['segments']] + [f['segments'] for f in asset['field_segments']]:
                for t in tokens:
                    if t['surface'] == '和': t['gloss'] = 'and'
        for typ in ('listening','reading'):
            a = semantic[typ]
            a['payload']['questions'][0]['options'][2]['text']['en'] = 'The red building is higher than the white building but lower than the blue building.'
            field(a, lex, ['payload','questions',0,'options',2,'text','zh'], '红楼|的|高度|高于|白楼|，|但|低于|蓝楼|。')
        a = semantic['speaking']
        speaking(a, lex,
            '送货员|要|送|包裹|到|邮政大楼|。|你|在|电话里|帮助|他|找|楼|。|这条街|有|很多|楼|，|邮政大楼|的|高度|不低于|这条街|的|任何|其他|楼|。|他|看不清|楼名|。',
            '用|最高|给|送货员|一个|关于|邮政大楼|高度|的|线索|。|说明|范围|是|这条街|的|楼|。',
            '请|说说|邮政大楼|的|高度|，|帮助|我|找|楼|。',
            '这条街|的|楼|中|，|邮政大楼|最高|。',
            'A delivery worker needs to deliver a parcel to the postal building. You help him find it over the phone. This street has many buildings; the postal building is no lower than any other building on this street. He cannot read the building names clearly.',
            'Use 最高 to give the delivery worker a clue about the postal building’s height. State that the comparison set is the buildings on this street.',
            'Please tell me about the postal building’s height to help me find it.',
            'Among the buildings on this street, the postal building is tallest.',
            '这条街|的|楼|中|，|邮政大楼|很|最高|。',
            ('Do not add 很 before 最高 in this predicate pattern. The correction gives a street-scoped height clue; it does not guarantee that only one building reaches that height.',
             '这里|不|用|很|最高|。|最高|不表示|只有|一座|楼|这样|高|。'))
        semantic['writing']['payload']['task']['en'] = 'Write a note to a friend explaining where to meet. Of three office buildings, the red building is no lower than the other two. State that the red building is tallest within this set and give a reason for choosing it as the meeting place.'
        field(semantic['writing'], lex, ['payload','task','zh'], '给|朋友|写|一张|说明|开会|地点|的|便条|。|三座|办公楼|中|，|红楼|的|高度|不低于|另外|两座|。|写|红楼|最高|，|说明|你|为什么|选择|红楼|。')
    # Check every changed Chinese field against its explicit authored segmentation before the only save.
    for asset in semantic.values():
        assert ''.join(t['surface'] for t in asset['segments']) == asset['text']
        fields = {tuple(path): value for path,value in starter.field_coverage.discover_fields(asset)}
        assert set(fields) == {tuple(f['path']) for f in asset['field_segments']}
        for f in asset['field_segments']:
            assert ''.join(t['surface'] for t in f['segments']) == fields[tuple(f['path'])]
    semantic_path = ROOT / item['output']
    if semantic_path.exists():
        # Resume an interrupted two-entry assembly without altering an already frozen semantic file.
        assert semantic_path.read_bytes() == starter.encoded(semantic)
    else:
        starter.save(semantic_path, semantic)
    saved_sha = starter.file_hash(semantic_path)
    # Required exact SAVED-byte round trip; do not pass the authored in-memory object.
    saved = starter.read(semantic_path)
    before = starter.read(ROOT / item['bundle_path'])
    revised = starter.revise(before, item['job'], saved)
    errors = starter.validate_bundle(revised)
    assert not errors, errors
    starter.check_revision({k:before[k] for k in ('objective','job','assets')}, {k:revised[k] for k in ('objective','job','assets')})
    assert revised['objective'] == before['objective']
    assert revised['history'] == before['history'] + [{k:before[k] for k in ('objective','job','assets')}]
    assert revised['audits'] == before['audits'] and revised['flags'] == before['flags']
    assert all(a['revision'] == 2 for a in revised['assets'])
    assert starter.file_hash(semantic_path) == saved_sha
    entries.append({'entry_id':item['entry_id'], 'semantic_path':item['output'], 'semantic_sha256':saved_sha,
        'source_bundle_sha256':item['bundle_sha256'],'source_semantic_sha256':item['semantic_sha256'],'review_sha256':item['review_sha256'],
        'job':item['job'],'job_sha256':starter.digest(item['job']), 'exact_changes':changes(original,saved),
        'in_memory_revision2_bundle_digest':starter.digest(revised),'in_memory_revision2_bindings':starter.bindings(revised),
        'checks':{'starter_read_saved_semantic_then_revise':True,'validate_bundle_errors':errors,'check_revision':'passed','all_five_revisions':2,
            'objective_and_allocations_preserved':True,'history_audits_flags_preserved':True,'saved_semantic_hash_unchanged':True,
            'field_segments_reproduce_exact_fields':True,'receptive_linkage_and_equal_question':'passed by validate_bundle','revised_bundle_written':False}})
    print(item['entry_id'],saved_sha,'validate_bundle:',errors)

finished = dt.datetime.now(dt.timezone.utc)
handoff = {'worker_identity':p['job_id'],'role':p['role'],'attempt':1,'repair_limit':1,
    'requested_model':p['requested_model'],'actual_model':None,'reasoning_effort':'high','release_commit':p['release_commit'],'profile':p['profile'],'template_id':p['template_id'],
    'packet_path':str(PACKET.relative_to(ROOT)),'packet_sha256':starter.file_hash(PACKET),
    'started_at':started.isoformat(),'finished_at':finished.isoformat(),'elapsed_seconds':(finished-started).total_seconds(),
    'timing_scope':'Saved-byte authoring/validation script only; earlier packet reading, source comparison and semantic design are additional preparation time.',
    'entries':entries,
    'four_family_comparison':{
      'e000611':{
        'introduction':'Teacher carries out established equipment-inspection plan; explanatory example.',
        'receptive':'Team meeting reports settled cleaning-plan implementation today; listener/reader distinguishes acting from discussion or creation. Intentional linked L/R family.',
        'speaking':'Individual library worker responds to a remote colleague’s mistaken assumption of new-plan drafting; gives accurate present-work status for old-book scanning. No team cleanup, meeting report or start-time commitment.',
        'writing':'Friends’ established travel plan; writer states tomorrow’s implementation and gives an available-time reason.',
        'pairwise':'All six pairs compared: intro/receptive differ in task and institutional action; intro/speaking differ in equipment inspection vs book digitization and example vs corrective phone update; intro/writing differ in institutional action vs personal trip reasoning; receptive/speaking differ in collective cleaning report vs individual correction of work phase; receptive/writing differ in cleaning report vs personal trip justification; speaking/writing differ in current-work misconception correction vs future travel justification. Only the required established-plan implementation meaning is shared.'},
      'e000612':{
        'introduction':'White residential building is tallest among three near home; explanatory example.',
        'receptive':'School-building survey for a map, red/white/blue set; interpret red’s maximum physical height. Intentional linked L/R family.',
        'speaking':'Help a delivery worker over the phone with a physical-height landmark clue for the postal building among all buildings on a many-building street. No colors, three-item survey, hotel visit, ranking exercise or location-choice justification. Does not claim the clue uniquely identifies the building.',
        'writing':'Meeting-location note comparing three offices, red at maximum, with a reason for choosing that meeting location.',
        'pairwise':'All six pairs compared: intro/receptive differ in residential example vs school map comprehension; intro/speaking differ in residential triple vs postal delivery and street-wide landmark communication; intro/writing differ in example vs office meeting-choice justification; receptive/speaking differ in surveying three colored school buildings vs helping a courier find a destination on a whole street; receptive/writing differ in map comprehension vs meeting-choice justification; speaking/writing differ in giving a height clue for a predetermined delivery destination vs choosing and justifying a meeting place. Necessary building-subject maximum-height semantics remains frozen.'}},
    'findings_addressed':{
      'e000611':['AUD-e000611-family-reuse-r1: replaced speaking situation and purpose.','AUD-e000611-context-do-gloss-listening-r1/reading-r1: 做 gloss changed to do; matching concrete intro/writing instances also narrowed.','AUTH-e000611-listening-5-r1/reading-5-r1: 上 narrowed to meeting-location marker.','AUD-e000611-ellipsis-scope-r1 and AUTH-e000611-speaking-2-r1: replaced omitted-object feedback with a contextually wrong drafting-vs-implementation response, explicitly explained bilingually as grammatical but factually wrong here.'],
      'e000612':['AUD-e000612-family-reuse-r1: replaced speaking situation and communicative purpose.','AUTH-e000612-listening-3-r1/reading-3-r1: all corresponding 和 tokens narrowed to and.','AUD-e000612-distractor-overlap-listening-r1/reading-r1: C now explicitly puts red below blue and above white; incompatible with A even when ties are permitted. Same repaired question in L/R.','AUD-e000612-prompt-wording-r1: fluent meeting-location note request, aligned in both languages.']},
    'checks':{'source_byte_hashes_match_before_work':True,'release_head_matches':True,'source_byte_hashes_match_after_work':True,'no_current_or_shared_edits':True},
    'specific_unresolved_concerns':[],
    'limitations':['Mechanical validation is not semantic approval. Fresh independent audit of all five revised records and fresh blind solve for changed e000612 receptive assessment are required.','Original reports, flags and audits stay exact and remain historical; repairer makes no approval decision.','No audio produced or heard. Full annotation, human approval, publication and mastery remain outside this repair.'],
    'ready_for':'Fresh independent recheck. No second repair attempt; remaining blockers must be quarantined by coordinator.'}
for item in p['items']:
    for kind in ('bundle','semantic','review'):
        assert starter.file_hash(ROOT/item[kind+'_path']) == item[kind+'_sha256']
starter.save(ROOT/p['handoff_path'],handoff)
print('HANDOFF',p['handoff_path'],starter.file_hash(ROOT/p['handoff_path']))
