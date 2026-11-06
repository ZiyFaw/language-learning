import json,sys,copy,hashlib
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41');sys.path.insert(0,str(ROOT/'content/production/starter'));import starter
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'
packet=json.loads((BASE/'packets/AUTH-626-626-v2.json').read_text()); own=ROOT/packet['owned_path']
# All support meanings and readings below are manually chosen for these exact contexts.
raw='''工程|gong1 cheng2|engineering or construction undertaking (selected lesson sense)
这|zhe4|this
项|xiang4|classifier for an undertaking
很|hen3|degree marker before the evaluative adjective
大|da4|large in scale
重要|zhong4 yao4|important
学习|xue2 xi2|study
词义|ci2 yi4|word meaning
和|he2|and
例句|li4 ju4|example sentence
为|wei4|for the purpose of
建造|jian4 zao4|build; construct
安装|an1 zhuang1|install
或|huo4|or
改善|gai3 shan4|improve
实体|shi2 ti3|physical
结构|jie2 gou4|structure
系统|xi4 tong3|system
而|er2|linking the purpose to the action
组织|zu3 zhi1|organize
的|de5|modifier marker
工作|gong1 zuo4|work
导游|dao3 you2|tour guide
向|xiang4|to (recipient)
游客|you2 ke4|visitors
介绍|jie4 shao4|introduce
建桥|jian4 qiao2|bridge building
这里|zhe4 li3|here
指|zhi3|refers to
不是|bu4 shi4|is not
桥|qiao2|bridge
本身|ben3 shen1|itself
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
这个|zhe4 ge5|this
问题|wen4 ti2|question
读|du2|read
短文|duan3 wen2|short passage
地方|di4 fang1|local
说明会|shuo1 ming2 hui4|information briefing
上|shang4|at (an event)
发言|fa1 yan2|statement; speech
各位|ge4 wei4|everyone (polite address)
今天|jin1 tian1|today
我|wo3|I
同心|tong2 xin1|Together (neutral initiative name)
下月|xia4 yue4|next month
开始|kai1 shi3|begin
大家|da4 jia1|everyone
明天|ming2 tian1|tomorrow
可以|ke3 yi3|may; can
来|lai2|come
看|kan4|read; look at
计划|ji4 hua4|plan
也|ye3|also
提出|ti2 chu1|put forward
意见|yi4 jian4|comments
时间|shi2 jian1|time
是|shi4|is
上午|shang4 wu3|morning
九点|jiu3 dian3|nine o'clock
请|qing3|please
先|xian1|first
登记|deng1 ji4|register
按|an4|according to
本课|ben3 ke4|this lesson
中|zhong1|in
用法|yong4 fa3|usage
哪类|na3 lei4|what category of
安排|an1 pai2|planned activity
一项|yi1 xiang4|an undertaking (classifier phrase)
公众|gong1 zhong4|public
庆祝|qing4 zhu4|celebration
活动|huo2 dong4|activity
实体建造|shi2 ti3 jian4 zao4|physical construction
改进|gai3 jin4|improvement
一套|yi1 tao4|a set of
教学|jiao4 xue2|instructional
课程|ke4 cheng2|courses
选|xuan3|choose
这里的|zhe4 li3 de5|here (as modifier)
不说明|bu4 shuo1 ming2|does not specify
具体|ju4 ti3|specific
对象|dui4 xiang4|object
根据|gen1 ju4|based on
情境|qing2 jing4|situation
用|yong4|use
目标词|mu4 biao1 ci2|target word
作答|zuo4 da2|respond
你|ni3|you
医院|yi1 yuan4|hospital
通风|tong1 feng1|ventilation
小组|xiao3 zu3|team
成员|cheng2 yuan2|member
准备|zhun3 bei4|prepare
同事|tong2 shi4|colleague
讨论|tao3 lun4|discuss
人员|ren2 yuan2|personnel
说|shuo1|say
规模|gui1 mo2|scale
并|bing4|and
请求|qing3 qiu2|request
我们|wo3 men5|we
一起|yi4 qi3|together
说明|shuo1 ming2|explain
再|zai4|then
主语|zhu3 yu3|subject
后|hou4|after
直接|zhi2 jie1|directly
接|jie1|be followed by
形容词|xing2 rong2 ci2|adjective
前|qian2|before
不加|bu4 jia1|do not add
写|xie3|write
简短|jian3 duan3|brief
便条|bian4 tiao2|note
理由|li3 you2|reason
学校|xue2 xiao4|school
代表|dai4 biao3|representative
雨季|yu3 ji4|rainy season
需要|xu1 yao4|need to
加固|jia1 gu4|reinforce
屋顶|wu1 ding3|roof
向负责人|xiang4 fu4 ze2 ren2|to the person in charge
申请|shen1 qing3|apply for; request
优先|you1 xian1|priority; prioritized
资金|zi1 jin1|funds
评价|ping2 jia4|evaluate
因为|yin1 wei4|because
给出|gei3 chu1|give
保护|bao3 hu4|protect
学生|xue2 sheng5|pupils
安全|an1 quan2|safety
支持|zhi1 chi2|support
保证|bao3 zheng4|ensure
的安全|de5 an1 quan2|safety of (preceding person)
它|ta1|it
能|neng2|can; is able to
''' 
M={}
for line in raw.strip().splitlines():
 s,p,g=line.split('|');M[s]={'surface':s,'entry_id':'e000626' if s=='工程' else None,'gloss':g,'pinyin':p}
PUNCT='。，：；？！“”、（）'
def seg(t):
 out=[];i=0
 while i<len(t):
  if t[i].isspace():i+=1;continue
  if t[i] in PUNCT:out.append({'surface':t[i],'entry_id':None,'gloss':None,'pinyin':None});i+=1;continue
  matches=[s for s in M if t.startswith(s,i)]
  if not matches:raise ValueError((t,i,t[i:]))
  s=max(matches,key=len);out.append(copy.deepcopy(M[s]));i+=len(s)
 return out
def bi(zh,en):return {'zh':zh,'en':en}
def item(text,instructions,payload,grammar):return {'text':text,'instructions':instructions,'payload':payload,'grammar_prerequisites':grammar}
S={}
intro='这项工程很大。'
S['introduction']=item(intro,bi('学习词义和例句。','Study the meaning and example.'),{
'meaning_zh':'为建造、安装或改善实体结构或系统而组织的工作。',
'explanation_en':'In the selected use, 工程 names the organized undertaking to build, install, or improve a physical structure or system. During a visitor tour, a guide identifies the bridge-building undertaking and evaluates its scale. The undertaking is the work; the bridge is a physical result. This lesson does not adjudicate broader institutional or figurative uses.',
'example':{**bi(intro,'This project is large in scale.'),'pinyin':'Zhe4 xiang4 gong1 cheng2 hen3 da4.'},
'usage_notes':['Tour context: the guide is explaining bridge-building to visitors. No other practice situation uses this bridge or a work-versus-result explanation.','Explicit scaffold: 这 means this; 项 is the supplied classifier; together 这项工程 identifies this undertaking. This source also lists another classifier outside the selected practice frame.','Explicit scaffold: the identified noun phrase is followed directly by 很 + adjective. 很 supplies degree/predicate support; 大 evaluates scale. Do not insert 是 before 很大. Scale is supplied by the adjective, never entailed by the noun.','A completed undertaking may still be called 工程; unfinished status is not part of this meaning.'],
'pronunciation_notes':['Use the exact citation reading gong1 cheng2 as a whole word.']},[])
passage='各位，今天我介绍“同心”。这项工程很重要，下月开始。大家明天可以来看计划，也可以提出意见。时间是上午九点，请先登记。'
pin='Ge4 wei4, jin1 tian1 wo3 jie4 shao4 “Tong2 xin1”. Zhe4 xiang4 gong1 cheng2 hen3 zhong4 yao4, xia4 yue4 kai1 shi3. Da4 jia1 ming2 tian1 ke3 yi3 lai2 kan4 ji4 hua4, ye3 ke3 yi3 ti2 chu1 yi4 jian4. Shi2 jian1 shi4 shang4 wu3 jiu3 dian3, qing3 xian1 deng1 ji4.'
q={'id':'q1','prompt':bi('按本课中“工程”的用法，“同心”是哪类安排？','Using 工程 in the sense practiced in this lesson, what kind of undertaking is “Together”?'),'options':[{'id':'A','text':bi('一项公众庆祝活动。','A public celebration activity.')},{'id':'B','text':bi('一项实体建造或改进工作。','An undertaking of physical construction or improvement.')},{'id':'C','text':bi('一套教学课程。','A programme of instructional courses.')}],'answer':'B','evidence_quote':'这项工程很重要','explanation':bi('本课中，“工程”指实体建造或改进工作；这里不说明具体对象。','In the selected lesson sense, 工程 names a physical engineering or construction undertaking. No precise structure, branch, completion state, or result is specified. Broader institutional or figurative uses remain outside this scoped question; the neutral announcement alone does not exclude every broader use.'),'target_dependent':True}
recept={'scenario':bi('地方说明会上的发言。','An official speaks at a local public-information briefing.'),'questions':[q],'pinyin':pin,'translation_en':'Everyone, today I am introducing “Together”. This project is important and begins next month. Everyone may come tomorrow to read the plan and may also offer comments. The time is nine in the morning; please register first.','translation_visibility':'post_submission_only','target_gloss_visibility':'post_submission_only','support_notes':'Before answering, offer only non-target contextual scaffolds; withhold the target gloss and full translation. This question is explicitly scoped to the selected lesson sense.','grammar_scaffolds':['这 + 项 + 工程 identifies this undertaking; 很 + 重要 is an adjective predicate without 是.','下月/明天 precede the predicate; 可以 means permission/possibility here; 来看 is come to read; 也 adds another permission; 是 identifies the time; 请 marks a polite request.']}
S['listening']=item(passage,packet['receptive_directions']['listening'],{**copy.deepcopy(recept),'speakers':[{'id':'official','role':'official addressing the briefing audience'}],'turns':[{'speaker':'official','text':passage}],'delivery_notes':'One official speaks calmly. Pause at sentence boundaries. Written script only.','pronunciation_notes':'Target reading gong1 cheng2; Together is the neutral name Tong2 xin1.'},['g-svo','g-shi','g-time-before-verb'])
S['reading']=item(passage,packet['receptive_directions']['reading'],copy.deepcopy(recept),['g-svo','g-shi','g-time-before-verb'])
speech='这项工程很大。请和我一起讨论人员安排。'
S['speaking']=item(speech,bi('根据情境，用目标词作答。','Respond to the situation using the target word.'),{
'scenario':bi('你是医院通风系统安装小组的成员。你准备和同事讨论人员安排。','You are on a crew preparing to install a ventilation system in a hospital. You are about to discuss staffing with a colleague.'),
'goal':bi('用“这项工程”说工作规模，并请求讨论人员安排。','Use 这项工程 with a simple adjective predicate to describe the scale of the undertaking, and ask to discuss staffing.'),
'opening':bi('请先说明工作规模，再说人员安排。','Please first describe the scale of the work, then raise staffing.'),
'example_response':{**bi(speech,'This project is large in scale. Please discuss staffing with me.'),'pinyin':'Zhe4 xiang4 gong1 cheng2 hen3 da4. Qing3 he2 wo3 yi4 qi3 tao3 lun4 ren2 yuan2 an1 pai2.'},
'common_mistakes':[{'mistake':'这项工程是很大。','correction':'这项工程很大。','mistake_en':'Intended neutral evaluation: this project is large, with an unnecessary 是 before 很大.','correction_en':'This project is large in scale.','explanation':bi('这里，主语后直接接“很大”；“很”前不加“是”。','For the neutral adjective predicate practiced here, use subject + 很大. The correction is scoped to this plain evaluation; emphatic 是 in other discourse contexts is not being ruled out.')}],
'reference_visibility':'post_submission_only','completion_protocol':'rehearsal_only',
'grammar_scaffolds':['这 + 项 + 工程 identifies the known installation undertaking; 很 + 大 evaluates scale directly.','请 politely requests discussion. In 和我一起, 和 means with, 我 is me, 一起 means together. 通风系统安装 means installation of a ventilation system and is supplied contextual vocabulary.']},['g-shi','g-svo'])
writing='这项工程很重要，因为它能保护学生的安全。请优先支持这项工程。'
S['writing']=item(writing,bi('写简短便条，并说明理由。','Write a brief note and give a reason.'),{
'task':bi('你是学校代表。雨季前需要加固屋顶。向负责人写简短便条，申请优先资金支持。用“这项工程很重要”评价工作，并用“因为”给出保护学生安全的理由。','You represent a school whose roof needs reinforcement before the rainy season. Write a brief note to the person in charge requesting priority funding. Evaluate the undertaking using 这项工程很重要, and use 因为 to give a reason connected to protecting pupils.'),
'expectations':bi('用“这项工程”评价工作，申请优先支持，并给出保护学生安全的理由。','Use 这项工程 with an evaluative adjective predicate, request priority support, and give a reason connected to pupil safety.'),
'target_construction':'这项工程 + 很重要 as an affirmative adjective predicate; 因为 introduces the required safety reason.',
'content_guidance':{'0':'No required reason, or an irrelevant response. Missing reason always scores content 0.','1':'A relevant reason is stated but thin, for example simply saying the roof needs work without connecting it to pupil safety; or the support request is incomplete.','2':'Requests priority support for roof reinforcement and gives a clear reason connected to protecting pupils before the rainy season.'},
'usage_guidance':{'0':'No intelligible use of 工程 for the physical undertaking.','1':'The intended undertaking is clear, but the required 这项工程 + evaluative adjective predicate is incomplete or malformed. Other grammatical formulations may communicate meaning but do not fully demonstrate this selected task form.','2':'Naturally identifies the roof undertaking with 这项工程 and directly follows it with the evaluative adjective predicate 很重要.'},
'reference_response':writing,'reference_explanation':'The first sentence identifies the roof undertaking and evaluates importance, then explicitly links it to pupil safety with 因为. The second requests priority support. Safety is supplied contextual content; the target noun alone does not entail it.',
'acceptable_variation':['A concrete equivalent pupil-safety reason may replace the reference reason while retaining the target evaluation and priority-support request.'],
'common_failures':['An evaluation or funding request without a reason receives content 0.','A reason that merely repeats importance is thin and receives at most content 1.','Do not insert 是 into the selected plain adjective predicate.'],
'reference_visibility':'post_submission_only','feedback_visibility':'post_submission_only','reason_required':True,'missing_reason_content_score':0,'thin_reason_content_score':1,
'grammar_scaffolds':['这 + 项 + 工程 identifies the roof-reinforcement undertaking; 很 + 重要 is the direct adjective predicate.','因为 introduces a reason. 它 refers to the undertaking. 能 means can; 保护 means protect; 学生的安全 means pupils’ safety. 请优先支持 asks politely for priority support.','加固屋顶 means reinforce the roof; 雨季前 means before the rainy season; 资金 means funds. These are explicit contextual scaffolds, not additional targets.']},['g-svo','g-reason-yinwei','g-possessive-de'])
# Correct contextual readings rather than assigning the generic conjunction to 和我.
for kind,it in S.items():
 it['segments']=seg(it['text']);it['field_segments']=[{'path':p,'segments':seg(t)} for p,t in starter.field_coverage.discover_fields(it)]
 for ss in [it['segments']]+[x['segments'] for x in it['field_segments']]:
  for i,t in enumerate(ss):
   if t['surface']=='和' and i+1<len(ss) and ss[i+1]['surface'] in ('我','同事'):
    t['gloss']='with'
out=own/'e000626-semantic.json'
if out.exists():raise RuntimeError('refuse overwrite saved source')
out.write_text(json.dumps(S,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
print(out)
