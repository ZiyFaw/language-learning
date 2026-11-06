"""Owned author input. Every Chinese phrase below has an authored contextual scaffold.
No dictionary lookup, lexical fallback, source edits, or review approval.
"""
import copy
import datetime
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path('/workspace/mandarin-starter-v2-d9ee1b41')
BASE = ROOT / 'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'
OWN = BASE / 'authors/AUTH-644-644-v2'
sys.path.insert(0, str(ROOT / 'content/production/starter'))
import starter
import field_coverage

def bi(zh, en):
    return {'zh': zh, 'en': en}

passage = '这是自行车维修合作社的一条消息：小林明天派小周去检查自行车。小林和小周是同事。自行车是蓝色的，车旁有一本记录本。消息的日期是五月六日。'
question = {
    'id': 'q-e000644-1',
    'prompt': bi('这条消息说明哪一种情况？', 'Which situation does this message establish?'),
    'options': [
        {'id': 'A', 'text': bi('小周明天去检查自行车，这是小林的安排。', 'Xiao Zhou is to go inspect the bicycle tomorrow; this is Xiao Lin’s assignment.')},
        {'id': 'B', 'text': bi('小周明天去检查自行车，这是小周的提议，小林只同意。', 'Xiao Zhou is to go inspect the bicycle tomorrow; this is Xiao Zhou’s proposal, which Xiao Lin only permits.')},
        {'id': 'C', 'text': bi('小周明天去检查自行车，这是小周自己的决定，没有小林的安排。', 'Xiao Zhou is to go inspect the bicycle tomorrow; this is Xiao Zhou’s own decision, without an assignment from Xiao Lin.')}
    ],
    'answer': 'A',
    'explanation': bi('这里的派表示小林安排小周去做检查自行车这项工作。', 'Here pai4 means that Xiao Lin sends or assigns Xiao Zhou to go carry out the bicycle-inspection task. Permission alone and an independent decision do not express that assigning relation.'),
    'evidence_quote': '小林明天派小周去检查自行车。',
    'target_dependent': True,
}
receptive = {
    'scenario': bi('你是管理员，正在了解自行车维修合作社的消息。', 'You are an administrator interpreting a message at a bicycle repair cooperative.'),
    'questions': [question],
    'pinyin': 'Zhe4 shi4 zi4xing2che1 wei2xiu1 he2zuo4she4 de5 yi1 tiao2 xiao1xi5: Xiao3 Lin2 ming2tian1 pai4 Xiao3 Zhou1 qu4 jian3cha2 zi4xing2che1. Xiao3 Lin2 he2 Xiao3 Zhou1 shi4 tong2shi4. Zi4xing2che1 shi4 lan2se4 de5, che1 pang2 you3 yi1 ben3 ji4lu4ben3. Xiao1xi5 de5 ri4qi1 shi4 wu3 yue4 liu4 ri4.',
    'translation_en': 'This is a message from the bicycle repair cooperative: Xiao Lin is sending Xiao Zhou to go inspect a bicycle tomorrow. Xiao Lin and Xiao Zhou are colleagues. The bicycle is blue, and beside it is a logbook. The date of the message is May 6.',
    'exposure_control': {
        'required_attempt': 'unassisted',
        'passage_translation_visibility': 'post_submission_only',
        'target_gloss_visibility': 'post_submission_only',
        'explanation_visibility': 'post_submission_only',
        'answer_and_evidence_visibility': 'post_submission_only',
        'target_annotation_help_visibility': 'post_submission_only',
        'optional_assisted_view': 'Opening translation, target gloss, answer evidence or explanation before submission makes the attempt assisted; it cannot count as unassisted evidence.',
        'renderer_enforcement': 'not_inspected; written exposure requirements only',
    },
}
intro_text = '诊所派小陈去检查设备。'
speak_text = '我派小安去送饮用水。'
write_text = '学校派小赵去核对文件。原因：文件有两个不同的日期。'
semantic = {
    'introduction': {
        'text': intro_text,
        'instructions': bi('了解派的这个用法，读例句。', 'Study this use of pai4 and read the example.'),
        'payload': {
            'scenario': bi('诊所培训员向新协调员解释外出服务前的设备检查安排。', 'A clinic trainer explains equipment-checking arrangements to a new coordinator before an outreach session.'),
            'meaning_zh': '派表示安排一个人去做一项具体工作。',
            'explanation_en': 'In affirmative A 派 B 去 + action VP, pai4 means to send or assign person B to go carry out a concrete task. A makes the arrangement; B performs the task after 去. The example says that the clinic sends Xiao Chen to check equipment. The assigning relation comes from 派; 去 introduces going to do the action. The sentence does not establish arrival or completion.',
            'example': {'zh': intro_text, 'pinyin': 'Zhen3suo3 pai4 Xiao3 Chen2 qu4 jian3cha2 she4bei4.', 'en': 'The clinic is sending Xiao Chen to go check the equipment.'},
            'usage_notes': [
                'Practice only the affirmative frame with explicit A and one identified person B, followed directly by 去 and a concrete action. The clinic is A; Xiao Chen is B; checking equipment is the task.',
                'Assignment is more than permission or observing someone act on their own. It does not establish unwillingness, permanent employment, arrival or successful task completion.',
                'Only the person-dispatch subset is taught. Other readings, noun/classifier/loanword senses, resource or task allocation, office appointment and other dispatch constructions remain deferred in the frozen objective.'
            ],
            'pronunciation_notes': ['Use source-exact pai4 for this sense. The separate pa1 source row in 派司 remains deferred and does not provide an alternative pronunciation for this verb.'],
        },
        'grammar_prerequisites': ['g-svo'],
    },
    'listening': {
        'text': passage,
        'instructions': {'en': 'Listen to the recording and answer the question.', 'zh': '听录音，回答这个问题。'},
        'payload': {
            **copy.deepcopy(receptive),
            'speakers': [{'id': 'narrator', 'role': 'Neutral narrator reading the message and neutral descriptive context; neither Xiao Lin nor Xiao Zhou is the narrator.'}],
            'turns': [{'speaker': 'narrator', 'text': passage}],
            'delivery_notes': 'Natural neutral monologue. Brief pause after the colon and sentence boundaries; do not emphasize pai4 or imply an authority role through performance.',
            'pronunciation_notes': ['Target citation reading pai4. Names: Xiao3 Lin2 and Xiao3 Zhou1. yi1 tiao2 is normally realized yi4 tiao2; yi1 ben3 is normally yi4 ben3. Citation-tone pinyin is retained in the written scaffold.'],
        },
        'grammar_prerequisites': ['g-svo', 'g-time-before-verb', 'g-shi', 'g-possessive-de', 'g-you'],
    },
    'reading': {
        'text': passage,
        'instructions': {'en': 'Read the passage and answer the question.', 'zh': '读短文，回答这个问题。'},
        'payload': copy.deepcopy(receptive),
        'grammar_prerequisites': ['g-svo', 'g-time-before-verb', 'g-shi', 'g-possessive-de', 'g-you'],
    },
    'speaking': {
        'text': speak_text,
        'instructions': bi('请口头回答同事，用派说明你的安排。', 'Answer your colleague aloud, using pai4 to state your assignment.'),
        'payload': {
            'scenario': bi('你是救援队协调员。小安今天有空，小文今天要值班。饮用水需要送出。你和同事讨论人手。', 'You coordinate a relief team. Xiao An is free today; Xiao Wen has duty today. Drinking water needs to be delivered. You are discussing staffing with a colleague.'),
            'goal': bi('选择有空的人，用“我派某人去做事”的形式说明安排。', 'Choose the available person and state the assignment in the affirmative form “I pai4 [person] qu4 [action].”'),
            'opening': bi('今天谁有空？请告诉我你的人手安排。', 'Who is free today? Tell me your staffing arrangement.'),
            'construction_support': bi('派表示安排一个人去做一项具体工作。派后面是人，去后面是具体工作。', 'Pai4 sends or assigns a person to go carry out a concrete task. Put the person after pai4, then qu4 directly before the action. Here you are the coordinator; deliver drinking water is the task.'),
            'example_response': {'zh': speak_text, 'pinyin': 'Wo3 pai4 Xiao3 An1 qu4 song4 yin3yong4shui3.', 'en': 'I am sending Xiao An to go deliver drinking water.'},
            'reference_visibility': 'post_submission_only',
            'common_mistakes': [{'mistake': '我派去小安送饮用水。', 'correction': speak_text, 'explanation_en': 'In this practice frame, put Xiao An directly after pai4 and put qu4 directly before song4. The person, rather than qu4, follows pai4.'}],
            'correction_visibility': 'post_submission_only',
            'completion_protocol': 'rehearsal_only',
        },
        'grammar_prerequisites': ['g-svo', 'g-time-before-verb', 'g-shi', 'g-you'],
    },
    'writing': {
        'text': write_text,
        'instructions': bi('写一条确认消息，用派说明安排，并写出理由。', 'Write a confirmation message using pai4 to state the arrangement and give its reason.'),
        'payload': {
            'task': bi('你负责学校博物馆联络。请给档案馆联系人写确认消息。用“甲派乙去做事”的形式说明学校的安排：工作人员小赵去核对文件。再说明这项安排的理由：文件有两个不同的日期，需要核对。', 'You handle liaison for a school museum. Write a confirmation to the archive contact. Use affirmative “A pai4 B qu4 + action” to state the school’s arrangement: staff member Xiao Zhao is to go verify a document. Also give the reason for this arrangement: the document has two different dates and needs verification.'),
            'target_construction': 'Affirmative A 派 B 去 + concrete action VP; explicit school as A and Xiao Zhao as B; no destination phrase or completion claim.',
            'construction_support': bi('派表示安排一个人去做一项具体工作。派后面是人，去后面是具体工作。', 'Pai4 sends or assigns a person to go carry out a concrete task. Put the identified person after pai4 and put qu4 directly before the task verb.'),
            'expectations': bi('写清楚学校、工作人员、核对文件这项工作和这项安排的理由。用派说明安排；两个不同的日期是核对文件的理由。', 'Clearly identify the school, its staff member, the document-verification task, and the reason for this arrangement. Use pai4 for the assignment; the two different dates are the reason to verify the document.'),
            'content_guidance': {
                '0': 'No required reason, an uninterpretable response, or failure to address the confirmation task. Score content 0 when the reason is missing even if target usage is correct.',
                '1': 'Partly identifies the school, representative or verification task; or states a thin or unclear reason for the arrangement.',
                '2': 'Clearly confirms the school’s representative and document-verification task, with a coherent reason for that arrangement, such as the document having two different dates. Judge content independently of target construction accuracy.',
            },
            'usage_guidance': {
                '0': 'Pai4 is absent or has the wrong meaning; the person-assignment relation is not recoverable.',
                '1': 'The person-dispatch meaning is recoverable, but the A pai4 B qu4 + task construction is awkward or needs correction.',
                '2': 'Pai4 naturally expresses the school sending the identified person to go undertake the concrete task in affirmative A pai4 B qu4 + VP. This score can be earned without a reason and despite unrelated errors in a separate reason statement; score those under content only when they obscure reasoning.',
            },
            'reference_response': write_text,
            'reference_translation': bi(write_text, 'The school is sending Xiao Zhao to go verify the document. Reason for this arrangement: the document has two different dates.'),
            'reference_explanation': 'The first sentence records the school’s assignment of Xiao Zhao to go verify the document. The separate reason identifies two different dates in the document as grounds for that verification arrangement. It does not explain why two dates arose or claim the visit is completed.',
            'acceptable_variation': ['A coherent equivalent reason may be given as a separate short sentence or a labeled reason. Keep the required affirmative person-dispatch frame; no destination or completion claim is needed.'],
            'common_failures': ['A missing reason scores content 0; a thin reason may score content 1. These outcomes do not automatically reduce usage.', 'Explaining why the two dates arose instead of why the school makes the verification arrangement does not satisfy the requested causal relationship.', 'Putting qu4 before the person disrupts this selected practice frame; put B directly after pai4 and qu4 directly before the action.'],
            'reference_visibility': 'post_submission_only',
            'reason_required': True,
            'missing_reason_content_score': 0,
            'thin_reason_content_score': 1,
            'feedback_visibility': 'post_submission_only',
        },
        'grammar_prerequisites': ['g-svo', 'g-you', 'g-possessive-de'],
    },
}

# This finite table is manually authored for these exact contexts. Longest-match
# expansion only reuses reviewed local chunks; missing chunks fail closed.
TABLE = '''
派|pai4|send or assign a person to go carry out a task
这是|zhe4 shi4|this is
自行车|zi4xing2che1|bicycle
维修|wei2xiu1|repair
合作社|he2zuo4she4|cooperative
的|de5|modifier or possessive marker
一条|yi1 tiao2|one (message)
消息|xiao1xi5|message
小林|xiao3 lin2|Xiao Lin (person)
明天|ming2tian1|tomorrow
小周|xiao3 zhou1|Xiao Zhou (person)
去|qu4|go to undertake the following action
检查|jian3cha2|check or inspect
和|he2|and
是|shi4|is; identifies or characterizes the subject
同事|tong2shi4|colleague
蓝色|lan2se4|blue
车旁|che1 pang2|beside the bicycle
有|you3|there is; has
一本|yi1 ben3|one (bound book)
记录本|ji4lu4ben3|logbook
日期|ri4qi1|date
五月六日|wu3 yue4 liu4 ri4|May 6
这条|zhe4 tiao2|this (message)
说明|shuo1ming2|state or show
哪一种|na3 yi1 zhong3|which kind of
情况|qing2kuang4|situation
安排|an1pai2|arrangement or assignment
提议|ti2yi4|proposal
只|zhi3|only
同意|tong2yi4|agree to; permit the proposed action
自己|zi4ji3|oneself; one's own
决定|jue2ding4|decision; decide
没有|mei2you3|without; there is no
这里|zhe4li3|here, in this sentence
表示|biao3shi4|means; expresses
做|zuo4|do or carry out
这项|zhe4 xiang4|this (task or arrangement)
工作|gong1zuo4|work; task
你|ni3|you
管理员|guan3li3yuan2|administrator
正在|zheng4zai4|currently doing
了解|liao3jie3|learn about; understand
听|ting1|listen to
录音|lu4yin1|recording
回答|hui2da2|answer
这个|zhe4 ge5|this
问题|wen4ti2|question
读|du2|read
短文|duan3wen2|short passage
诊所|zhen3suo3|clinic
小陈|xiao3 chen2|Xiao Chen (person)
设备|she4bei4|equipment
用法|yong4fa3|usage
例句|li4ju4|example sentence
培训员|pei2xun4yuan2|trainer
向|xiang4|to (the person being addressed)
新|xin1|new
协调员|xie2tiao2yuan2|coordinator
解释|jie3shi4|explain
外出服务|wai4chu1 fu2wu4|outreach service
前|qian2|before
一个人|yi1 ge5 ren2|one person
一项|yi1 xiang4|one (task)
具体|ju4ti3|concrete; specific
我|wo3|I; me
小安|xiao3 an1|Xiao An (person)
送|song4|deliver (drinking water)
饮用水|yin3yong4shui3|drinking water
请|qing3|please
口头|kou3tou2|orally
用|yong4|use
你的|ni3 de5|your
救援队|jiu4yuan2dui4|relief team
今天|jin1tian1|today
有空|you3kong4|be available; have free time
小文|xiao3 wen2|Xiao Wen (person)
要|yao4|need to; be due to
值班|zhi2ban1|be on duty
需要|xu1yao4|need; require
送出|song4chu1|deliver out
你和同事|ni3 he2 tong2shi4|you and a colleague
讨论|tao3lun4|discuss
人手|ren2shou3|staffing; available people
选择|xuan3ze2|choose
人|ren2|person
某人|mou3ren2|a specified person
做事|zuo4shi4|do a task
形式|xing2shi4|form
谁|shei2|who
告诉|gao4su5|tell
后面|hou4mian4|after; following
学校|xue2xiao4|school
小赵|xiao3 zhao4|Xiao Zhao (person)
核对|he2dui4|verify; check for accuracy
文件|wen2jian4|document
原因|yuan2yin1|reason for the preceding arrangement
两个|liang3 ge5|two
不同|bu4tong2|different
写|xie3|write
确认|que4ren4|confirmation; confirm
并|bing4|and also
写出|xie3chu1|write down; state in writing
理由|li3you2|reason justifying the arrangement
负责|fu4ze2|be responsible for
博物馆|bo2wu4guan3|museum
联络|lian2luo4|liaison; coordination
给|gei3|to (the recipient of the message)
档案馆|dang4an4guan3|archive institution
联系人|lian2xi4ren2|contact person
甲|jia3|A (placeholder for the sending party)
乙|yi3|B (placeholder for the person sent)
工作人员|gong1zuo4ren2yuan2|staff member
再|zai4|then additionally
写清楚|xie3 qing1chu5|write clearly
和这项|he2 zhe4 xiang4|and this (arrangement)
是核对文件的理由|shi4 he2dui4 wen2jian4 de5 li3you2|is the reason to verify the document
'''
lex = {}
for line in TABLE.strip().splitlines():
    surface, pinyin, gloss = line.split('|')
    assert surface not in lex
    lex[surface] = {'surface': surface, 'pinyin': pinyin, 'gloss': gloss, 'entry_id': 'e000644' if surface == '派' else None}
punctuation = set('。，：；、“”？！')
def segments(text):
    result = []
    at = 0
    ordered = sorted(lex, key=len, reverse=True)
    while at < len(text):
        if text[at].isspace():
            at += 1
            continue
        if text[at] in punctuation:
            result.append({'surface': text[at], 'pinyin': None, 'gloss': None, 'entry_id': None})
            at += 1
            continue
        candidate = next((s for s in ordered if text.startswith(s, at)), None)
        if candidate is None:
            raise ValueError(f'Unauthored chunk at {text[at:]!r} in {text!r}')
        result.append(copy.deepcopy(lex[candidate]))
        at += len(candidate)
    return result

def main():
    packet_path = BASE / 'packets/AUTH-644-644-v2.json'
    packet = starter.read(packet_path)
    obj_path = ROOT / packet['items'][0]['objective_path']
    objective = starter.read(obj_path)
    assert starter.file_hash(obj_path) == packet['items'][0]['objective_file_sha256']
    assert objective == packet['items'][0]['objective']
    for path, sha in packet['input_hashes'].items():
        assert starter.file_hash(ROOT / path) == sha, path
    job = packet['items'][0]['job']
    for item in semantic.values():
        item['segments'] = segments(item['text'])
        item['field_segments'] = [{'path': path, 'segments': segments(value)} for path, value in field_coverage.discover_fields(item)]
    semantic_path = OWN / 'e000644-semantic.json'
    starter.save(semantic_path, semantic)
    reloaded = starter.read(semantic_path)
    bundle = starter.assemble(objective, job, reloaded)
    bundle_path = OWN / 'e000644-preflight-001.json'
    starter.save(bundle_path, bundle)
    errors = starter.validate_bundle(starter.read(bundle_path))
    assert not errors, errors
    summary = {
        'recorded_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'packet_sha256': starter.file_hash(packet_path),
        'objective_file_sha256': starter.file_hash(obj_path),
        'objective_sha256': starter.objective_hash(objective),
        'job_sha256': starter.digest(job),
        'semantic_path': str(semantic_path.relative_to(ROOT)),
        'semantic_sha256': starter.file_hash(semantic_path),
        'preflight_path': str(bundle_path.relative_to(ROOT)),
        'preflight_sha256': starter.file_hash(bundle_path),
        'validation_errors': errors,
        'han_characters': sum('\u3400' <= c <= '\u9fff' for c in passage),
        'asset_bindings': [{'asset_id': a['id'], 'revision': a['revision'], 'content_sha256': starter.common.content_hash(a), 'asset_sha256': starter.digest(a), 'family_id': a['content_family_id']} for a in bundle['assets']],
        'flags': bundle['flags'],
        'independent_review': 'pending; author preflight only',
    }
    starter.save(OWN / 'validation-001.json', summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
