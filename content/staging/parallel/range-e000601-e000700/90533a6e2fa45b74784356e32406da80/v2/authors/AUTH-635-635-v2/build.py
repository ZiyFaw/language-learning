import json, sys, re, copy
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41')
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'
OWN=BASE/'authors/AUTH-635-635-v2'
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter
# Each map row is manually authored contextual support, not dictionary inference.
ROWS='''采用\tcai3 yong4\temploy a method as the way of doing a task
老师\tlao3 shi1\tteacher
这种方法\tzhe4 zhong3 fang1 fa3\tthis method
课堂方法\tke4 tang2 fang1 fa3\tclassroom method
是\tshi4\tis
小组讨论\txiao3 zu3 tao3 lun4\tsmall-group discussion
读\tdu2\tread
例句\tli4 ju4\texample sentence
了解\tliao3 jie3\tunderstand
的意思\tde5 yi4 si5\tthe meaning of
表示\tbiao3 shi4\tmeans
实际使用\tshi2 ji4 shi3 yong4\tactually employ
某种方法\tmou3 zhong3 fang1 fa3\ta particular method
这是\tzhe4 shi4\tthis is
配送组\tpei4 song4 zu3\tdispatch team
的\tde5\tmodifier linking the description to the following noun
工作记录\tgong1 zuo4 ji4 lu4\twork note
包裹排列\tbao1 guo3 pai2 lie4\tarrangement of parcels
有\tyou3\tthere exists
一种方法\tyi1 zhong3 fang1 fa3\tone method
名称\tming2 cheng1\tname
颜色排列法\tyan2 se4 pai2 lie4 fa3\tmethod of arranging by color
记录日期\tji4 lu4 ri4 qi1\tnote date
六月三日\tliu4 yue4 san1 ri4\tJune third
记录人\tji4 lu4 ren2\tperson recording the note
小林\txiao3 lin2\tXiaolin (name)
地点\tdi4 dian3\tlocation
北门\tbei3 men2\tnorth gate
配送工作\tpei4 song4 gong1 zuo4\tdispatch work
听\tting1\tlisten to
录音\tlu4 yin1\trecording
回答\thui2 da2\tanswer
这个问题\tzhe4 ge4 wen4 ti2\tthis question
短文\tduan3 wen2\tshort passage
目前\tmu4 qian2\tcurrently
与\tyu3\twith respect to
的关系\tde5 guan1 xi5\tthe relation to
是什么\tshi4 shen2 me5\twhat is it
使用\tshi3 yong4\temploy
只讨论\tzhi3 tao3 lun4\tonly discusses
拒绝使用\tju4 jue2 shi3 yong4\trejects using
说明\tshuo1 ming2\tstate; indicate
在工作中\tzai4 gong1 zuo4 zhong1\tin the work
使用这种方法\tshi3 yong4 zhe4 zhong3 fang1 fa3\temploy this method
我\two3\tI
你\tni3\tyou
向\txiang4\tto (the person addressed)
辅导老师\tfu3 dao3 lao3 shi1\ttutor
介绍\tjie4 shao4\tintroduce; describe
个人复习方法\tge4 ren2 fu4 xi2 fang1 fa3\tpersonal review method
每天\tmei3 tian1\tevery day
看卡片\tkan4 ka3 pian4\tlook at flashcards
复习词语\tfu4 xi2 ci2 yu3\treview vocabulary
用\tyong4\tuse
复习方法\tfu4 xi2 fang1 fa3\treview method
怎么\tzen3 me5\thow
卡片\tka3 pian4\tflashcards
请\tqing3\tplease (request)
口头回答\tkou3 tou2 hui2 da2\tanswer aloud
社区厨房\tshe4 qu1 chu2 fang2\tcommunity kitchen
测量\tce4 liang2\tmeasure
食物浪费\tshi2 wu4 lang4 fei4\tfood waste
方法\tfang1 fa3\tmethod
记录\tji4 lu4\trecord
剩饭\tsheng4 fan4\tleftover cooked rice
碗数\twan3 shu4\tnumber of bowlfuls
志愿者\tzhi4 yuan4 zhe3\tvolunteer
给\tgei3\tto (the report audience)
其他\tqi2 ta1\tother
写两句话\txie3 liang3 ju4 hua4\twrite two sentences
我们\two3 men5\twe
厨房\tchu2 fang2\tkitchen
再\tzai4\tthen
因为\tyin1 wei4\tbecause
说明理由\tshuo1 ming2 li3 you2\tgive the reason
容易记录\trong2 yi4 ji4 lu4\teasy to record
第一句\tdi4 yi1 ju4\tfirst sentence
说明方法\tshuo1 ming2 fang1 fa3\tstate the method
第二句\tdi4 er4 ju4\tsecond sentence
写\txie3\twrite
简短报告\tjian3 duan3 bao4 gao4\tbrief report
'''
MAP={}
for row in ROWS.strip().splitlines():
    a,b,c=row.split('\t'); MAP[a]=(b,c)
# Do not allow a support chunk to hide the exact target.
assert all('采用' not in s or s=='采用' for s in MAP), 'split target-bearing chunks explicitly'

def seg(s):
    out=[]; pos=0
    for_unused=0
    while pos<len(s):
        if s[pos].isspace(): pos+=1; continue
        keys=[k for k in MAP if s.startswith(k,pos)]
        if keys:
            k=max(keys,key=len); p,g=MAP[k]; out.append(dict(surface=k,entry_id='e000635' if k=='采用' else None,gloss=g,pinyin=p)); pos+=len(k)
        elif not s[pos].isalnum():
            out.append(dict(surface=s[pos],entry_id=None,gloss=None,pinyin=None)); pos+=1
        else: raise ValueError('Unscaffolded text: '+s[pos:])
    return out

def B(zh,en): return {'zh':zh,'en':en}

def item(text,instructions,payload,grammar):
    x={'text':text,'instructions':instructions,'payload':payload,'grammar_prerequisites':grammar,'segments':seg(text)}
    x['field_segments']=[{'path':p,'segments':seg(t)} for p,t in starter.field_coverage.discover_fields(x)]
    return x

intro_text='老师采用这种方法。'
intro=item(intro_text,B('课堂方法是小组讨论。读例句，了解“采用”的意思。','The classroom method is small-group discussion. Read the example to understand 采用.'),{
'explanation_en':'采用 means to adopt or employ a method as the way of doing a task. Here a teacher employs small-group discussion in a classroom lesson: pupils discuss a question in small groups. This lesson teaches an affirmative subject + 采用 + identified method, describing current employment.',
'meaning_zh':'采用表示实际使用某种方法。',
'example':{'zh':intro_text,'en':'The teacher employs this method.','pinyin':'lao3 shi1 cai3 yong4 zhe4 zhong3 fang1 fa3.'},
'usage_notes':['这种方法 means this method and refers here to small-group discussion. The whole phrase is scaffolded; do not infer classifier knowledge.','An explicit person/group is the subject; the object identifies a method. Merely discussing a method does not establish its employment.','The word alone does not say that the method is new, successful, exclusive or permanent. This practice does not teach adoption decisions, future plans or aspect.'],
'pronunciation_notes':['Read the whole target as cai3 yong4, matching the frozen source.']},['g-svo'])

passage='这是配送组的工作记录。包裹排列有一种方法，名称是颜色排列法。配送组采用这种方法。记录日期是六月三日，记录人是小林，地点是北门。'
question={'id':'q1','prompt':B('配送组目前与这种方法的关系是什么？','What is the dispatch team’s current relation to this method?'),
'options':[{'id':'A','text':B('配送组目前只讨论这种方法。','The dispatch team currently only discusses this method.')},{'id':'B','text':B('配送组目前使用这种方法。','The dispatch team currently employs this method.')},{'id':'C','text':B('配送组目前拒绝使用这种方法。','The dispatch team currently rejects using this method.')}],
'answer':'B','explanation':B('“采用”说明配送组在工作中使用这种方法。','采用 states that the dispatch team employs this method in its work; it does not mean merely discussing or rejecting it.'),
'evidence_quote':'配送组采用这种方法。','target_dependent':True}
receptive_payload={'scenario':B('配送工作记录。','A dispatch-work note.'),'questions':[question],
'pinyin':'zhe4 shi4 pei4 song4 zu3 de5 gong1 zuo4 ji4 lu4. bao1 guo3 pai2 lie4 you3 yi1 zhong3 fang1 fa3, ming2 cheng1 shi4 yan2 se4 pai2 lie4 fa3. pei4 song4 zu3 cai3 yong4 zhe4 zhong3 fang1 fa3. ji4 lu4 ri4 qi1 shi4 liu4 yue4 san1 ri4, ji4 lu4 ren2 shi4 xiao3 lin2, di4 dian3 shi4 bei3 men2.',
'translation_en':'This is the dispatch team’s work note. There is a method of arranging parcels called the color-arrangement method. The dispatch team employs this method. The note date is June 3, the person recording it is Xiaolin, and the location is the north gate.',
'practice_evidence_scope':'support_assisted_meaning_practice; full translation and target gloss disclose the tested relation; no independent assessment claim'}
lp=copy.deepcopy(receptive_payload); lp.update({'speakers':[{'id':'narrator','role':'Staff member reading a work note'}],'turns':[{'speaker':'narrator','text':passage}],'delivery_notes':['Read as a neutral work note, with natural sentence pauses. No acted procedure or added comments.'],'pronunciation_notes':['采用: cai3 yong4; read the method label as yan2 se4 pai2 lie4 fa3.']})
listen=item(passage,B('听录音，回答这个问题。','Listen to the recording and answer the question.'),lp,['g-svo','g-possessive-de'])
read=item(passage,B('读短文，回答这个问题。','Read the passage and answer the question.'),copy.deepcopy(receptive_payload),['g-svo','g-possessive-de'])
sp_text='我采用这种方法。'
speak=item(sp_text,B('请口头回答。','Answer aloud.'),{
'scenario':B('你向辅导老师介绍个人复习方法：每天看卡片，复习词语。','You describe your personal review routine to a tutor: every day you look at flashcards to review vocabulary. This is your current routine.'),
'goal':B('用“我采用这种方法”说明你目前的复习方法。','Use 我采用这种方法 (I employ this method) to state your current review method.'),
'opening':B('你目前怎么复习词语？','Tutor: How do you currently review vocabulary?'),
'example_response':{'zh':sp_text,'en':'I employ this method.','pinyin':'wo3 cai3 yong4 zhe4 zhong3 fang1 fa3.'},
'reference_visibility':'post_submission_only','completion_protocol':'rehearsal_only',
'common_mistakes':[{'mistake':'我采用卡片。','correction':'我采用这种方法。','explanation_en':'For this task, point to the described review method with 这种方法. Cards name an object rather than the identified method. This is a correction to the selected practice frame, not a claim that every other construction is ungrammatical.'}]},['g-svo','g-possessive-de'])
wr_text='我们采用这种方法。因为碗数容易记录。'
write=item(wr_text,B('写简短报告。','Write a brief report.'),{
 'task':B('社区厨房测量食物浪费，方法是每天记录剩饭的碗数。你是志愿者，给其他志愿者写两句话：用“我们＋采用＋这种方法”说明厨房目前的方法；再用“因为”说明理由：碗数容易记录。','The community kitchen measures food waste by recording the number of bowlfuls of leftover cooked rice each day. You are a volunteer. Write two sentences to the other volunteers: use 我们 + 采用 + 这种方法 to state the kitchen’s current method; then use 因为 (because) to give the reason for employing this method: the number of bowlfuls is easy to record.'),
 'target_construction':'Explicit group subject + 采用 + an identified method; separate 因为 reason sentence.',
 'expectations':B('第一句说明方法，用“我们＋采用＋这种方法”。第二句用“因为”说明理由：碗数容易记录。','In sentence one, state the method using 我们 + 采用 + 这种方法. In sentence two, use 因为 to give the reason for employing it: the bowlful count is easy to record.'),
 'content_guidance':{'0':'No relevant method report, or no reason: content 0 even if the method statement is correct.','1':'Relevant method report with a thin reason (for example, merely saying it is good), or a stated reason with an incomplete method report.','2':'Reports the group’s current employment of the supplied bowl-count method and gives the supplied concrete reason that the bowlful count is easy to record.'},
 'usage_guidance':{'0':'Target method-employment relation is absent or unintelligible.','1':'Meaning is recoverable but target subject–verb–method order or the requested separate 因为 sentence is faulty.','2':'Uses an explicit group subject + 采用 + the identified method, followed by a clear separate 因为 reason sentence. Score usage separately from content.'},
 'reference_response':wr_text,
 'reference_translation_en':'We employ this method. Because the number of bowlfuls is easy to record.',
 'reference_explanation':'The first sentence states the group’s current employment of the bowl-count method supplied in the prompt. The separate because sentence justifies employing that same method through ease of recording the count. It does not explain why food is wasted or how waste is caused.',
 'acceptable_variation':['The subject may name the kitchen explicitly instead of 我们, while keeping an explicit group + 采用 + the identified method and a separate reason sentence.','Equivalent wording for the supplied concrete recording reason is acceptable.'],
 'common_failures':['Omitting the reason gives content 0; a vague good-method reason is thin and may receive content 1.','Using the noun cards or people as the target object does not identify the supplied measurement method.','A reason about the cause of food waste does not justify employing the measurement method.'],
 'reference_visibility':'post_submission_only','feedback_visibility':'post_submission_only','reason_required':True,'missing_reason_content_score':0,'thin_reason_content_score':1},['g-svo','g-possessive-de','g-reason-yinwei'])
semantic={'introduction':intro,'listening':listen,'reading':read,'speaking':speak,'writing':write}
starter.save(OWN/'e000635-semantic.json',semantic)
print('saved',len(passage),sum('\u3400'<=c<='\u9fff' for c in passage))
