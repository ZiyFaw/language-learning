import json,copy,sys,hashlib
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41')
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'
OWN=BASE/'authors/AUTH-649-650-v2'
sys.path.insert(0,str(ROOT/'content/production/starter'));import starter as s
sys.path.insert(0,str(ROOT/'content/tools'));import field_coverage
PACKET=BASE/'packets/AUTH-649-650-v2.json'; packet=s.read(PACKET)
TABLE={};MARK={}
def table(data):
 for line in data.strip().splitlines():
  a,b,c=line.split('|');assert a not in TABLE or TABLE[a]==(b,c),a;TABLE[a]=(b,c)
def z(mark):
 raw=mark.replace('|',''); MARK[raw]=mark;return raw
def b(mark,en):return {'zh':z(mark),'en':en}
def itm(text,instructions,payload,grammar):return dict(text=text,instructions=instructions,payload=payload,grammar_prerequisites=grammar)
table('''学习|xue2 xi2|study
词义|ci2 yi4|word meaning
和|he2|and
例句|li4 ju4|example sentence
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
这个问题|zhe4 ge4 wen4 ti2|this question
读|du2|read
短文|duan3 wen2|short passage
根据|gen1 ju4|according to
情境|qing2 jing4|situation
作答|zuo4 da2|respond
写出|xie3 chu1|write down
你的回答|ni3 de5 hui2 da2|your response
并|bing4|and
说明|shuo1 ming2|explain
理由|li3 you2|reason
介绍|jie4 shao4|introduce a person to another present person
以为|yi3 wei2|thought or believed the following proposition (earlier belief in this context)
周宁|zhou1 ning2|Zhouning (dinner host)
宋青|song4 qing1|Songqing (present friend)
周安|zhou1 an1|Zhouan (visiting cousin)
向|xiang4|to (marks the recipient before the verb)
当面|dang1 mian4|face to face
使|shi3|enable or cause
听者|ting1 zhe3|the listener
认识|ren4 shi5|become acquainted with
在场的|zai4 chang3 de5|present at the encounter
另一个人|ling4 yi2 ge4 ren2|another person
社区课|she4 qu1 ke4|community workshop session
结束后|jie2 shu4 hou4|after the end
小周|xiao3 zhou1|Xiaozhou (reporting colleague)
给组织者|gei3 zu3 zhi1 zhe3|to the organizer (recipient of the reading)
读一段记录|du2 yi2 duan4 ji4 lu4|read a short record aloud
下午三点|xia4 wu3 san1 dian3|three in the afternoon
门口|men2 kou3|at the entrance
有|you3|there is or are
小林|xiao3 lin2|Xiaolin (attendee)
小王|xiao3 wang2|Xiaowang (attendee)
小陈|xiao3 chen2|Xiaochen (attendee)
桌上|zhuo1 shang4|on the table
三张纸|san1 zhang1 zhi3|three sheets of paper
窗边|chuang1 bian1|by the window
两把椅子|liang3 ba3 yi3 zi5|two chairs
课后记录|ke4 hou4 ji4 lu4|record after a workshop session
做什么|zuo4 shen2 me5|does what
让|rang4|enable or cause
找|zhao3|approach (someone for a purpose)
打听|da3 ting5|ask for information about
抱怨|bao4 yuan4|complain about
这里|zhe4 li3|here
是|shi4|is
使小王认识小陈|shi3 xiao3 wang2 ren4 shi5 xiao3 chen2|making Xiaochen known to Xiaowang
临时服务台|lin2 shi2 fu2 wu4 tai2|temporary assistance desk
你|ni3|you
志愿者|zhi4 yuan4 zhe3|volunteer
刘月|liu2 yue4|Liuyue (bilingual volunteer)
会说两种语言|hui4 shuo1 liang3 zhong3 yu3 yan2|can speak two languages
来访者|lai2 fang3 zhe3|visitor
高宁|gao1 ning2|Gaoning (visitor)
现在|xian4 zai4|now
需要语言帮助|xu1 yao4 yu3 yan2 bang1 zhu4|needs language help
三个人|san1 ge4 ren2|the three people
都在场|dou1 zai4 chang3|are all present
用|yong4|use
我|wo3|I
作为开头|zuo4 wei2 kai1 tou2|as the beginning
先说|xian1 shuo1|first say
再说|zai4 shuo1|then say
给|gei3|to (recipient in an alternative frame)
明天见面时|ming2 tian1 jian4 mian4 shi2|when we meet tomorrow (future time scaffold)
陈芳|chen2 fang1|Chenfang (experienced study-group member)
赵文|zhao4 wen2|Zhaowen (incoming learner)
因为|yin1 wei4|because
赵文每周需要学习帮助|zhao4 wen2 mei3 zhou1 xu1 yao4 xue2 xi2 bang1 zhu4|Zhaowen needs study help every week
陈芳每周有时间|chen2 fang1 mei3 zhou1 you3 shi2 jian1|Chenfang has time every week
给学习组协调员|gei3 xue2 xi2 zu3 xie2 tiao2 yuan2|to the study-group coordinator
写计划|xie3 ji4 hua4|write a plan
赵文是新同学|zhao4 wen2 shi4 xin1 tong2 xue2|Zhaowen is an incoming learner
陈芳是老成员|chen2 fang1 shi4 lao3 cheng2 yuan2|Chenfang is an experienced member
说明未来安排|shuo1 ming2 wei4 lai2 an1 pai2|state the future arrangement
再用|zai4 yong4|then use
解释为什么这样安排|jie3 shi4 wei4 shen2 me5 zhe4 yang4 an1 pai2|explain why you make this arrangement
使用|shi3 yong4|use
写明未来的见面时间|xie3 ming2 wei4 lai2 de5 jian4 mian4 shi2 jian1|state the future meeting time
解释这个配对安排|jie3 shi4 zhe4 ge4 pei4 dui4 an1 pai2|explain this pairing arrangement
昨天|zuo2 tian1|yesterday
罐子里|guan4 zi5 li3|inside the container
茶|cha2|tea
一直|yi4 zhi2|throughout the relevant period
咖啡|ka1 fei1|coffee
先前|xian1 qian2|earlier
相信|xiang1 xin4|believe to be true
一个说法|yi2 ge4 shuo1 fa3|a proposition or claim
本例|ben3 li4|this example
另有事实|ling4 you3 shi4 shi2|has separate factual information
与这个说法不同|yu3 zhe4 ge4 shuo1 fa3 bu4 tong2|contrary to that proposition
这是|zhe4 shi4|this is
今天|jin1 tian1|today
上课前的记录|shang4 ke4 qian2 de5 ji4 lu4|record made before class
小田|xiao3 tian2|Xiaotian (class participant)
大家|da4 jia1|everyone
在教室上课|zai4 jiao4 shi4 shang4 ke4|have class in a classroom
课程|ke4 cheng2|the course
从开始|cong2 kai1 shi3|from the outset
就是线上课|jiu4 shi4 xian4 shang4 ke4|has been an online class throughout
都是线上安排|dou1 shi4 xian4 shang4 an1 pai2|both have an online arrangement
记录|ji4 lu4|record
还有|hai2 you3|also contains
日期|ri4 qi1|date
人数|ren2 shu4|number of people
老师的名字|lao3 shi1 de5 ming2 zi5|the teacher's name
课前记录|ke4 qian2 ji4 lu4|pre-class record
对教室上课|dui4 jiao4 shi4 shang4 ke4|toward having class in a classroom
是什么态度|shi4 shen2 me5 tai4 du4|what attitude is held
希望|xi1 wang4|wish or hope for
建议|jian4 yi4|propose or suggest
实际安排一直是线上课|shi2 ji4 an1 pai2 yi4 zhi2 shi4 xian4 shang4 ke4|the actual arrangement was online throughout
这里报告小田先前相信|zhe4 li3 bao4 gao4 xiao3 tian2 xian1 qian2 xiang1 xin4|here reports that Xiaotian earlier believed
线上事实单独给出|xian4 shang4 shi4 shi2 dan1 du2 gei3 chu1|the online fact is stated separately
刚才|gang1 cai2|a moment ago
你有家里的钥匙|ni3 you3 jia1 li3 de5 yao4 shi5|you have the house key
钥匙|yao4 shi5|key
在邻居那里|zai4 lin2 ju1 na4 li3|is with the neighbor
你和同伴在家门口|ni3 he2 tong2 ban4 zai4 jia1 men2 kou3|you and your companion are at your front door
你先前相信同伴有钥匙|ni3 xian1 qian2 xiang1 xin4 tong2 ban4 you3 yao4 shi5|you earlier believed your companion had the key
新消息|xin1 xiao1 xi5|new information
说明钥匙一直在邻居那里|shuo1 ming2 yao4 shi5 yi4 zhi2 zai4 lin2 ju1 na4 li3|states the key was with the neighbor throughout
向同伴说明先前的想法|xiang4 tong2 ban4 shuo1 ming2 xian1 qian2 de5 xiang3 fa3|tell your companion your earlier belief
后面用完整的|hou4 mian4 yong4 wan2 zheng3 de5|follow it with a complete
句子|ju4 zi5|clause
并另说实际情况|bing4 ling4 shuo1 shi2 ji4 qing2 kuang4|and separately state the actual situation
然后说同伴和钥匙的情况|ran2 hou4 shuo1 tong2 ban4 he2 yao4 shi5 de5 qing2 kuang4|then say the proposition about your companion and the key
你在钥匙|ni3 zai4 yao4 shi5|you are at the key (incorrect location predicate here)
林娜的午餐|lin2 na4 de5 wu3 can1|Linna's lunch choice
素食|su4 shi2|a vegetarian meal
我参考一张非正式便条|wo3 can1 kao3 yi4 zhang1 fei1 zheng4 shi4 bian4 tiao2|I consulted an unofficial note
便条上的午餐|bian4 tiao2 shang4 de5 wu3 can1|the lunch choice on the note
原始表格上的午餐|yuan2 shi3 biao3 ge2 shang4 de5 wu3 can1|the lunch choice on the original form
鸡肉饭|ji1 rou4 fan4|chicken and rice
你是午餐登记志愿者|ni3 shi4 wu3 can1 deng1 ji4 zhi4 yuan4 zhe3|you are a volunteer registering lunch choices
给活动组织者写说明|gei3 huo2 dong4 zu3 zhi1 zhe3 xie3 shuo1 ming2|write an explanation to the event organizer
昨天你参考非正式便条|zuo2 tian1 ni3 can1 kao3 fei1 zheng4 shi4 bian4 tiao2|yesterday you consulted an unofficial note
便条上是素食|bian4 tiao2 shang4 shi4 su4 shi2|the note lists a vegetarian meal
先用|xian1 yong4|first use
报告你昨天的想法|bao4 gao4 ni3 zuo2 tian1 de5 xiang3 fa3|report your belief yesterday
再另说原始表格上的实际选择|zai4 ling4 shuo1 yuan2 shi3 biao3 ge2 shang4 de5 shi2 ji4 xuan3 ze2|then separately state the actual choice on the original form
解释参考便条为什么使你有这个想法|jie3 shi4 can1 kao3 bian4 tiao2 wei4 shen2 me5 shi3 ni3 you3 zhe4 ge4 xiang3 fa3|explain why consulting the note led you to that belief
报告先前的午餐想法|bao4 gao4 xian1 qian2 de5 wu3 can1 xiang3 fa3|report your earlier belief about the meal
单独给出鸡肉饭事实|dan1 du2 gei3 chu1 ji1 rou4 fan4 shi4 shi2|separately state the chicken-and-rice fact
解释这个想法的依据|jie3 shi4 zhe4 ge4 xiang3 fa3 de5 yi1 ju4|explain the basis for this belief
''')
IN=b('学习|词义|和|例句|。','Study the meaning and example.')
SP=b('根据|情境|作答|。','Respond to the situation.')
WI=b('写出|你的回答|，|并|说明|理由|。','Write a response and give a reason.')
def receptive(passage,question,scenario,py,en,grammar,target):
 p=dict(scenario=scenario,questions=[question],pinyin=py,translation_en=en,translation_visibility='post_submission_only',explanation_visibility='post_submission_only',target_gloss_visibility='post_submission_only',answer_key_visibility='post_submission_only',evidence_visibility='post_submission_only',canonical_text_visibility='reading_attempt_or_listening_post_submission',annotation_exposure={'ordinary_contextual_support':'available_during_attempt','target_token_gloss':'post_submission_only','target_meaning_in_any_annotation':'post_submission_only','full_passage_translation':'post_submission_only','pinyin':'optional_assisted_view_only','renderer_enforcement':'not_inspected_written_contract_only'},exposure_accounting={'listening_reading':'shared_family_prior_exposure_not_independent_fresh_evidence','optional_assisted_view':'label_assisted_and_exclude_from_unassisted_evidence'},support_notes=['All non-target chunks have author-chosen contextual readings and meanings. The target token gloss, full passage translation, answer, explanation and evidence must be withheld until submission in a required attempt. These are written delivery controls, not a claim about an inspected renderer.','The pinyin string is a reading aid, not an English gloss. Any optional assisted view must be labeled and excluded from unassisted evidence; it does not waive the required-attempt withholding controls.'])
 l=itm(passage,copy.deepcopy(packet['receptive_directions']['listening']),dict(**copy.deepcopy(p),speakers=[{'id':'narrator','role':'Neutral narrator reading the record'}],turns=[{'speaker':'narrator','text':passage}],delivery_notes=['One neutral narrator; ordinary clear pace, with sentence pauses. No added greetings, reactions, labels or answer cues.'],pronunciation_notes=[f'Target citation reading {target}; retain the complete word.']),grammar)
 r=itm(passage,copy.deepcopy(packet['receptive_directions']['reading']),copy.deepcopy(p),grammar)
 MARK[l['instructions']['zh']]='听|录音|，|回答|这个问题|。';MARK[r['instructions']['zh']]='读|短文|，|回答|这个问题|。'
 return l,r

def writing(text,task,construction,expectation,content2,refen,explanation,grammar,content1,usage2):
 return itm(text,WI,dict(task=task,target_construction=construction,expectations=expectation,content_guidance={'0':'Missing the required reason scores content 0, even if the target construction is correct. Also 0 for an off-task response or missing core report/plan.','1':content1,'2':content2},usage_guidance={'0':'Target missing, used in another sense, or its selected participant/proposition relation is not intelligible.','1':'Selected target frame is recognizable but has a repairable participant-order or complement-form error.','2':usage2+' Score target usage independently of reason presence, reason detail, reason placement and unrelated reason-clause grammar; correct target usage can score 2 when content is 0.'},reference_response=text,reference_translation_en=refen,reference_explanation=explanation,acceptable_variation=['One connected response or separate short sentences are acceptable; retain all required roles, times and facts.','A different clear reason of the supplied kind is acceptable; assess its content independently from the target frame.'],common_failures=['Missing required reason: content 0.','A stated but thin reason: content 1.','Do not reduce an otherwise correct target-usage score solely because the reason is missing or thin.'],reference_visibility='post_submission_only',canonical_text_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'),grammar)

# Entry 649: direct social introduction, with all three roles explicit.
ip=z('周宁|向|宋青|介绍|周安|。')
I=itm(ip,IN,dict(explanation_en='At a small dinner, host Zhouning introduces visiting cousin Zhouan to friend Songqing. Both are present. Here the verb means to make one person known to another person in a direct social encounter.',meaning_zh=z('当面|使|听者|认识|在场的|另一个人|。'),example={'zh':ip,'pinyin':'zhou1 ning2 xiang4 song4 qing1 jie4 shao4 zhou1 an1.','en':'Zhouning introduces Zhouan to Songqing.'},usage_notes=['Selected frame: introducer + 向 + recipient + 介绍 + introduced person. Zhouning is the introducer, Songqing the recipient, and Zhouan the introduced person. 向 marks the recipient before the target verb; the person after the verb is the person made known.','This teaches a direct encounter, not a presentation, a noun meaning introduction, or an employment recommendation. It does not promise friendship or successful assistance. The affirmative clause has no aspect marker.'],pronunciation_notes=['jie4 shao4: both syllables have fourth tone; do not neutralize the second syllable.']),['g-svo'])
p=z('社区课|结束后|，|小周|给组织者|读一段记录|：|下午三点|，|门口|有|小林|、|小王|和|小陈|。|小林|向|小王|介绍|小陈|。|桌上|有|三张纸|，|窗边|有|两把椅子|。')
q=dict(id='q-e000649-1',prompt=b('下午三点|，|小林|做什么|？','What does Xiaolin do at three in the afternoon?'),options=[{'id':'A','text':b('小林|让|小王|认识|小陈|。','Xiaolin makes Xiaochen known to Xiaowang.')},{'id':'B','text':b('小林|找|小王|打听|小陈|。','Xiaolin asks Xiaowang for information about Xiaochen.')},{'id':'C','text':b('小林|找|小王|抱怨|小陈|。','Xiaolin complains to Xiaowang about Xiaochen.')}],answer='A',explanation=b('介绍|在|这里|是|使小王认识小陈|。','Here 介绍 denotes making Xiaochen known to Xiaowang in their direct encounter. It does not denote asking about or complaining about Xiaochen.'),evidence_quote='小林向小王介绍小陈。',target_dependent=True)
# Context-specific locative chunk in the explanatory metalanguage.
table('在|zai4|in (this contextual use)')
L,R=receptive(p,q,b('课后记录|。','A colleague reads a post-workshop interaction record to the organizer.'),'she4 qu1 ke4 jie2 shu4 hou4, xiao3 zhou1 gei3 zu3 zhi1 zhe3 du2 yi2 duan4 ji4 lu4: xia4 wu3 san1 dian3, men2 kou3 you3 xiao3 lin2, xiao3 wang2 he2 xiao3 chen2. xiao3 lin2 xiang4 xiao3 wang2 jie4 shao4 xiao3 chen2. zhuo1 shang4 you3 san1 zhang1 zhi3, chuang1 bian1 you3 liang3 ba3 yi3 zi5.','After the community workshop, Xiaozhou reads a short record to the organizer: At three in the afternoon, Xiaolin, Xiaowang and Xiaochen are at the entrance. Xiaolin introduces Xiaochen to Xiaowang. There are three sheets of paper on the table and two chairs by the window.',['g-svo'],'jie4 shao4')
L['payload']['support_notes'].append('Local frame support: the subject is the acting attendee; 向 + name marks the recipient; the final name is the person concerned. This role scaffold supplies no interpersonal act. The time phrase and existence/location chunks are supplied contextual support, not assumed prerequisite knowledge.')
R['payload']['support_notes']=copy.deepcopy(L['payload']['support_notes'])
sp=z('我|向|高宁|介绍|刘月|。')
S=itm(sp,SP,dict(scenario=b('临时服务台|：|你|认识|志愿者|刘月|。|刘月|会说两种语言|。|来访者|高宁|现在|需要语言帮助|。|三个人|都在场|。','At a temporary assistance desk, you know bilingual volunteer Liuyue. Visitor Gaoning needs language help now. All three of you are present.'),goal=b('用|“|我|向|高宁|介绍|刘月|”|使|高宁|认识|刘月|。','Make Liuyue known to Gaoning using the affirmative frame 我 + 向 + Gaoning + 介绍 + Liuyue.'),opening=b('用|“|我|向|”|作为开头|，|先说|高宁|，|再说|介绍|和|刘月|。','Take the initiative: begin 我向, name the recipient Gaoning, then use the target verb and name Liuyue.'),example_response={'zh':sp,'en':'I introduce Liuyue to Gaoning.','pinyin':'wo3 xiang4 gao1 ning2 jie4 shao4 liu2 yue4.'},reference_visibility='post_submission_only',canonical_text_visibility='post_submission_only',common_mistakes=[{'mistake':z('我|向|刘月|介绍|高宁|。'),'correction':sp,'explanation_en':'This sentence is grammatical but reverses the assigned roles: it introduces the visitor to the volunteer. For this task, Gaoning is the recipient and Liuyue is the person introduced. The correction is about the assigned task, not a universal grammar prohibition.'}],completion_protocol='rehearsal_only',support_notes=['向 + recipient precedes 介绍 + introduced person. Here 我 is the learner acting as introducer; 刘月 is the bilingual volunteer and 高宁 is the visitor. The introduction itself does not guarantee that language help succeeds.','会说两种语言 means learned ability to speak two languages; 现在 indicates the visitor’s immediate need.']),['g-svo'])
w=z('明天见面时|，|我|向|陈芳|介绍|赵文|，|因为|赵文每周需要学习帮助|，|陈芳每周有时间|。')
W=writing(w,b('给学习组协调员|写计划|。|赵文是新同学|，|陈芳是老成员|。|赵文每周需要学习帮助|，|陈芳每周有时间|。|用|“|明天见面时|”|说明未来安排|，|用|“|我|向|陈芳|介绍|赵文|”|，|再用|因为|解释为什么这样安排|。','Write a plan to the study-group coordinator. Zhaowen is an incoming learner, Chenfang an experienced member. Zhaowen needs study help every week; Chenfang has time every week. Use 明天见面时 (“when we meet tomorrow”) for the future plan and the affirmative frame 我向陈芳介绍赵文 (“I introduce Zhaowen to Chenfang”). Then use 因为 (“because”) to explain the pairing with the supplied continuing-support reason.'),'future time scaffold + 我 + 向 + recipient 陈芳 + 介绍 + introduced learner 赵文; a reason for this planned pairing',b('使用|介绍|，|写明未来的见面时间|，|并|用|因为|解释这个配对安排|。','Use the target introduction frame, state the future meeting time, and use because to explain this pairing.'),'States the future direct social introduction with the assigned roles and clearly links the incoming learner’s weekly study-help need to the experienced member’s weekly availability.','When we meet tomorrow, I will introduce Zhaowen to Chenfang, because Zhaowen needs study help every week and Chenfang has time every week.','The future time comes from 明天见面时, not from the target verb. The because clause justifies the planned social introduction and continuing peer pairing: weekly need meets weekly availability. It does not explain why the learner needs help or promise that help will succeed.',['g-svo','g-reason-yinwei'],'Gives the plan and a stated but thin pairing reason, for example only a help need or only availability without linking the two.','Correct affirmative introducer + 向 + recipient + 介绍 + person introduced, with the assigned participant roles.')
SEM649=dict(introduction=I,listening=L,reading=R,speaking=S,writing=W)

# Entry 650: earlier belief with separately stated contrary stable information.
ip=z('昨天|，|我|以为|罐子里|是|茶|。|罐子里|一直|是|咖啡|。')
I=itm(ip,IN,dict(explanation_en='A shopper reports an earlier belief about a container: “Yesterday I thought there was tea in it.” A clear original label identifies coffee; it held coffee throughout. The first clause reports belief content, while the second supplies a contrary fact. The selected use is an earlier belief report with an explicit correction in context.',meaning_zh=z('先前|相信|一个说法|；|本例|另有事实|与这个说法不同|。'),example={'zh':ip,'pinyin':'zuo2 tian1, wo3 yi3 wei2 guan4 zi5 li3 shi4 cha2. guan4 zi5 li3 yi4 zhi2 shi4 ka1 fei1.','en':'Yesterday, I thought there was tea in the container. There was coffee in the container throughout.'},usage_notes=['Use belief holder + 以为 + explicit subject/predicate proposition. 我 is the belief holder; 罐子里是茶 states the content believed. The location phrase is the explicit topic/subject of this short identification clause. 昨天 supplies earlier time.','In this selected scenario the belief conflicts with a separate fact. 以为 itself does not mark past tense, guarantee a changed mind, or invariably entail error. The source notes that error is a frequent implication, with an exception for one’s own current belief. Current-opinion contexts remain outside this objective.','An English belief report can use thought or believed; neither hoped nor proposed expresses this target attitude.'],pronunciation_notes=['Use yi3 wei2, with third-tone 以 and second-tone 为; do not use wei4 or a neutral second syllable.']),['g-svo','g-time-before-verb','g-shi'])
p=z('这是|今天|上课前的记录|。|昨天|，|小田|以为|大家|在教室上课|。|课程|从开始|就是线上课|，|昨天|和|今天|都是线上安排|。|记录|还有|日期|、|人数|和|老师的名字|。')
q=dict(id='q-e000650-1',prompt=b('昨天|，|小田|对教室上课|是什么态度|？','What attitude did Xiaotian have yesterday toward everyone having class in a classroom?'),options=[{'id':'A','text':b('昨天|，|小田|相信|大家|在教室上课|；|实际安排一直是线上课|。','Yesterday Xiaotian believed everyone would have class in a classroom; the actual arrangement was online throughout.')},{'id':'B','text':b('昨天|，|小田|希望|大家|在教室上课|；|实际安排一直是线上课|。','Yesterday Xiaotian wished everyone would have class in a classroom; the actual arrangement was online throughout.')},{'id':'C','text':b('昨天|，|小田|建议|大家|在教室上课|；|实际安排一直是线上课|。','Yesterday Xiaotian proposed that everyone have class in a classroom; the actual arrangement was online throughout.')}],answer='A',explanation=b('以为|在|这里|报告小田先前相信|大家|在教室上课|。|线上事实单独给出|。','Here 以为 reports Xiaotian’s earlier belief that everyone would have class in a classroom. The online arrangement is a separately stated contrary fact. The target expresses belief, rather than wishing or proposing; it does not itself encode past tense or an invariant error entailment.'),evidence_quote='昨天，小田以为大家在教室上课。',target_dependent=True)
# Explanation uses the following author-chosen clause chunk.
table('报告小田先前相信|bao4 gao4 xiao3 tian2 xian1 qian2 xiang1 xin4|reports that Xiaotian earlier believed')
L,R=receptive(p,q,b('课前记录|。','A neutral record read before class.'),'zhe4 shi4 jin1 tian1 shang4 ke4 qian2 de5 ji4 lu4. zuo2 tian1, xiao3 tian2 yi3 wei2 da4 jia1 zai4 jiao4 shi4 shang4 ke4. ke4 cheng2 cong2 kai1 shi3 jiu4 shi4 xian4 shang4 ke4, zuo2 tian1 he2 jin1 tian1 dou1 shi4 xian4 shang4 an1 pai2. ji4 lu4 hai2 you3 ri4 qi1, ren2 shu4 he2 lao3 shi1 de5 ming2 zi5.','This is today’s pre-class record. Yesterday Xiaotian thought everyone would have class in a classroom. The course has been online from the outset; yesterday and today both had online arrangements. The record also contains the date, number of people and teacher’s name.',['g-svo','g-time-before-verb','g-shi','g-location-zai'],'yi3 wei2')
L['payload']['support_notes'].append('Local complement scaffold: the name before the target identifies the holder/actor; 大家在教室上课 is the explicit proposition “everyone has class in a classroom.” Yesterday locates the earlier attitude. The stable online arrangement supplies the contrary fact, not the attitude. The rest of the record does not label the attitude as mistaken, desired or proposed.')
R['payload']['support_notes']=copy.deepcopy(L['payload']['support_notes'])
sp=z('刚才|，|我|以为|你有家里的钥匙|。|钥匙|一直|在邻居那里|。')
S=itm(sp,SP,dict(scenario=b('你和同伴在家门口|。|你先前相信同伴有钥匙|。|新消息|说明钥匙一直在邻居那里|。','You and your companion are at your front door. A moment ago you believed your companion had the house key. New information establishes that the key was with the neighbor throughout.'),goal=b('用|以为|向同伴说明先前的想法|，|后面用完整的|“|你有家里的钥匙|”|句子|，|并另说实际情况|。','Use 以为 to tell your companion your earlier belief, followed by the explicit proposition 你有家里的钥匙 (“you have the house key”), and separately state that the key was with the neighbor throughout.'),opening=b('用|“|刚才|，|我|以为|”|作为开头|，|然后说同伴和钥匙的情况|。','Take the initiative: begin “A moment ago, I 以为…” and complete the proposition about your companion and the key.'),example_response={'zh':sp,'en':'A moment ago, I thought you had the house key. The key was with the neighbor throughout.','pinyin':'gang1 cai2, wo3 yi3 wei2 ni3 you3 jia1 li3 de5 yao4 shi5. yao4 shi5 yi4 zhi2 zai4 lin2 ju1 na4 li3.'},reference_visibility='post_submission_only',canonical_text_visibility='post_submission_only',common_mistakes=[{'mistake':z('刚才|，|我|以为|你在钥匙|。'),'correction':sp,'explanation_en':'The intended proposition is that you have the key, so use 有 for possession, not 在 plus the object key. Keep a complete proposition after the belief verb and give the actual location in a separate statement. This does not claim that all location complements are excluded.'}],completion_protocol='rehearsal_only',support_notes=['刚才 means a moment ago. 你有家里的钥匙 is the complete proposition “you have the house key”; possession 有 is locally scaffolded. 钥匙一直在邻居那里 means the key was with the neighbor throughout; 在 here gives the key’s location. No deception or later transfer is asserted.']),['g-svo','g-time-before-verb','g-location-zai'])
w=z('昨天|，|我|以为|林娜的午餐|是|素食|，|因为|我参考一张非正式便条|，|便条上的午餐|是|素食|。|原始表格上的午餐|一直|是|鸡肉饭|。')
W=writing(w,b('你是午餐登记志愿者|，|给活动组织者写说明|。|昨天你参考非正式便条|，|便条上是素食|。|原始表格上的午餐|一直|是|鸡肉饭|。|先用|以为|报告你昨天的想法|：|林娜的午餐|是|素食|。|再另说原始表格上的实际选择|，|并|用|因为|解释参考便条为什么使你有这个想法|。','You are a volunteer registering meal choices. Write an explanation to the event organizer. Yesterday you consulted an unofficial note listing a vegetarian meal for Linna; her original form specified chicken and rice throughout. Use 以为 with explicit subject and predicate to report your belief yesterday that Linna’s lunch choice was vegetarian. Separately state the original form’s actual choice, and use 因为 (“because”) to explain why consulting the unofficial note led you to that belief.'),'earlier time + 我 + 以为 + explicit subject 林娜的午餐 + predicate 是素食; separate stable contrary fact; reason for the earlier belief',b('用|以为|报告先前的午餐想法|，|单独给出鸡肉饭事实|，|并|用|因为|解释这个想法的依据|。','Use the target verb to report the earlier vegetarian-meal belief, state the chicken-and-rice fact separately, and use because to explain the source of that belief.'),'Reports the earlier vegetarian-meal belief, separately preserves the original chicken-and-rice choice throughout, and explains that consulting the unofficial note listing vegetarian caused the earlier belief.','Yesterday, I thought Linna’s lunch choice was vegetarian, because I consulted an unofficial note and the lunch choice on that note was vegetarian. The lunch choice on the original form was chicken and rice throughout.','The because clause attaches to the earlier belief report: consulting a note that listed vegetarian explains why the registrar held that belief. It does not explain why Linna chose chicken and rice, why the form changed, or why vegetarian food is good. The final independent statement supplies the stable contrary fact.',['g-svo','g-time-before-verb','g-shi','g-reason-yinwei'],'Reports the earlier belief and contrary fact with a stated but thin reason, such as mentioning a note without explaining that it listed vegetarian.','Correct affirmative belief-holder + 以为 + explicit subject/predicate proposition, with the intended belief content.')
W['payload']['support_notes']=['The supplied proposition 林娜的午餐是素食 means “Linna’s lunch choice is vegetarian.” The separate original-form statement supplies the contrary choice. 昨天 gives earlier time; 一直 means the actual form consistently had the same choice.','我参考一张非正式便条 means “I consulted an unofficial note”; 便条上的午餐是素食 means “the lunch choice on the note was vegetarian.” These two supplied facts together give the reason for the registrar’s belief.']
SEM650=dict(introduction=I,listening=L,reading=R,speaking=S,writing=W)

def segments(raw,eid):
 out=[]
 for chunk in MARK[raw].split('|'):
  if not chunk:continue
  if chunk in TABLE:
   py,gl=TABLE[chunk];out.append(dict(surface=chunk,pinyin=py,gloss=gl,entry_id=eid if chunk=={'e000649':'介绍','e000650':'以为'}[eid] else None))
  elif all(not c.isalnum() for c in chunk):out.append(dict(surface=chunk,pinyin=None,gloss=None,entry_id=None))
  else:raise ValueError('Unreviewed contextual chunk: '+repr(chunk))
 return out
for entry,semantic in [('e000649',SEM649),('e000650',SEM650)]:
 for kind,item in semantic.items():
  item['segments']=segments(item['text'],entry)
  item['field_segments']=[dict(path=path,segments=segments(value,entry)) for path,value in field_coverage.discover_fields(item)]
 s.save(OWN/(entry+'-semantic.json'),semantic)
 print(entry,'saved Han',sum('\u3400'<=c<='\u9fff' for c in semantic['listening']['text']))
