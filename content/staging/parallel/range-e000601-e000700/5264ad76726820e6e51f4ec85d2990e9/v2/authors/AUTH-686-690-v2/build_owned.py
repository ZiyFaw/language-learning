import json,sys,re,copy,hashlib
from pathlib import Path
ROOT=Path('/workspace/language-learning');sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter,field_coverage
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2'
PACK=json.loads((BASE/'packets/AUTH-686-690-v2.json').read_text())
OWN=BASE/'authors/AUTH-686-690-v2'
D={}
def vocab(s):
 for line in s.strip().splitlines():
  z,p,g=line.split('|');D[z]=(p,g)
vocab('''我|wo3|I
你|ni3|you
他|ta1|he
她|ta1|she
我们|wo3 men5|we
的|de5|modifier marker
在|zai4|at
是|shi4|is
有|you3|there is
和|he2|and
也|ye3|also
不|bu4|not
没|mei2|did not
很|hen3|very
都|dou1|all
这|zhe4|this
那|na4|that
这个|zhe4 ge5|this
一个|yi1 ge4|one
一条|yi1 tiao2|one item (classifier for news)
这条|zhe4 tiao2|this item (classifier for news)
一|yi1|one
条|tiao2|classifier for news
听到|ting1 dao4|hear; learn by hearing
听|ting1|listen to
消息|xiao1 xi5|piece of news about an event or development
永远|yong3 yuan3|for all future time
然而|ran2 er2|however; marking contrast
电视|dian4 shi4|television programming
看看|kan4 kan5|take a brief look at
记得|ji4 de5|remember
看|kan4|watch
用|yong4|use
说|shuo1|say
写|xie3|write
说出|shuo1 chu1|say; express
写出|xie3 chu1|write down
先|xian1|first
再|zai4|then
后|hou4|after
读|du2|read
了解|liao3 jie3|learn about
意思|yi4 si5|meaning
例句|li4 ju4|example sentence
答案|da2 an4|answer
提交|ti2 jiao1|submit
之后|zhi1 hou4|afterward
原因|yuan2 yin1|reason
因为|yin1 wei4|because
所以|suo3 yi3|therefore
问题|wen4 ti2|question
回答|hui2 da2|answer
录音|lu4 yin1|recording
短文|duan3 wen2|short passage
请|qing3|please
开始|kai1 shi3|begin
现在|xian4 zai4|now
今天|jin1 tian1|today
明天|ming2 tian1|tomorrow
昨天|zuo2 tian1|yesterday
下周|xia4 zhou1|next week
下个月|xia4 ge4 yue4|next month
晚上|wan3 shang5|evening
上午|shang4 wu3|morning
下午|xia4 wu3|afternoon
时间|shi2 jian1|time
朋友|peng2 you5|friend
老师|lao3 shi1|teacher
同学|tong2 xue2|classmate
学校|xue2 xiao4|school
图书馆|tu2 shu1 guan3|library
公园|gong1 yuan2|park
机场|ji1 chang3|airport
活动|huo2 dong4|event
读书|du2 shu1|reading books
关于|guan1 yu2|about
内容|nei4 rong2|content
发生|fa1 sheng1|happen
事情|shi4 qing5|event; matter
情况|qing2 kuang4|situation; development
信息|xin4 xi1|information
新|xin1|new
办法|ban4 fa3|method; proposed way
提出|ti2 chu1|put forward
个人|ge4 ren2|individual
要|yao4|need to
等|deng3|wait for
什么|shen2 me5|what
哪种|na3 zhong3|which kind
小林|Xiao3 Lin2|Xiaolin (name)
小王|Xiao3 Wang2|Xiaowang (name)
小李|Xiao3 Li3|Xiaoli (name)
工作人员|gong1 zuo4 ren2 yuan2|staff member
介绍|jie4 shao4|introduce
桌上|zhuo1 shang4|on the table
两本|liang3 ben3|two volumes
书|shu1|book
旁边|pang2 bian1|beside
几个人|ji3 ge4 ren2|several people
说话|shuo1 hua4|talk
还|hai2|also
问|wen4|ask
报名|bao4 ming2|register
怎么|zen3 me5|how
参加|can1 jia1|participate
飞机|fei1 ji1|airplane
晚点|wan3 dian3|be delayed
教室|jiao4 shi4|classroom
换|huan4|change
到了|dao4 le5|to (a newly reached location)
楼上|lou2 shang4|upstairs
告诉|gao4 su5|tell
大门|da4 men2|main gate
六点|liu4 dian3|six o'clock
关门|guan1 men2|close
想|xiang3|want to
去|qu4|go
散步|san4 bu4|take a walk
需要|xu1 yao4|need
知道|zhi1 dao4|know
相关|xiang1 guan1|relevant
清楚|qing1 chu5|clear
准确|zhun3 que4|accurate
使用|shi3 yong4|use
词|ci2|word
说明|shuo1 ming2|explain
为什么|wei4 shen2 me5|why
把|ba3|marks the object affected by an action
当作|dang4 zuo4|treat as
表示|biao3 shi4|express
听见|ting1 jian4|hear
学到|xue2 dao4|learn
一件|yi1 jian4|one event (classifier)
不是|bu2 shi4|is not
要求|yao1 qiu2|request; requirement
获得|huo4 de2|obtain
事实|shi4 shi2|fact
是否|shi4 fou3|whether
真实|zhen1 shi2|true
还要|hai2 yao4|still need to
确认|que4 ren4|verify''')
def bi(z,e):return {'zh':z,'en':e}
def seg(z,eid):
 out=[];at=0
 while at<len(z):
  c=z[at]
  if c.isspace():at+=1;continue
  if not c.isalnum():out.append(dict(surface=c,entry_id=None,gloss=None,pinyin=None));at+=1;continue
  keys=[k for k in D if z.startswith(k,at)]
  if not keys:raise ValueError('Unreviewed support: '+z[at:]+' in '+z)
  k=max(keys,key=len);p,g=D[k]
  if k=='和' and (z[at:].startswith('和你们') or z[at:].startswith('和老师') or z[at:].startswith('和同学') or z[at:].startswith('和老人') or z[at:].startswith('和家人')):g='with'
  if k=='看' and (z[at:].startswith('看例句') or eid=='e000690'):g='look at'
  if k=='有' and (z[at:].startswith('有时间') or z[at:].startswith('有很多作业')):g='have'
  if k=='请' and z[at:].startswith('请朋友'):g='ask; invite'
  if k=='感谢':g='thanks; gratitude'
  if k=='决定':g='decide'
  out.append(dict(surface=k,entry_id=eid if k==TARGET[eid] else None,gloss=g,pinyin=p));at+=len(k)
 return out
def py(z,eid):return ' '.join(s['pinyin'] or s['surface'] for s in seg(z,eid))
TARGET={'e000686':'永远','e000687':'消息','e000688':'然而','e000689':'电视','e000690':'看看'}
GRAM=['g-svo','g-time-before-verb','g-negation-bu','g-negation-mei','g-shi','g-you','g-possessive-de','g-question-word','g-reason-yinwei','g-aspect-le','g-location-zai']
def item(text,instructions,payload):return dict(text=text,instructions=instructions,payload=payload,grammar_prerequisites=GRAM)
def pack(eid, intro, meaning, explanation, intro_en, passage, passage_en, scenario, qz,qe,opts,key,expz,expe,evidence, speak_scenario,goal,opening,speak_text,speak_en,mistake,correct,task,write_text,write_en,refexp,usage_note=''):
 ans=[{'id':k,'text':bi(*v)} for k,v in zip('ABC',opts)]
 q=dict(id='q1',prompt=bi(qz,qe),options=ans,answer=key,explanation=bi(expz,expe),evidence_quote=evidence,target_dependent=True)
 recept=dict(scenario=bi(*scenario),questions=[q],pinyin=py(passage,eid),translation_en=passage_en)
 semantic={}
 semantic['listening']=item(passage,PACK['receptive_directions']['listening'],dict(**copy.deepcopy(recept),speakers=[dict(id='narrator',role='Narrator')],delivery_notes='One narrator; natural phrase pauses without highlighting the key.',turns=[dict(speaker='narrator',text=passage)],pronunciation_notes=['Lexical numbered tones are shown; ordinary connected-speech sandhi applies.']))
 semantic['reading']=item(passage,PACK['receptive_directions']['reading'],copy.deepcopy(recept))
 semantic['introduction']=item(intro,bi('读例句，了解意思。','Read the example and learn the meaning.'),dict(explanation_en=explanation,meaning_zh=meaning,example=dict(zh=intro,en=intro_en,pinyin=py(intro,eid)),usage_notes=[usage_note or 'Only the frozen meaning and construction are practiced here.'],pronunciation_notes=['Frozen lexical reading: '+next(x['objective']['pronunciation']['pinyin_numbered'] for x in PACK['items'] if x['entry_id']==eid)+'.']))
 semantic['speaking']=item(speak_text,bi('先说出答案，提交之后再看例句。','Speak first; view the example after submitting.'),dict(scenario=bi(*speak_scenario),goal=bi(*goal),opening=bi(*opening),example_response=dict(zh=speak_text,en=speak_en,pinyin=py(speak_text,eid)),reference_visibility='post_submission_only',common_mistakes=[dict(mistake=mistake,correction=correct)],completion_protocol='rehearsal_only'))
 semantic['writing']=item(write_text,bi('写出答案，也写出原因。','Write your response and include a reason.'),dict(task=bi(*task),target_construction=next(x['objective']['patterns'][0]['construction'] for x in PACK['items'] if x['entry_id']==eid),expectations=bi('准确使用这个词，也写出相关的原因。','Use the target accurately and give a relevant reason for the requested claim or action.'),content_guidance={'0':'Missing the required reason, off task, or no relevant content.','1':'Relevant main statement with a stated but thin or vague reason.','2':'Relevant main statement with a specific reason explaining the requested claim or action.'},usage_guidance={'0':'Selected target construction absent or meaning unrecoverable.','1':'Target construction recognizable with a form or word-order error.','2':'Target meaning and construction accurate; this score is independent of reason presence or quality.'},reference_response=write_text,reference_translation_en=write_en,reference_explanation=refexp,acceptable_variation=['Other contextually suitable content and specific reasons are acceptable; exact wording is not required.'],common_failures=['A missing required reason earns content 0; a thin stated reason earns content 1.','Evaluate target usage independently of reason presence, quality, placement, or because-clause grammar.'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'))
 return semantic

def seal(eid,s):
 if eid=='e000689':
  s['speaking']['payload']['common_mistakes'][0]['explanation_en']='The classifier phrase can be valid in a device-focused context. For this task, practice watching programming without a numeral-classifier phrase; the correction is not a general claim that device phrases are ungrammatical.'
 for k,it in s.items():
  it['segments']=seg(it['text'],eid)
  it['field_segments']=[dict(path=p,segments=seg(z,eid)) for p,z in field_coverage.discover_fields(it)]
 obj=next(x for x in PACK['items'] if x['entry_id']==eid)
 starter.assemble(obj['objective'],obj['job'],s)
 suffix={'e000686':'-semantic-contextual-r2.json','e000688':'-semantic-contextual-r3.json','e000689':'-semantic-contextual-r2.json','e000690':'-semantic-contextual-r2.json'}.get(eid,'-semantic.json')
 p=OWN/(eid+suffix)
 if p.exists():raise ValueError('Refusing to overwrite sealed '+str(p))
 p.write_bytes(starter.encoded(s));print(eid,hashlib.sha256(p.read_bytes()).hexdigest(),sum('\u3400'<=c<='\u9fff' for c in s['listening']['text']))
 return p

def e687():
 return pack('e000687',
 '我在机场听到一条消息：飞机晚点。','听到的关于事情的新情况。',
 'Here the noun means a piece of news: information about an event or development that someone hears or learns. Use it after hear/learn, with one-item or this-item classifier support. The word does not guarantee truth or official confirmation.',
 'At the airport I heard a piece of news: the plane was delayed.',
 '小林在图书馆听到一条消息：下个月有读书活动。工作人员在桌上放了两本书，旁边有几个人说话。小林还想问活动的时间和怎么报名。',
 'At the library Xiaolin heard a piece of news: there will be a reading event next month. A staff member put two books on the table, and several people were talking nearby. Xiaolin also wants to ask about the event time and how to register.',
 ('图书馆的读书活动。','A library reading event.'),
 '小林把听到的内容当作哪种内容？','What kind of content does Xiaolin take what he heard to be?',
 [('活动的新情况。','Information about a development concerning the event.'),('个人提出的活动办法。','An individual’s proposed method for the event.'),('活动中要回答的问题。','A question to answer during the event.')],
 'A','消息表示关于事情的信息。','The target noun identifies information about an event or development; it does not mean a proposed method or a question.',
 '小林在图书馆听到一条消息',
 ('你在学校听到教室换到了楼上。你和同学说话。','At school you hear that the classroom has moved upstairs. You are talking to a classmate.'),
 ('用消息说出你听到了什么。','Use the target noun in the hear/learn plus one-item construction to say what you heard.'),
 ('先说你听到了什么，再说教室的情况。','Start by saying what you heard, then give the classroom update.'),
 '我听到一条消息：教室换到了楼上。','I heard a piece of news: the classroom has moved upstairs.',
 '我听到一个消息。','我听到一条消息。',
 ('你在公园听到大门六点关门。用消息写出你听到的内容，也说明为什么要告诉朋友。','At the park you hear that the main gate closes at six. Use the target noun in the hear/learn plus one-item construction to report what you heard, and explain why you need to tell a friend.'),
 '我听到一条消息：公园大门六点关门。我要告诉朋友，因为他想晚上去散步。',
 'I heard a piece of news: the park main gate closes at six. I need to tell my friend because he wants to go for a walk in the evening.',
 'The evening walk is the reason for telling the friend about the gate closing, not the reason the gate closes.',
 'Use the news noun after hear/learn with the classifier for one item or this item. Personal digital messages, sending and replying are outside this objective; news is not automatically verified.')

vocab('''放|fang4|put
了|le5|completed-action marker
中|zhong1|during; within
个|ge4|general classifier''')

vocab('''东西|dong1 xi5|thing; object
人|ren2|person; people
家|jia1|home
医院|yi1 yuan4|hospital
等候|deng3 hou4|wait
旅行到了|lv3 xing2 dao4 le5|have arrived while traveling
地方|di4 fang5|place; part
这里|zhe4 li3|here
当地|dang1 di4|local
与|yu3|with; in relation to
时|shi2|when
到|dao4|until; to
对|dui4|toward
在将来|zai4 jiang1 lai2|in the future
一张|yi1 zhang1|one flat item (classifier)
一幅|yi1 fu2|one picture (classifier)
一件|yi1 jian4|one item or event (classifier)
一台|yi1 tai2|one machine (classifier)
台|tai2|classifier for machines
大家|da4 jia1|everyone
还要|hai2 yao4|still need to
一起|yi1 qi3|together
自己|zi4 ji3|one’s own; oneself
大家|da4 jia1|everyone
你们|ni3 men5|you (plural)
这位|zhe4 wei4|this person (polite classifier)
所有的|suo3 you3 de5|all
里|li3|in
很像|hen3 xiang4|look very much like
一下|yi1 xia4|briefly
手里|shou3 li3|in one’s hand
手里的|shou3 li3 de5|held in one’s hand
奶奶|nai3 nai5|grandmother
离开|li2 kai1|leave
学校门口|xue2 xiao4 men2 kou3|entrance of the school
门口|men2 kou3|entrance
站|zhan4|stand
带|dai4|bring; take along
比赛|bi3 sai4|competition
第一次|di4 yi1 ci4|first time
家人|jia1 ren2|family members
来|lai2|come
接|jie1|pick up
走|zou3|leave; walk
以前|yi3 qian2|before
想起|xiang3 qi3|recall
这些|zhe4 xie1|these
事|shi4|events; things
将来|jiang1 lai2|the future
所有|suo3 you3|all
日子|ri4 zi5|days
只|zhi3|only
今年|jin1 nian2|this year
一天|yi1 tian1|one day
多长|duo1 chang2|how long
旅行|lv3 xing2|travel
山上|shan1 shang4|on the mountain
帮助|bang1 zhu4|help
向|xiang4|to; toward
感谢|gan3 xie4|thank
那天|na4 tian1|that day
大海|da4 hai3|the sea
看见|kan4 jian4|see
以后|yi3 hou4|in the future
一直|yi1 zhi2|continuously
下去|xia4 qu4|onward; continuing
对比|dui4 bi3|contrast
前面|qian2 mian4|preceding part
后面|hou4 mian4|following part
不同|bu4 tong2|different
预期|yu4 qi1|expectation
关系|guan1 xi5|relationship
联系|lian2 xi4|connect
怎样|zen3 yang4|in what way
正好|zheng4 hao3|exactly
实现|shi2 xian4|come true
同时|tong2 shi2|at the same time
另一件|ling4 yi1 jian4|another event
结果|jie2 guo3|outcome
发生|fa1 sheng1|happen
原来|yuan2 lai2|original
想法|xiang3 fa3|idea; intention
作者|zuo4 zhe3|author
两个|liang3 ge4|two
住|zhu4|stay; live
旅馆|lv3 guan3|hotel
房间|fang2 jian1|room
小|xiao3|small
价格|jia4 ge2|price
高|gao1|high
作业|zuo4 ye4|homework
很多|hen3 duo1|many; a lot
做完|zuo4 wan2|finish doing
计划|ji4 hua4|plan
开门|kai1 men2|open
出门|chu1 men2|go out
前|qian2|before
桌子|zhuo1 zi5|table
上|shang4|on
地图|di4 tu2|map
雨|yu3|rain
下雨|xia4 yu3|rain
跑步|pao3 bu4|run
回家|hui2 jia1|go home
练习|lian4 xi2|practice
天气|tian1 qi4|weather
冷|leng3|cold
游泳|you2 yong3|swim
准备|zhun3 bei4|prepare
好|hao3|ready; good
学生|xue2 sheng5|student
休息|xiu1 xi5|rest
但是|dan4 shi4|but
连接|lian2 jie1|connect
句子|ju4 zi5|sentence; clause
解释|jie3 shi4|explain
选择|xuan3 ze2|choice; choose
决定|jue2 ding4|decision; decide
仍然|reng2 ran2|still
外面|wai4 mian4|outside
便宜|pian2 yi5|inexpensive
贵|gui4|expensive
买|mai3|buy
晚饭|wan3 fan4|dinner
沙发|sha1 fa1|sofa
坐|zuo4|sit
杯子|bei1 zi5|cup
茶|cha2|tea
手机|shou3 ji1|mobile phone
房里|fang2 li3|in the room
小时|xiao3 shi2|hour
节目|jie2 mu4|program
机器|ji1 qi4|machine
检查|jian3 cha2|inspect
修理|xiu1 li3|repair
坏|huai4|broken
地方|di4 fang5|part; place
做|zuo4|do
结束|jie2 shu4|end
儿童|er2 tong2|children
动画|dong4 hua4|animation
爱|ai4|love
周末|zhou1 mo4|weekend
新闻|xin1 wen2|news programming
历史|li4 shi3|history
故事|gu4 shi5|story
工作|gong1 zuo4|work
累|lei4|tired
放松|fang4 song1|relax
活动室|huo2 dong4 shi4|activity room
老人|lao3 ren2|older people
家里|jia1 li3|at home
晚会|wan3 hui4|evening variety show
声音|sheng1 yin1|sound
快|kuai4|quickly
详细|xiang2 xi4|in detail
研究|yan2 jiu1|study; investigate
两次|liang3 ci4|twice
动作|dong4 zuo4|action
照片|zhao4 pian4|photograph
这张|zhe4 zhang1|this flat item (classifier)
桌上的|zhuo1 shang4 de5|on the table
画|hua4|picture; painting
颜色|yan2 se4|color
蓝色|lan2 se4|blue
红色|hong2 se4|red
花|hua1|flower
纸|zhi3|paper
展览|zhan3 lan3|exhibition
门|men2|door
拿|na2|hold; take
笔|bi3|pen
等着|deng3 zhe5|be waiting
如何|ru2 he2|how
理解|li3 jie3|understand
轻松|qing1 song1|light; easy
短暂|duan3 zan4|brief
两|liang3|two
次|ci4|occurrence classifier
同意|tong2 yi4|approve; agree
窗边|chuang1 bian1|by the window
新衣服|xin1 yi1 fu5|new clothes
衣服|yi1 fu5|clothes
商店|shang1 dian4|shop
杯|bei1|cup classifier
这幅|zhe4 fu2|this picture (classifier)
这件|zhe4 jian4|this item (classifier)
眼|yan3|look (counted glimpse)
短|duan3|short
一次|yi1 ci4|once
请你|qing3 ni3|please (addressing you)
邀请|yao1 qing3|invite
海报|hai3 bao4|poster
日期|ri4 qi1|date
画展|hua4 zhan3|art exhibition
让|rang4|ask; let
展示|zhan3 shi4|show
短时间|duan3 shi2 jian1|a short time
''')

def e686():
 return pack('e000686',
 '我永远记得奶奶。','在将来所有的日子里一直记得。',
 'Before the verb remember, this temporal adverb presents remembering as continuing for all future time. It can express an enduring promise or strong feeling; it does not specify a number of years or a frequency.',
 'I will remember my grandmother forever.',
 '小林今天离开学校。她在学校门口说：我永远记得带我参加第一次比赛的老师。家人来接她，她还想和老师说说话，再一起走。',
 'Xiaolin is leaving school today. At the entrance she says, “I will forever remember the teacher who took me to my first competition.” Her family has come to pick her up. She still wants to talk with the teacher before they leave together.',
 ('小林离开学校。','Xiaolin leaves school.'),
 '小林说她记得老师多长时间？','For how long does Xiaolin say she will remember the teacher?',
 [('将来所有的日子。','For all future days.'),('只到今年结束。','Only until the end of this year.'),('只记得一天。','For only one day.')],
 'A','永远表示将来所有的时间。','Here the adverb presents remembering as lasting for all future time, rather than ending after a limited period.',
 '我永远记得带我参加第一次比赛的老师',
 ('旅行时，朋友在山上帮助你。现在你想向朋友说出感谢。','During a trip a friend helped you on a mountain. Now you want to express thanks to the friend.'),
 ('用永远和记得说出对朋友的感谢。','Use the target adverb before remember to express enduring remembrance of the friend in thanks.'),
 ('先说你以后怎样记得这位朋友。','Start by saying how you will remember this friend in the future.'),
 '我永远记得你。','I will remember you forever.',
 '我记得永远你。','我永远记得你。',
 ('写你第一次看见大海的那天。用永远和记得说出你怎样记得那天，也解释为什么。','Write about the day you first saw the sea. Use the target adverb before remember to say how you will remember that day, and explain why.'),
 '我永远记得那天，因为那天我第一次看见大海。',
 'I will remember that day forever because it was the first time I saw the sea.',
 'The first sight of the sea explains the writer’s enduring remembrance of that day.',
 'Place the adverb before remember with a person or event as the remembered object. Other predicates, negative patterns and attributive uses remain outside this objective.')

def e688():
 return pack('e000688',
 '这件衣服很贵，然而奶奶买了。','后面的情况与前面的预期不同。',
 'This relatively formal connector introduces statement B as contrasting with statement A or with the expectation A raises. Both statements remain interpretable; B need not deny A. The selected pattern is statement A, however statement B.',
 'This item of clothing is expensive; however, grandmother bought it.',
 '小林介绍旅馆的情况：房间很小，然而价格很高。她在桌上放了地图，还和家人说了明天的计划。晚上朋友来问她今天做了什么。',
 'Xiaolin describes the hotel: the room is small; however, the price is high. She put a map on the table and told her family tomorrow’s plan. In the evening a friend came to ask what she had done today.',
 ('小林介绍旅馆。','Xiaolin describes a hotel.'),
 '作者用然而怎样联系两个情况？','How does the author use the connector to relate the two situations?',
 [('后面与前面的预期不同。','The latter differs from the expectation raised by the former.'),('后面是前面的原因。','The latter is the cause of the former.'),('后面是同时发生的另一件事。','The latter is simply another event happening at the same time.')],
 'A','然而表示后面与前面的预期不同。','The connector introduces a contrast with the expectation raised by the preceding statement; it does not mark a cause or mere simultaneity.',
 '房间很小，然而价格很高',
 ('你介绍一次游泳活动。天气很冷，大家都参加了。','You are giving a deliberate account of a swimming event. It was cold, and everyone participated.'),
 ('用然而连接天气和大家参加的情况。','Use the target connector to contrast the weather with everyone’s participation.'),
 ('先说天气，再说大家参加的情况。','Start with the weather, then describe everyone’s participation.'),
 '天气很冷，然而大家都参加了游泳活动。','The weather was cold; however, everyone participated in the swimming event.',
 '天气很冷，然而但是大家都参加了游泳活动。','天气很冷，然而大家都参加了游泳活动。',
 ('你想休息，还有很多作业。用然而连接这两个情况，再解释为什么你决定先做作业。','You want to rest and still have a lot of homework. Use the target connector to relate these two contrasting situations, then explain why you decide to do homework first.'),
 '我想休息，然而我还有很多作业。我决定先做作业，因为明天要提交。',
 'I want to rest; however, I still have a lot of homework. I decide to do it first because it must be submitted tomorrow.',
 'The submission tomorrow explains the decision to do the homework first. The connector contrasts the desire to rest with the remaining homework.',
 'Use one connector at the beginning of contrasting statement B. Do not stack it with another but-connector, use it between ordinary nouns, or interpret it as therefore.')

def e689():
 return pack('e000689',
 '奶奶在医院等候时看电视。','看电视时看的节目内容。',
 'In the selected viewer plus watch plus television construction, the noun refers to television programming watched for information or entertainment. It does not mean inspecting the outside of a physical television set, and specifies no particular program or device.',
 'Grandmother watches television while waiting at the hospital.',
 '今天晚饭后小王在家看电视。他坐在沙发上，桌子上有茶和一个杯子。朋友来到他家，把手机放在桌上，问他明天上午想做什么。',
 'After dinner today Xiaowang watches television at home. He sits on the sofa, with tea and a cup on the table. A friend comes to his home, puts a phone on the table, and asks what he wants to do tomorrow morning.',
 ('小王晚饭后的活动。','Xiaowang’s activity after dinner.'),
 '小王晚饭后在做什么？','What is Xiaowang doing after dinner?',
 [('看节目内容。','Watching program content.'),('检查机器外面。','Inspecting the outside of the device.'),('修理机器坏的地方。','Repairing a broken part of the device.')],
 'A','看电视表示看节目内容。','In the selected construction the target noun refers to television programming, so the activity is watching content, rather than inspecting or repairing the set.',
 '晚饭后小王在家看电视',
 ('你在活动室，想和老人一起休息。说出你想做的活动。','You are in an activity room and want to relax with older people. State the activity you want to do.'),
 ('用看和电视说出你想做什么。','Use watch plus the target noun to say what you want to do.'),
 ('先向老人说出你的想法。','Start by telling the older people your idea.'),
 '我想和你们一起看电视。','I want to watch television with you.',
 '我想和你们一起看一台电视。','我想和你们一起看电视。',
 ('你旅行到了一个新地方。用看和电视写出你想做的活动，也解释为什么选择这个活动。','You have arrived in a new place while traveling. Use watch plus the target noun to say what activity you want to do and explain why you choose it.'),
 '我想看电视，因为我想了解当地的新闻。',
 'I want to watch television because I want to learn about local news.',
 'The desire to learn local news explains the traveler’s choice to watch television.',
 'No numeral-classifier phrase is used in this programming construction. A physical-set counting construction is outside the selected practice; a device phrase can be grammatical in another context.')

def e690():
 return pack('e000690',
 '我看看这张照片。','用短时间看一个东西。',
 'With an overt visible object, this reduplicated verb means take a brief or casual look. It presents a limited or light action, not exactly two looks; it does not entail understanding, approval or detailed investigation.',
 'I take a brief look at this photograph.',
 '今天上午画展门口有一张海报，小李说：请看看这张海报。朋友站在旁边，手里有纸和笔。两个人下午有时间，还想去公园散步。',
 'This morning there is a poster at the entrance to the art exhibition. Xiaoli says, “Please take a brief look at this poster.” A friend stands nearby, with paper and a pen in hand. They both have time in the afternoon and also want to take a walk in the park.',
 ('画展门口的海报。','A poster at the art exhibition entrance.'),
 '小李请朋友怎样看海报？','How does Xiaoli ask the friend to look at the poster?',
 [('短时间看一下。','Take a brief look.'),('详细研究。','Study it in detail.'),('看两次。','Look exactly twice.')],
 'A','看看表示短暂的动作，不表示两次。','The target verb presents a brief or light look; reduplication does not specify exactly two looks or a detailed study.',
 '请看看这张海报',
 ('你在商店，手里有一件新衣服，朋友在旁边。','In a shop you hold a new item of clothing, with a friend beside you.'),
 ('用看看邀请朋友看衣服。','Use the target verb followed by the visible clothing item to invite the friend to take a brief look.'),
 ('先请朋友看你手里的东西。','Start by asking the friend to look at what you are holding.'),
 '请看看这件衣服。','Please take a brief look at this item of clothing.',
 '请看看两次这件衣服。','请看看这件衣服。',
 ('你家窗边有一幅画。用看看请朋友看这幅画，也解释为什么想让朋友看。','There is a picture by your window at home. Use the target verb followed by the visible picture to ask a friend to take a brief look, and explain why you want the friend to look.'),
 '请看看这幅画，因为画里的花很像你家的花。',
 'Please take a brief look at this picture because its flowers look very much like the flowers at your home.',
 'The resemblance to the friend’s flowers explains the invitation to look at the picture.',
 'The second syllable has neutral tone. The limited visual action is practiced here without an inserted aspect marker or an attached repetition count; exactly-twice wording requires a different construction.')

if __name__=='__main__':
 for e in sys.argv[1:]:seal(e,globals()['e'+e[-3:]]())
