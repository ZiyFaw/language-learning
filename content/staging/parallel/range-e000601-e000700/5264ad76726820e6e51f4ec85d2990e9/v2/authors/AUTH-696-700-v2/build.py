import json,sys,re,copy,hashlib
from pathlib import Path
ROOT=Path('/workspace/language-learning'); HERE=Path(__file__).parent
sys.path.insert(0,str(ROOT/'content/production/starter')); import starter
P=json.load(open(ROOT/'content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2/packets/AUTH-696-700-v2.json'))
D={}
def vocab(lines):
 for line in lines.strip().split('\n'):
  a,b,c=line.split(';');D[a]=(b,c)
vocab('''的;de5;links the stated source or possessor to the following noun
声音;sheng1 yin1;audible sound from the stated inanimate source
型;xing2;type marker in the ABO blood expression
血;xue4;blood
A;English letter name /eɪ/;ABO category label A
B;English letter name /biː/;ABO category label B
AB;English letter names /eɪ biː/;ABO category label AB, spoken A then B
O;English letter name /oʊ/;ABO category label O, the letter O
雨;yu3;rain
钟;zhong1;clock
风;feng1;wind
火车;huo3 che1;train
今天;jin1 tian1;today
展览;zhan3 lan3;exhibition
有;you3;there is or are
三个;san1 ge4;three
主题;zhu3 ti2;theme
老师;lao3 shi1;teacher
给;gei3;give to
我们;wo3 men5;us
一张;yi1 zhang1;one flat item
表;biao3;form
我;wo3;I
选;xuan3;choose
是;shi4;is, identifies the subject
小林;Xiao3 Lin2;Xiaolin, a person's name
负责;fu4 ze2;be responsible for
海报;hai3 bao4;poster
小王;Xiao3 Wang2;Xiaowang, a person's name
明天;ming2 tian1;tomorrow
大家;da4 jia1;everyone
一起;yi4 qi3;together
讨论;tao3 lun4;discuss
这个;zhe4 ge5;this
设计;she4 ji4;design
什么;shen2 me5;what
外形;wai4 xing2;outward shape
颜色;yan2 se4;color
这;zhe4;this
指;zhi3;refer to
发出;fa1 chu1;emit
可;ke3;can
听见;ting1 jian4;hear
读;du2;read
短文;duan3 wen2;short passage
听;ting1;listen to
录音;lu4 yin1;recording
回答;hui2 da2;answer
问题;wen4 ti2;question
学习;xue2 xi2;study
例子;li4 zi5;example
练习;lian4 xi2;practice
说;shuo1;say
你;ni3;you
为;wei4;for
玩具;wan2 ju4;toy
目录;mu4 lu4;catalog
命名;ming4 ming2;name
用;yong4;use
短语;duan3 yu3;phrase
说明;shuo1 ming2;explain
来源;lai2 yuan2;source
请;qing3;please
开始;kai1 shi3;begin
介绍;jie4 shao4;introduce
音效;yin1 xiao4;sound effect
写;xie3;write
两句;liang3 ju4;two sentences
游戏;you2 xi4;game
菜单;cai4 dan1;menu
选择;xuan3 ze2;choose
并;bing4;and
给出;gei3 chu1;give
理由;li3 you2;reason
因为;yin1 wei4;because
故事;gu4 shi4;story
发生;fa1 sheng1;take place
车站;che1 zhan4;railway station
在;zai4;be located at
名字;ming2 zi5;name
不是;bu4 shi4;is not
这里;zhe4 li3;here
类别;lei4 bie2;category
标记;biao1 ji4;marker
表达;biao3 da2;express
一种;yi1 zhong3;one kind
血液;xue4 ye4;blood
种类;zhong3 lei4;kind
登记;deng1 ji4;register
卡;ka3;card
上;shang4;on
内容;nei4 rong2;content
看;kan4;look at
医院;yi1 yuan4;hospital
护士;hu4 shi5;nurse
一份;yi1 fen4;one copy
资料;zi1 liao4;information
只;zhi3;only
读出;du2 chu1;read out
这一行;zhe4 yi1 hang2;this line
旁边;pang2 bian1;beside it
姓名;xing4 ming2;personal name
日期;ri4 qi1;date
都;dou1;all
空白;kong4 bai2;blank
等;deng3;wait for
本人;ben3 ren2;the person concerned
确认;que4 ren4;confirm
以后;yi3 hou4;after
再;zai4;then, at a later step
填写;tian2 xie3;fill in
这一项;zhe4 yi1 xiang4;this item
记录;ji4 lu4;record
哪类;na3 lei4;which kind
信息;xin4 xi1;information
数量;shu4 liang4;quantity
样本;yang4 ben3;sample
编号;bian1 hao4;serial number
急救;ji2 jiu4;first aid
演习;yan3 xi2;drill
扮演;ban4 yan3;play the role of
志愿者;zhi4 yuan4 zhe3;volunteer
告诉;gao4 su5;tell
同伴;tong2 ban4;partner
虚构;xu1 gou4;fictional
人物;ren2 wu4;character
小安;Xiao3 An1;Xiao'an, a person's name
哪;na3;which
一栏;yi1 lan2;one field
档案;dang4 an4;file
留空;liu2 kong4;leave blank
清楚;qing1 chu5;clear
已经;yi3 jing1;already
检测;jian3 ce4;test
结果;jie2 guo3;result
这是;zhe4 shi4;this is
表示;biao3 shi4;indicate
连接;lian2 jie1;link
名词;ming2 ci2;noun
不要;bu2 yao4;do not
省略;sheng3 lüe4;omit''')
TARGETS={'e000700':'声音','e000699':'型','e000698':'另外','e000697':'变成','e000696':'印度'}
def seg(text,eid):
 out=[];at=0;keys=sorted(D,key=len,reverse=True)
 while at<len(text):
  c=text[at]
  if c.isspace():at+=1;continue
  if not c.isalnum():out.append(dict(surface=c,entry_id=None,gloss=None,pinyin=None));at+=1;continue
  k=next((k for k in keys if text.startswith(k,at)),None)
  if k is None: raise ValueError('Need contextual map: '+repr(text[at:])+' in '+text)
  pin,gloss=D[k]
  if eid=='e000696' and text=='小文是在印度。' and k=='是':gloss='emphasis marker in a marked locative statement; outside the neutral practice form'
  out.append(dict(surface=k,entry_id=eid if k==TARGETS[eid] else None,gloss=gloss,pinyin=pin));at+=len(k)
 return out
def bi(zh,en):return dict(zh=zh,en=en)
def example(zh,en):return dict(zh=zh,en=en,pinyin=' '.join(x['pinyin'] for x in seg(zh,CUR) if x['pinyin']))
def item(text,inst,payload,grammar):return dict(text=text,instructions=inst,payload=payload,grammar_prerequisites=grammar)
def finish(eid,s):
 data=next(i for i in P['items'] if i['entry_id']==eid)
 for kind,i in s.items():
  i['segments']=seg(i['text'],eid)
  i['field_segments']=[dict(path=p,segments=seg(v,eid)) for p,v in starter.field_coverage.discover_fields(i)]
 bundle=starter.assemble(data['objective'],data['job'],s)
 path=ROOT/data['semantic_output'];starter.save(path,s)
 print(eid,str(path),starter.file_hash(path), 'PASS',sum('\u3400'<=c<='\u9fff' for c in s['listening']['text']))
 return bundle
EXP=dict(required_attempt='Withhold passage English translation, target gloss scaffolds and answer explanations until submission. Any optional assisted view is separately labeled and is not a required unassisted attempt.',renderer_enforcement='Written metadata only; application renderer not inspected.',post_submission_fields=['translation_en','questions.explanation','target_gloss'])
def receptive(text,scenario,q,notes,grammar):
 pin=' '.join(x['pinyin'] for x in seg(text,CUR) if x['pinyin']); trans=TRANS
 common=dict(scenario=scenario,questions=[q],pinyin=pin,translation_en=trans,exposure_policy=EXP,support_notes=notes)
 l=copy.deepcopy(common);l.update(speakers=[dict(id='narrator',role='Narrator describing the stated situation')],turns=[dict(speaker='narrator',text=text)],delivery_notes='One narrator; pause at sentence boundaries. Written script only.',pronunciation_notes=notes)
 return dict(listening=item(text,P['receptive_directions']['listening'],l,grammar),reading=item(text,P['receptive_directions']['reading'],copy.deepcopy(common),grammar))
def question(zh,en,opts,ans,ez,ee,quote):return dict(id='q1',prompt=bi(zh,en),options=[dict(id=k,text=bi(*o)) for k,o in zip('ABC',opts)],answer=ans,explanation=bi(ez,ee),evidence_quote=quote,target_dependent=True)
def intro(text,meaning,expl,en,notes,grammar):
 return item(text,bi('学习例子。','Study the example.'),dict(meaning_zh=meaning,explanation_en=expl,example=example(text,en),usage_notes=notes,pronunciation_notes=notes),grammar)
def speaking(text,scenario,goal,opening,en,mistake,correction,notes,grammar):
 return item(text,bi('练习说。','Practise speaking.'),dict(scenario=scenario,goal=goal,opening=opening,example_response=example(text,en),reference_visibility='post_submission_only',common_mistakes=[dict(mistake=mistake,correction=correction)],completion_protocol='rehearsal_only',support_notes=notes),grammar)
def writing(text,task,expect,en,explanation,variation,notes,grammar,construction):
 return item(text,bi('练习写。','Practise writing.'),dict(task=task,target_construction=construction,expectations=expect,content_guidance={'0':'No relevant response or required reason missing.','1':'Relevant choice/claim with a thin or unclear supporting reason.','2':'Fulfils the task and gives a clear reason for the requested choice/claim.'},usage_guidance={'0':'Target relation absent or incorrectly formed.','1':'Recognizable target relation with a local error.','2':'Correct target construction; score independently of reason presence, strength, placement or unrelated reason-clause grammar.'},reference_response=text,reference_translation_en=en,reference_explanation=explanation,acceptable_variation=[variation],common_failures=['Omitting the required reason gives content 0; thin reason gives content 1. Target usage remains a separate score.'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only',support_notes=notes),grammar)

def e700():
 global CUR,TRANS;CUR='e000700'
 notes=['声音 sheng1 yin1 means audible sound from the explicitly named inanimate source. 雨 yu3 rain; 钟 zhong1 clock; 风 feng1 wind; 火车 huo3 che1 train. g-possessive-de: source + 的 de5 + 声音 links source to its sound, not the source object. No voice, quality/loudness, quantity or hearing/producing construction is being taught.','g-shi identifies a theme with a noun phrase; g-you introduces existence, g-svo supports choose/discuss, g-time-before-verb places 今天/明天 before the predicate; g-reason-yinwei introduces the reason. All other Chinese vocabulary has contextual annotations.']
 g=['g-possessive-de','g-shi','g-you','g-svo','g-time-before-verb','g-reason-yinwei','g-location-zai']
 s={'introduction':intro('雨的声音。','雨等来源发出的可听见的内容。','Here 声音 means an audible sound from an explicitly stated inanimate source. 的 links the source to its sound.','The sound of rain.',notes,g)}
 text='今天的展览有三个主题，老师给我们一张表。我选的主题是钟的声音。小林负责海报，小王负责目录。明天大家一起讨论这个设计。'
 TRANS='Today’s exhibition has three themes, and the teacher gives us a form. The theme I choose is the sound of a clock. Xiaolin is responsible for the poster and Xiaowang for the catalog. Tomorrow everyone will discuss this design together.'
 q=question('我选的主题是什么？','What is the theme I choose?',[('钟的外形','The outward shape of a clock'),('钟发出的可听见的内容','What a clock emits that can be heard'),('钟的颜色','The color of a clock')],'B','钟的声音指钟发出的可听见的内容。','The phrase means the audible sound of the clock. It names neither its outward shape nor its color.','我选的主题是钟的声音。')
 s.update(receptive(text,bi('展览主题。','An exhibition theme.'),q,notes,g))
 s['speaking']=speaking('风的声音。',bi('你为玩具目录命名。','You are naming an item for a toy catalog.'),bi('用声音短语说明来源。','Use a 声音 phrase to identify the source.'),bi('请开始介绍风。','Begin by introducing wind.'),'The sound of wind.','风声音。','风的声音。',notes+['The correction practises the selected source + 的 + 声音 phrase; it does not claim every 的-less compound is impossible.'],g)
 s['writing']=writing('我选火车的声音。因为故事发生在车站。',bi('写两句。为游戏菜单选择火车，用声音短语说明选择，并给出理由。','Write two sentences. Choose the train for a game menu, state your choice using a 声音 phrase, and give a reason for that choice.'),bi('说明选择，并给出理由。','State the choice and give its reason.'),'I choose the sound of a train. Because the story takes place at a railway station.','The first sentence selects the explicitly sourced audible sound; the second gives the railway-station setting as the reason for selecting it. Exactly two sentences.','A different clear reason for choosing the train sound is acceptable.',notes,g,'[explicit inanimate source] + 的 + 声音')
 return finish(CUR,s)
def e699():
 global CUR,TRANS;CUR='e000699'
 notes=['Concrete support convention requiring independent review: A is the English letter name /eɪ/, B /biː/, AB /eɪ biː/ (A then B), O /oʊ/ (letter O, never digit zero). These IPA English letter names are intentionally explicit support readings, not numbered Mandarin pinyin. 血 is xue4 in formal blood-type terminology. Target 型 remains xing2. The objective source supplies none of these support pronunciations.','A/B/AB/O are ABO category labels. In each contiguous expression the label gives the category, 型 contributes type, and 血 means blood. Segments preserve label / target morpheme / blood; this is pedagogical morpheme annotation, not three independent syntactic words. No Rh or other type constructions.','Complete-clause support: g-shi identification, g-possessive-de associative 的, g-svo read/write/confirm, g-time-before-verb places 明天 before action, g-reason-yinwei introduces reason, g-location-zai places the hospital scene; 没有/不要 and other forms are avoided. Explicit contextual annotations scaffold every word.']
 g=['g-shi','g-possessive-de','g-svo','g-time-before-verb','g-reason-yinwei','g-location-zai','g-you']
 s={'introduction':intro('A型血。','血液类别的标记。','型 is the bound type element in an ABO label + 型 + 血 expression: A supplies the category label and 血 means blood. This teaches the nominal expression only.','Type A blood.',notes,g)}
 text='今天在医院，护士给我一份资料。我只读出这一行：AB型血。旁边的姓名、日期都空白。护士等本人确认以后再填写，明天大家一起看这份资料。'
 TRANS='Today at the hospital a nurse gives me a document. I read out only this line: type AB blood. The name and date beside it are both blank. The nurse will fill them in after the person concerned confirms them; tomorrow everyone will look at this document together.'
 q=question('这一行记录哪类信息？','What kind of information does this line record?',[('血液的种类','The kind of blood'),('血液的数量','The quantity of blood'),('样本的编号','The serial number of a sample')],'A','型表示血液的类别。','型 marks the blood type: AB is the category label and 血 is blood. This is a kind, rather than an amount or a sample serial number.','AB型血')
 s.update(receptive(text,bi('医院资料。','A hospital document.'),q,notes,g))
 s['speaking']=speaking('小安是B型血。',bi('急救演习：你扮演志愿者。小安是虚构人物。','First-aid drill: you play a volunteer. Xiao’an is fictional.'),bi('用B、型、血告诉同伴小安的信息。','Use B, 型 and 血 to tell your partner Xiao’an’s information.'),bi('请开始介绍小安。','Begin by introducing Xiao’an.'),'Xiao’an has type B blood.','小安是B血。','小安是B型血。',notes+['g-shi complete clause: 小安 is the named fictional person; 是 identifies the person with the blood-type description. The required correction restores the selected bound type element.'],g)
 s['writing']=writing('我写O型血。因为检测结果已经确认。',bi('虚构人物的档案：写两句。用O、型、血填写一栏，并给出填写而不是留空的理由。','A fictional character file: write two sentences. Use O, 型 and 血 to fill one field, and give a reason for filling it rather than leaving it blank.'),bi('填写一栏，并给出理由。','Fill one field and give a reason for filling it.'),'I write type O blood. Because the test result has already been confirmed.','The first sentence supplies the contiguous ABO expression; the second says the test result has been confirmed, justifying filling this field rather than leaving it blank. Exactly two sentences.','Another clear fictional reason for filling the field is acceptable.',notes,g,'[ABO label] + 型 + 血, written contiguously')
 return finish(CUR,s)
vocab('''这份;zhe4 fen4;this document
而;er2;rather than''')
vocab("""另外;ling4 wai4;in addition, introducing a related complete statement
野餐;ye3 can1;picnic
面包;mian4 bao1;bread
水;shui3;water
图书馆;tu2 shu1 guan3;library
周末;zhou1 mo4;weekend
开门;kai1 men2;be open
学生;xue2 sheng5;student
可以;ke3 yi3;may, is permitted to
借;jie4;borrow
书;shu1;book
周六;zhou1 liu4;Saturday
下午;xia4 wu3;afternoon
活动;huo2 dong4;activity
地点;di4 dian3;location
二楼;er4 lou2;second floor
这些;zhe4 xie1;these
安排;an1 pai2;arrangements
方便;fang1 bian4;convenient
先;xian1;first
一起;yi4 qi3;together
了解;liao3 jie3;learn about
两项;liang3 xiang4;two items
关系;guan1 xi5;relation
第二项;di4 er4 xiang4;the second item
补充;bu3 chong1;supplement
第一项;di4 yi1 xiang4;the first item
取消;qu3 xiao1;cancel
导致;dao3 zhi4;cause
相关;xiang1 guan1;related
信息;xin4 xi1;information
房间;fang2 jian1;room
桌子;zhuo1 zi5;desk
窗户;chuang1 hu5;window
两点;liang3 dian3;two points
推荐;tui1 jian4;recommend
一个;yi1 ge4;one
课;ke4;course
第二句;di4 er4 ju4;the second sentence
人数;ren2 shu4;number of people
少;shao3;few
时间;shi2 jian1;time
合适;he2 shi4;suitable
理由;li3 you2;reason
新增;xin1 zeng1;newly added
这一点;zhe4 yi1 dian3;this point
并且;bing4 qie3;and also
取消;qu3 xiao1;cancel""")
def e698():
 global CUR,TRANS;CUR='e000698'
 notes=['另外 ling4 wai4 begins a second sentence and adds another relevant complete statement on the same topic. It neither gives the reason for the first statement nor cancels it. The comma is punctuation, with no lexical pronunciation. No quantity-modifier, subject-internal or separately-before-verb use is licensed.','g-you: 有 introduces existence (food, room features); g-location-zai: 在 gives an activity location; g-svo supplies borrow/discuss/choose; g-time-before-verb places calendar phrases before the predicate; g-reason-yinwei supplies a reason for the recommendation. 可以 ke3 yi3 explicitly means permission. All nouns, adjectives and other support are contextually annotated.']
 g=['g-you','g-location-zai','g-svo','g-time-before-verb','g-reason-yinwei','g-possessive-de','g-shi']
 s={'introduction':intro('野餐有面包。另外，野餐有水。','补充第一项的相关信息。','另外 begins the new sentence to add another related point; each statement is complete.','There is bread for the picnic. In addition, there is water for the picnic.',notes,g)}
 text='图书馆周末开门，学生可以借书。另外，图书馆周六下午有活动，地点在二楼。老师给我们一张表，介绍这些安排。今天大家先一起了解。'
 TRANS='The library is open on weekends, and students may borrow books. In addition, the library has an activity on Saturday afternoon, located on the second floor. The teacher gives us a form introducing these arrangements. Today everyone will first learn about them together.'
 q=question('这两项安排是什么关系？','How are these two arrangements related?',[('第二项取消第一项。','The second cancels the first.'),('第二项是第一项的理由。','The second is the reason for the first.'),('第二项补充第一项。','The second adds to the first.')],'C','另外表示补充相关信息。','另外 presents the activity as additional relevant information alongside weekend opening and borrowing. It neither explains why the library opens nor replaces that arrangement.','另外，图书馆周六下午有活动，地点在二楼。')
 s.update(receptive(text,bi('图书馆的安排。','Library arrangements.'),q,notes,g))
 s['speaking']=speaking('房间有桌子。另外，房间有窗户。',bi('你介绍房间。','You are describing a room.'),bi('说两点。用另外补充相关信息。','Give two points. Use 另外 to add related information.'),bi('请开始介绍房间的桌子和窗户。','Begin by introducing the room’s desk and window.'),'The room has a desk. In addition, the room has a window.','房间有桌子。另外，窗户。','房间有桌子。另外，房间有窗户。',notes+['The correction practises the selected connector followed by a complete statement, rather than a detached noun fragment.'],g)
 s['writing']=writing('我推荐这个课，因为人数少。另外，时间合适。',bi('写两句。推荐一个课并给出理由。第二句用另外开头，补充相关信息。','Write two sentences. Recommend a course and give a reason for recommending it. Begin the second sentence with 另外 to add related information.'),bi('推荐课，给出理由，并补充相关信息。','Recommend a course, give a reason for that recommendation, and add related information.'),'I recommend this course because there are few people. In addition, the time is suitable.','The small class is explicitly the reason for recommending the course. The second complete statement adds a suitable time as another related point. Exactly two sentences.','A different course, reason or relevant additional point is acceptable if the two-sentence connector frame is retained.',notes,g,'[complete statement]。另外，[related complete statement]。')
 return finish(CUR,s)
vocab('''开头;kai1 tou2;begin a sentence''')
vocab('''和;he2;and''')
vocab("""变成;bian4 cheng2;turn into the resulting material or physical state
加热;jia1 re4;heating
过程;guo4 cheng2;process
中;zhong1;in, within
水蒸气;shui3 zheng1 qi4;water vapor
材料;cai2 liao4;material
变化;bian4 hua4;change
蜡;la4;wax
液体;ye4 ti3;liquid
实验;shi2 yan4;experiment
桌上;zhuo1 shang4;on the table
旁边;pang2 bian1;beside
图片;tu2 pian4;picture
文字;wen2 zi4;written text
然后;ran2 hou4;then
把;ba3;marks the following object of an action
放;fang4;put
一起;yi4 qi3;together
比较;bi3 jiao4;compare
结束;jie2 shu4;finish
每人;mei3 ren2;each person
自己的;zi4 ji3 de5;one's own
笔记;bi3 ji4;notes
哪种;na3 zhong3;which kind
旁;pang2;beside
成为;cheng2 wei2;become
涂;tu2;coat
覆盖;fu4 gai4;cover
巧克力;qiao3 ke4 li4;chocolate
厨房;chu2 fang2;kitchen
步骤;bu4 zhou4;step
冰;bing1;ice
果汁;guo3 zhi1;fruit juice
冷冻;leng3 dong4;freezing
温度;wen1 du4;temperature
很;hen3;quite
低;di1;low
不同;bu4 tong2;different
物理;wu4 li3;physical
状态;zhuang4 tai4;state
转化;zhuan3 hua4;transform
前;qian2;before
后;hou4;after
仍然;reng2 ran2;still
保持;bao3 chi2;retain
原样;yuan2 yang4;original form
表面;biao3 mian4;surface
遇到;yu4 dao4;encounter
另外;ling4 wai4;in addition, introducing a related complete statement""")
def e697():
 global CUR,TRANS;CUR='e000697'
 notes=['变成 bian4 cheng2 is the complete target. The material before it undergoes a literal change; the material/state noun directly after it names the result, not an affected object. Do not insert 是 before the result. Water 水 shui3, water vapor 水蒸气 shui3 zheng1 qi4, wax 蜡 la4, liquid 液体 ye4 ti3, chocolate 巧克力 qiao3 ke4 li4, juice 果汁 guo3 zhi1 and ice 冰 bing1 are explicitly scaffolded.','The introduction, speaking and writing supply named generic heating/freezing process contexts for bare affirmative transformation statements. No implicit 会 or 了, causative, negation, role change or abstract result. g-location-zai supplies 在 + process + 中; g-svo supplies look/discuss/write; g-you existence; g-possessive-de links process/notes to their referents; g-reason-yinwei introduces the cause of the stated transformation.']
 g=['g-location-zai','g-svo','g-you','g-possessive-de','g-reason-yinwei','g-time-before-verb','g-shi']
 s={'introduction':intro('在加热过程中，水变成水蒸气。','材料转化为不同的材料或物理状态。','变成 expresses a literal material or physical-state transformation: the subject changes into the result noun that follows.','During heating, water turns into water vapor.',notes,g)}
 text='今天老师介绍材料变化的实验。我们看桌上的蜡和液体。老师说：在这个过程中，蜡变成液体。旁边有图片和文字。大家一起讨论，然后每人写自己的笔记。'
 TRANS='Today the teacher introduces an experiment about material change. We look at the wax and liquid on the table. The teacher says: in this process, wax turns into liquid. Beside them are pictures and text. Everyone discusses together, and then each person writes their own notes.'
 q=question('老师介绍哪种变化？','Which change does the teacher describe?',[('蜡成为液体。','The wax becomes liquid.'),('液体在蜡的旁边。','The liquid is beside the wax.'),('液体覆盖蜡的表面。','Liquid covers the wax surface.')],'A','蜡变成液体表示蜡转化为液体。','Wax itself changes into the resulting liquid. It is not merely positioned beside liquid or coated by a separate liquid.','蜡变成液体。')
 s.update(receptive(text,bi('材料实验。','A materials experiment.'),q,notes,g))
 s['speaking']=speaking('在加热过程中，巧克力变成液体。',bi('你在厨房介绍一个加热步骤。','You are describing a heating step in a kitchen.'),bi('用变成说明巧克力的变化。','Use 变成 to describe chocolate’s transformation.'),bi('请开始介绍这个过程。','Begin by describing this process.'),'During heating, chocolate turns into liquid.','巧克力变成是液体。','巧克力变成液体。',notes,g)
 s['writing']=writing('在冷冻实验中，果汁变成冰。因为温度很低。',bi('写两句。介绍冷冻实验，用变成说明果汁的变化，并给出变化的理由。','Write two sentences. Introduce a freezing experiment, use 变成 to describe the juice’s transformation, and give a reason for that transformation.'),bi('说明果汁的变化，并给出变化的理由。','Describe the juice’s transformation and give its cause.'),'In the freezing experiment, juice turns into ice. Because the temperature is very low.','The first sentence states a literal change of physical state in a generic freezing experiment. The second supplies low temperature as the cause of that change, rather than a reason for recommending or choosing an experiment. Exactly two sentences.','A different clear cause for this physical change is acceptable.',notes,g,'[material undergoing change] + 变成 + [result material/state noun]')
 return finish(CUR,s)
vocab('''或;huo4;or
转化为;zhuan3 hua4 wei2;transform into''')
vocab('''在加热过程中;zai4 jia1 re4 guo4 cheng2 zhong1;during the heating process
在这个过程中;zai4 zhe4 ge5 guo4 cheng2 zhong1;in this process
在冷冻实验中;zai4 leng3 dong4 shi2 yan4 zhong1;in the freezing experiment''')
vocab("""印度;Yin4 du4;India, the country
妈妈;ma1 ma5;mother
小周;Xiao3 Zhou1;Xiaozhou, a person's name
小李;Xiao3 Li3;Xiaoli, a person's name
北京;Bei3 jing1;Beijing, a city
同事;tong2 shi4;colleague
上午;shang4 wu3;morning
工作;gong1 zuo4;work
地点;di4 dian3;location
电话;dian4 hua4;telephone call
下午;xia4 wu3;afternoon
计划;ji4 hua4;plan
各自;ge4 zi4;each, individually
准备;zhun3 bei4;prepare
明天;ming2 tian1;tomorrow
见面;jian4 mian4;meet
所在;suo3 zai4;be located in
地方;di4 fang5;place
属于;shu3 yu2;belong to
类;lei4;category
国家;guo2 jia1;country
一座;yi1 zuo4;one, for a city
城市;cheng2 shi4;city
一所;yi1 suo3;one, for a school
学校;xue2 xiao4;school
国名;guo2 ming2;country name
而不是;er2 bu2 shi4;rather than
象棋;xiang4 qi2;Chinese chess
队;dui4;team
队友;dui4 you3;teammate
小文;Xiao3 Wen2;Xiaowen, a person's name
位置;wei4 zhi4;location
现在;xian4 zai4;now
生日;sheng1 ri4;birthday
聚会;ju4 hui4;party
视频;shi4 pin2;video
通话;tong1 hua4;call
朋友;peng2 you3;friend
作为;zuo4 wei2;serve as
推荐;tui1 jian4;recommend
理由;li3 you2;reason
这个位置;zhe4 ge5 wei4 zhi4;this location
语言;yu3 yan2;language
人;ren2;person
所在的地方;suo3 zai4 de5 di4 fang5;the place where someone is located""")
def e696():
 global CUR,TRANS;CUR='e000696'
 notes=['印度 Yin4 du4 is the whole country name India, mapped as one target. Both syllables are fourth tone. This module uses person + 在 + 印度 for present location only, not nationality, origin, destination, country modifiers or language.','g-location-zai: named person/pronoun + 在 zai4 + place directly states location; do not insert 是 before 在. Person support: 妈妈 mother, 小周 Xiaozhou, 小李 Xiaoli, 小文 Xiaowen, 小安 Xiao’an; 我 I, 我们 we, 你 you. 北京 Bei3 jing1 is Beijing, a city. All names and location words are explicitly annotated.','g-time-before-verb places 今天/明天/上午/下午 before predicates; g-svo supports introducing/discussing/preparing; g-possessive-de marks related information; g-reason-yinwei gives a reason for recommending a call. The question asks country versus city versus school; it requires the country meaning and does not echo 印度 into the correct choice.']
 g=['g-location-zai','g-time-before-verb','g-svo','g-possessive-de','g-reason-yinwei','g-shi','g-you']
 s={'introduction':intro('妈妈在印度。','人所在的地方是印度这个国家。','印度 is India, the country. In person + 在 + 印度, 在 states where the person is located. It does not state nationality or origin.','Mother is in India.',notes,g)}
 text='今天上午，同事介绍各自的工作地点。小周在印度，小李在北京。下午我们用电话讨论计划，大家先准备资料。明天大家一起填写一张表，记录这些信息。'
 TRANS='This morning colleagues introduce their respective work locations. Xiaozhou is in India, and Xiaoli is in Beijing. This afternoon we discuss plans by telephone; everyone first prepares information. Tomorrow everyone fills in a form together to record this information.'
 q=question('小周所在的地方属于哪类？','What kind of place is Xiaozhou located in?',[('一所学校','A school'),('一座城市','A city'),('一个国家','A country')],'C','印度是国名，而不是城市或学校。','印度 names the country India. The phrase locates Xiaozhou in a country; it does not name a city or school.','小周在印度')
 s.update(receptive(text,bi('同事的工作地点。','Colleagues’ work locations.'),q,notes,g))
 s['speaking']=speaking('小文在印度。',bi('象棋队讨论队友小文的位置。','A Chinese chess team is discussing teammate Xiaowen’s location.'),bi('用在和印度说明小文的位置。','Use 在 and 印度 to state Xiaowen’s location.'),bi('请开始介绍小文现在的位置。','Begin by introducing Xiaowen’s current location.'),'Xiaowen is in India.','小文是在印度。','小文在印度。',notes+['The correction practises a neutral simple locative statement. 是在 can be valid in marked emphatic contexts; this example is outside that task form, not universally ungrammatical.'],g)
 s['writing']=writing('我推荐视频通话，因为小安在印度。我们在北京。',bi('生日聚会：写两句。用印度和在说明朋友小安的位置，并用这个位置作为推荐视频通话的理由。','Birthday party: write two sentences. Use 印度 and 在 to state your friend Xiao’an’s location, and use that location as your reason for recommending a video call.'),bi('说明小安的位置，并用这个位置作为推荐的理由。','State Xiao’an’s location and use it as the reason for the recommendation.'),'I recommend a video call because Xiao’an is in India. We are in Beijing.','The because-clause gives Xiao’an’s location in India as the reason for recommending a video call; the second sentence gives the group’s Beijing location. Exactly two sentences.','A different second sentence is acceptable if the location remains the explicit reason for the call recommendation.',notes,g,'[person] + 在 + 印度')
 return finish(CUR,s)
if __name__=='__main__':e696()
