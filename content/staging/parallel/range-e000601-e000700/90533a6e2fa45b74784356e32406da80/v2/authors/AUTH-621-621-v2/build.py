"""Owned author-selected text and contextual scaffolds; no dictionary lookup."""
import copy
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[8]
sys.path.insert(0, str(ROOT / 'content/production/starter'))
import starter
import field_coverage

HERE = Path(__file__).resolve().parent
PACKET = HERE.parents[1] / 'packets/AUTH-621-621-v2.json'
packet = json.loads(PACKET.read_text())
item = packet['items'][0]

def bi(zh, en):
    return {'zh': zh, 'en': en}

intro = '我去俄罗斯看外婆。'
passage = '我们队下周去俄罗斯比赛。大家周一早上八点在俱乐部门口集合。请带运动鞋和水。出发前，请检查行李，也请检查比赛用的衣服。'
spoken = '我去俄罗斯修机器，请帮我订票。'
written = '我去俄罗斯，因为我想参加绘画班，学习画人。请支持我的学习计划。'

question = {
    'id': 'q1',
    'prompt': bi('我们队去的国家，英语名称是什么？', 'What is the English name of the country our team is going to?'),
    'options': [
        {'id': 'A', 'text': bi('英语名称是 Canada。', 'The English name is Canada.')},
        {'id': 'B', 'text': bi('英语名称是 Russia。', 'The English name is Russia.')},
        {'id': 'C', 'text': bi('英语名称是 Italy。', 'The English name is Italy.')},
    ],
    'answer': 'B',
    'explanation': bi('“我们队下周去俄罗斯比赛”说明目的地；这个国名的英语名称是 Russia。', 'The clause says the team is going to 俄罗斯 for a match; the English country name is Russia.'),
    'evidence_quote': '我们队下周去俄罗斯比赛',
    'target_dependent': True,
}
receptive = {
    'scenario': bi('俱乐部的球队通知。', 'A club notice for its sports team.'),
    'questions': [question],
    'pinyin': 'Wo3 men5 dui4 xia4 zhou1 qu4 E2 luo2 si1 bi3 sai4. Da4 jia1 zhou1 yi1 zao3 shang5 ba1 dian3 zai4 ju4 le4 bu4 men2 kou3 ji2 he2. Qing3 dai4 yun4 dong4 xie2 he2 shui3. Chu1 fa1 qian2, qing3 jian3 cha2 xing2 li5, ye3 qing3 jian3 cha2 bi3 sai4 yong4 de5 yi1 fu5.',
    'translation_en': 'Our team is going to Russia next week for a match. Everyone should meet at the club entrance at eight on Monday morning. Please bring sports shoes and water. Before departure, please check your luggage and also check the clothes for the match.',
}
semantic = {
    'introduction': {
        'text': intro,
        'instructions': bi('学习词义和例句。', 'Study the meaning and example.'),
        'grammar_prerequisites': ['g-svo'],
        'payload': {
            'explanation_en': '俄罗斯 names the country Russia. In an explicit subject + 去 + 俄罗斯 clause, it names the destination of going or travel.',
            'meaning_zh': '俄罗斯是国名，对应英语 Russia；这里指去的目的地。',
            'example': {'zh': intro, 'en': 'I am going to Russia to visit my maternal grandmother.', 'pinyin': 'Wo3 qu4 E2 luo2 si1 kan4 wai4 po2.'},
            'usage_notes': ['A family member gives a relative an update about visiting her maternal grandmother. The explicit subject is 我; 去 introduces the destination 俄罗斯. The final phrase 看外婆 supplies the separately scaffolded visit purpose. The country name alone does not express purpose or completed arrival.'],
            'pronunciation_notes': ['Keep the whole proper name reading E2 luo2 si1, including capital E. Do not read or translate the three characters separately.'],
        },
    },
    'listening': {
        'text': passage,
        'instructions': packet['receptive_directions']['listening'],
        'grammar_prerequisites': ['g-svo', 'g-time-before-verb', 'g-location-zai', 'g-possessive-de'],
        'payload': {**copy.deepcopy(receptive), 'speakers': [{'id': 'notice', 'role': 'club coordinator'}], 'turns': [{'speaker': 'notice', 'text': passage}], 'delivery_notes': 'One calm practical announcement; pause at sentence boundaries. No audio has been produced.', 'pronunciation_notes': 'Read the target country name E2 luo2 si1. Support readings are supplied in contextual annotations.'},
    },
    'reading': {
        'text': passage,
        'instructions': packet['receptive_directions']['reading'],
        'grammar_prerequisites': ['g-svo', 'g-time-before-verb', 'g-location-zai', 'g-possessive-de'],
        'payload': copy.deepcopy(receptive),
    },
    'speaking': {
        'text': spoken,
        'instructions': bi('根据情境，用目标词的意思作答。', 'Respond to the situation using the target meaning.'),
        'grammar_prerequisites': ['g-svo', 'g-location-zai'],
        'payload': {
            'scenario': bi('你是维修员，去俄罗斯修机器。你在旅行社，需要订票。', 'You are a repair worker going to Russia to repair a machine. You are at a travel agency and need to book a ticket.'),
            'goal': bi('用“我去俄罗斯”告诉工作人员目的地，并提出订票请求。', 'Use a complete “I + go + Russia” clause with 俄罗斯 to tell the agent your destination and request a ticket booking.'),
            'opening': bi('请先告诉我你去哪里，再说你需要什么帮助。', 'Please first tell me where you are going, then say what help you need.'),
            'example_response': {'zh': spoken, 'en': 'I am going to Russia to repair a machine. Please help me book a ticket.', 'pinyin': 'Wo3 qu4 E2 luo2 si1 xiu1 ji1 qi4, qing3 bang1 wo3 ding4 piao4.'},
            'reference_visibility': 'post_submission_only',
            'completion_protocol': 'rehearsal_only',
            'common_mistakes': [{
                'mistake': '我俄罗斯去，请帮我订票。',
                'correction': '我去俄罗斯，请帮我订票。',
                'mistake_en': 'Intended ordinary destination clause, but with the country placed before 去: “I Russia go; please help me book a ticket.”',
                'correction_en': 'I am going to Russia; please help me book a ticket.',
                'explanation': bi('这里练习普通的目的地表达：主语后用“去”，再说国名。', 'For the ordinary destination clause practiced here, put 去 after the explicit subject and the country name after 去. This correction concerns the selected plain clause; it does not rule out marked discourse arrangements in other contexts.'),
            }],
        },
    },
    'writing': {
        'text': written,
        'instructions': bi('写出你的回答，并说明理由。', 'Write a response and give a reason.'),
        'grammar_prerequisites': ['g-svo', 'g-reason-yinwei', 'g-possessive-de'],
        'payload': {
            'task': bi('你是学生，想参加绘画班，学习画人。给导师写一个学习访问支持申请。用“我去俄罗斯”说明目的地，并用“因为”说明个人学习理由。目的地表达和理由都会评分。', 'You are a student who wants to join a drawing class to learn to draw people. Write a short request to your adviser for support for a study visit. State the destination with an explicit “I + go + Russia” clause using 俄罗斯, and use 因为 to give your personal study reason. Both the destination expression and the reason are scored.'),
            'target_construction': 'Explicit subject + 去 + 俄罗斯, followed by a personal study reason introduced with 因为.',
            'expectations': bi('说明去俄罗斯，说明参加绘画班的个人学习理由，并请求支持。', 'State that you are going to Russia, explain your personal learning reason for joining the drawing class, and request support.'),
            'content_guidance': {'0': 'No required personal study reason, or an irrelevant/nonresponsive answer. Missing reason always gives content 0.', '1': 'A relevant reason is stated but thin, such as merely wanting to study, or the support request/learning detail is incomplete.', '2': 'A clear support request connects the study visit to joining the drawing class and the personal aim of learning to draw people.'},
            'usage_guidance': {'0': 'Does not use the country name with the intended Russia destination meaning, or does not form an intelligible destination clause.', '1': 'The Russia destination is understandable but the required explicit subject + 去 + 俄罗斯 practice form has a word-order or completeness problem.', '2': 'Uses an explicit subject followed by 去 and 俄罗斯 naturally to identify the travel destination.'},
            'reference_response': written,
            'reference_explanation': 'The reference states the destination in 我去俄罗斯 and uses 因为 to connect it to the personal goal of joining a drawing class and learning to draw people. The closing asks the adviser to support the study plan. Neither travelling alone nor the country name guarantees a skill gain.',
            'acceptable_variation': ['The learner may give a different explicit personal drawing goal, such as improving portrait drawing, while retaining the country destination clause, class connection, reason, and support request.', 'A longer explicit subject is acceptable if 去 is followed by the full country name. A valid alternative construction can communicate meaning but receives the task-form usage score described above rather than being declared ungrammatical.'],
            'common_failures': ['A destination alone supplies no reason and receives content 0.', 'Saying only that one likes study is a thin reason and can receive content 1.', 'Do not treat the country name as a language, a person, or a city.'],
            'reference_visibility': 'post_submission_only',
            'reason_required': True,
            'missing_reason_content_score': 0,
            'thin_reason_content_score': 1,
            'feedback_visibility': 'post_submission_only',
        },
    },
}

# Every gloss/reading below was selected for these exact authored contexts.
# Longest-match expansion only repeats these reviewed choices; it infers no sense.
TABLE = [
('俄罗斯','Russia (country)','E2 luo2 si1'),
('我们队','our team','wo3 men5 dui4'),('下周','next week','xia4 zhou1'),
('我','I; me','wo3'),('去','go to','qu4'),('看','visit','kan4'),('外婆','maternal grandmother','wai4 po2'),
('比赛','match; compete in a match','bi3 sai4'),('大家','everyone','da4 jia1'),
('周一','Monday','zhou1 yi1'),('早上','morning','zao3 shang5'),('八点','eight oclock','ba1 dian3'),
('在','at','zai4'),('俱乐部','club','ju4 le4 bu4'),('门口','entrance','men2 kou3'),('集合','meet; assemble','ji2 he2'),
('请','please','qing3'),('带','bring','dai4'),('运动鞋','sports shoes','yun4 dong4 xie2'),('和','and','he2'),('水','water','shui3'),
('出发前','before departure','chu1 fa1 qian2'),('检查','check','jian3 cha2'),('行李','luggage','xing2 li5'),('也','also','ye3'),
('用的','used for (modifier)','yong4 de5'),('衣服','clothes','yi1 fu5'),
('听','listen to','ting1'),('录音','recording','lu4 yin1'),('回答','answer; response','hui2 da2'),('这个','this','zhe4 ge5'),('问题','question','wen4 ti2'),
('读','read','du2'),('短文','short passage','duan3 wen2'),('学习','study; learn','xue2 xi2'),('词义','word meaning','ci2 yi4'),('例句','example sentence','li4 ju4'),
('是','is','shi4'),('国名','country name','guo2 ming2'),('对应','corresponds to','dui4 ying4'),('英语','English','ying1 yu3'),('这里','here','zhe4 li3'),('指','refers to','zhi3'),('的','modifier/possessive marker','de5'),('目的地','destination','mu4 di4 di4'),
('球队','sports team','qiu2 dui4'),('通知','notice','tong1 zhi1'),('国家','country','guo2 jia1'),('名称','name','ming2 cheng1'),('什么','what','shen2 me5'),('说明','state; explain; indicates','shuo1 ming2'),
('根据','according to','gen1 ju4'),('情境','situation','qing2 jing4'),('用','use','yong4'),('目标词','target word','mu4 biao1 ci2'),('意思','meaning','yi4 si5'),('作答','respond','zuo4 da2'),
('你','you','ni3'),('维修员','repair worker','wei2 xiu1 yuan2'),('修','repair','xiu1'),('机器','machine','ji1 qi4'),('旅行社','travel agency','lv3 xing2 she4'),('需要','need','xu1 yao4'),('订票','book a ticket','ding4 piao4'),
('告诉','tell','gao4 su5'),('工作人员','staff member; agent','gong1 zuo4 ren2 yuan2'),('并','and','bing4'),('提出','make; put forward','ti2 chu1'),('请求','request','qing3 qiu2'),
('先','first','xian1'),('哪里','where','na3 li3'),('再','then','zai4'),('说','say','shuo1'),('帮助','help','bang1 zhu4'),('帮','help','bang1'),
('练习','practice','lian4 xi2'),('普通','ordinary','pu3 tong1'),('表达','expression','biao3 da2'),('主语','subject','zhu3 yu3'),('后','after','hou4'),
('写出','write out','xie3 chu1'),('你的','your','ni3 de5'),('理由','reason','li3 you2'),('学生','student','xue2 sheng5'),('想','want to','xiang3'),('参加','join','can1 jia1'),('绘画班','drawing class','hui4 hua4 ban1'),('画人','draw people','hua4 ren2'),
('给','to (recipient)','gei3'),('导师','adviser','dao3 shi1'),('写','write','xie3'),('一个','one; a','yi1 ge5'),('访问','visit','fang3 wen4'),('支持','support','zhi1 chi2'),('申请','request; application','shen1 qing3'),
('因为','because','yin1 wei4'),('个人','personal','ge4 ren2'),('和理由','and the reason','he2 li3 you2'),('都会','will both','dou1 hui4'),('评分','be scored; score','ping2 fen1'),('计划','plan','ji4 hua4'),
('Canada','Canada (requested English country label)','Canada (English label; no Mandarin reading)'),('Russia','Russia (requested English country label)','Russia (English label; no Mandarin reading)'),('Italy','Italy (requested English country label)','Italy (English label; no Mandarin reading)'),
]
lookup = {s: (g,p) for s,g,p in TABLE}
ordered = sorted(lookup, key=len, reverse=True)
def segments(text):
    result=[]
    at=0
    while at<len(text):
        if text[at].isspace(): at+=1; continue
        if not text[at].isalnum():
            result.append({'surface':text[at],'entry_id':None,'gloss':None,'pinyin':None}); at+=1; continue
        match=next((s for s in ordered if text.startswith(s,at)),None)
        if match is None: raise ValueError('Missing manually authored scaffold at '+text[at:])
        gloss,pinyin=lookup[match]
        # Explicitly chosen contextual distinctions, not dictionary candidates.
        if match=='比赛': gloss='match' if text.startswith('用的',at+2) else 'compete in a match'
        if match=='回答': gloss='response' if text[:at].endswith(('你的','写出你的')) else 'answer'
        if match=='说明': gloss='explain' if text.startswith(('个人','参加','理由'),at+2) else 'state'
        if match=='我': gloss='me' if text[:at].endswith(('帮','告诉')) else 'I'
        if match=='集合': gloss='meet'
        if match=='作答': gloss='respond'
        if match=='请求': gloss='request'
        if match=='提出': gloss='make'
        if match=='申请': gloss='request'
        if match=='评分': gloss='be scored'
        if match=='一个': gloss='a'
        if match=='学习': gloss='learning' if text.startswith(('访问','理由','计划'),at+2) else 'learn'
        result.append({'surface':match,'entry_id':'e000621' if match=='俄罗斯' else None,'gloss':gloss,'pinyin':pinyin})
        at+=len(match)
    return result

for kind, data in semantic.items():
    data['segments']=segments(data['text'])
    data['field_segments']=[{'path':path,'segments':segments(text)} for path,text in field_coverage.discover_fields(data)]

semantic_path=HERE/'e000621-semantic-r2.json'
starter.save(semantic_path,semantic)
# Re-read the exact saved semantic bytes before dry assembly.
saved=starter.read(semantic_path)
assert hashlib.sha256((ROOT/'content/production/starter/starter.py').read_bytes()).hexdigest()==packet['validator_sha256']
bundle=starter.assemble(item['objective'],item['job'],saved)
errors=starter.validate_bundle(bundle)
assert not errors, errors
starter.save(HERE/'e000621-dry-bundle-r2.json',bundle)
starter.save(HERE/'validation-r2.json',{'semantic_sha256':starter.file_hash(semantic_path),'valid':True,'errors':errors,'record_count':len(bundle['assets']),'han_count':sum('\u3400'<=c<='\u9fff' for c in passage),'validator_sha256':packet['validator_sha256'],'saved_source_reloaded':True,'independent_review':'pending'})
print(json.dumps({'valid':True,'semantic':str(semantic_path),'sha256':starter.file_hash(semantic_path),'han_count':len([c for c in passage if '\u3400'<=c<='\u9fff'])}))
