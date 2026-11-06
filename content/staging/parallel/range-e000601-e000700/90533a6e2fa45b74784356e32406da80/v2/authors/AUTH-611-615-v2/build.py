import sys,json,copy,hashlib
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41')
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter,field_coverage
P=starter.read(ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/packets/AUTH-611-615-v2.json')
OUT=ROOT/P['owned_path']
# Every entry below is an author-chosen contextual word/chunk, not a dictionary lookup.
M={}
def words(s):
 for line in s.strip().splitlines():
  z,p,g=line.split('~');M[z]=(p,g)
words('''我~wo3~I
你~ni3~you
他~ta1~he
她~ta1~she
我们~wo3 men5~we
的~de5~modifier marker
生~sheng1~raw; uncooked
水~shui3~water
最高~zui4 gao1~tallest within the stated set
执行~zhi2 xing2~carry out; put into action
机关~ji1 guan1~administrative agency
吃~chi1~eat
喝~he1~drink
是~shi4~is
不~bu4~not
因为~yin1 wei4~because
在~zai4~at; in (location)
有~you3~have; there are
没有~mei2 you3~do not have
这~zhe4~this
这个~zhe4 ge5~this
这些~zhe4 xie1~these
那~na4~that
哪个~na3 ge5~which
什么~shen2 me5~what
怎样~zen3 yang4~how
今天~jin1 tian1~today
明天~ming2 tian1~tomorrow
现在~xian4 zai4~now
晚上~wan3 shang5~evening
早上~zao3 shang5~morning
中午~zhong1 wu3~noon
请~qing3~please
说~shuo1~say
写~xie3~write
回答~hui2 da2~answer
问题~wen4 ti2~question
听~ting1~listen to
录音~lu4 yin1~recording
读~du2~read
短文~duan3 wen2~short passage
用~yong4~use
说明~shuo1 ming2~explain
原因~yuan2 yin1~reason
朋友~peng2 you5~friend
家~jia1~home
学校~xue2 xiao4~school
餐厅~can1 ting1~restaurant
厨房~chu2 fang2~kitchen
胡萝卜~hu2 luo2 bo5~carrots
土豆~tu3 dou4~potatoes
番茄~fan1 qie2~tomatoes
黄瓜~huang2 gua1~cucumbers
熟~shu2~cooked
新鲜~xin1 xian1~fresh
坏~huai4~spoiled
菜~cai4~dish
做~zuo4~make
准备~zhun3 bei4~prepare
午饭~wu3 fan4~lunch
晚饭~wan3 fan4~dinner
沙拉~sha1 la1~salad
喜欢~xi3 huan5~like
想~xiang3~want to
买~mai3~buy
给~gei3~for
桌上~zhuo1 shang5~on the table
盘子~pan2 zi5~plate
两个~liang3 ge5~two
一样~yi2 yang4~the same
不同~bu4 tong2~different
状态~zhuang4 tai4~state; condition
食物~shi2 wu4~food
还没有~hai2 mei2 you3~have not yet
做熟~zuo4 shu2~cook through
水果~shui3 guo3~fruit
茶~cha2~tea
咖啡~ka1 fei1~coffee
牛奶~niu2 nai3~milk
饮料~yin3 liao4~drink; beverage
液体~ye4 ti3~liquid
运动~yun4 dong4~exercise
以后~yi3 hou4~after
口渴~kou3 ke3~thirsty
休息~xiu1 xi5~rest
商店~shang1 dian4~shop
电影院~dian4 ying3 yuan4~cinema
医院~yi1 yuan4~hospital
等~deng3~wait for
妈妈~ma1 ma5~mum
爸爸~ba4 ba5~dad
小林~xiao3 lin2~Xiaolin
小王~xiao3 wang2~Xiaowang
小李~xiao3 li3~Xiaoli
老师~lao3 shi1~teacher
同学~tong2 xue2~classmate
一起~yi4 qi3~together
上午~shang4 wu3~morning
下午~xia4 wu3~afternoon
也~ye3~also
都~dou1~all
只~zhi3~only
很~hen3~very
好~hao3~good
带~dai4~bring
去~qu4~go to
来~lai2~come
看~kan4~look at; see
看见~kan4 jian4~see
了解~liao3 jie3~learn about
选择~xuan3 ze2~choose
两句~liang3 ju4~two sentences
一句~yi2 ju4~one sentence
意思~yi4 si5~meaning
表示~biao3 shi4~express; indicate
这里~zhe4 li3~here
饮用~yin3 yong4~drink (a liquid)
食堂~shi2 tang2~dining hall
客人~ke4 ren2~guest
服务员~fu2 wu4 yuan2~server
菜单~cai4 dan1~menu
点~dian3~order (food or drink)
杯子~bei1 zi5~cup
手里~shou3 li3~in one's hand
门口~men2 kou3~entrance
先~xian1~first
再~zai4~then
学校门口~xue2 xiao4 men2 kou3~school entrance
等车~deng3 che1~wait for transport
下课~xia4 ke4~finish class
以后~yi3 hou4~after
旁边~pang2 bian1~beside
坐~zuo4~sit
放~fang4~put; place
多~duo1~a lot
一点~yi4 dian3~a little
没有味道~mei2 you3 wei4 dao5~has no flavour
甜~tian2~sweet
工作~gong1 zuo4~work
计划~ji4 hua4~plan
小组~xiao3 zu3~team
讨论~tao3 lun4~discuss
制定~zhi4 ding4~draw up
已经~yi3 jing1~already
确定~que4 ding4~decide; settle
清洁~qing1 jie2~cleaning
图书馆~tu2 shu1 guan3~library
活动~huo2 dong4~activity
报告~bao4 gao4~report
会议~hui4 yi4~meeting
开始~kai1 shi3~begin
时间~shi2 jian1~time
到了~dao4 le5~has arrived
完成~wan2 cheng2~finish
成功~cheng2 gong1~succeed
班级~ban1 ji2~class
公园~gong1 yuan2~park
志愿者~zhi4 yuan4 zhe3~volunteer
周末~zhou1 mo4~weekend
检查~jian3 cha2~inspection; check
设备~she4 bei4~equipment
安排~an1 pai2~arrangement
安全~an1 quan2~safety
旅行~lv3 xing2~trip
建筑~jian4 zhu4~building
大楼~da4 lou2~building
楼~lou2~building
三座~san1 zuo4~three (buildings)
这三座楼~zhe4 san1 zuo4 lou2~these three buildings
红楼~hong2 lou2~red building
白楼~bai2 lou2~white building
蓝楼~lan2 lou2~blue building
高度~gao1 du4~height
范围~fan4 wei2~scope
比较~bi3 jiao4~compare
高~gao1~tall
更高~geng4 gao1~taller
另外~ling4 wai4~the other
两座~liang3 zuo4~two (buildings)
其中~qi2 zhong1~among them
城市~cheng2 shi4~city
照片~zhao4 pian4~photo
画~hua4~draw
地图~di4 tu2~map
酒店~jiu3 dian4~hotel
附近~fu4 jin4~nearby
办公楼~ban4 gong1 lou2~office building
住宅楼~zhu4 zhai2 lou2~residential building
教学楼~jiao4 xue2 lou2~teaching building
不低于~bu4 di1 yu2~is no lower than
任何~ren4 he2~any
一座~yi2 zuo4~one (building)
只是~zhi3 shi4~merely
一座楼~yi2 zuo4 lou2~one building
工作人员~gong1 zuo4 ren2 yuan2~staff member
公共事务~gong1 gong4 shi4 wu4~public affairs
办事~ban4 shi4~handle official business
职业~zhi2 ye4~occupation
地点~di4 dian3~place
单位~dan1 wei4~employing organization
房间~fang2 jian1~room
办公~ban4 gong1~do office work
机器~ji1 qi4~machine
组织~zu3 zhi1~organization
行政~xing2 zheng4~administrative
政府~zheng4 fu3~government
介绍~jie4 shao4~introduce
实习~shi2 xi2~internship
表格~biao3 ge2~form
填写~tian2 xie3~fill in
申请~shen1 qing3~application
部门~bu4 men2~department
参观~can1 guan1~visit
邻居~lin2 ju1~neighbour
退休~tui4 xiu1~retire
市民~shi4 min2~resident
信息~xin4 xi1~information
咨询~zi1 xun2~consultation
负责~fu4 ze2~be responsible for
登记~deng1 ji4~registration
接待~jie1 dai4~receive; reception
求职~qiu2 zhi2~job seeking
帮助~bang1 zhu4~help
需要~xu1 yao4~need
学习~xue2 xi2~learn
中文~zhong1 wen2~Chinese
后~hou4~after
前~qian2~before
内容~nei4 rong2~content
同一个~tong2 yi1 ge5~the same
相同~xiang1 tong2~same
任务~ren4 wu4~task''')
words('''一个~yi2 ge5~one
大家~da4 jia1~everyone
为什么~wei4 shen2 me5~why
书~shu1~book
两个人~liang3 ge5 ren2~two people
车~che1~transport
了~le5~change-of-state marker''')
words('''里~li3~inside
例句~li4 ju4~example sentence
两句~liang3 ju4~two sentences
生黄瓜~sheng1 huang2 gua1~raw cucumber (missing 的 in the selected construction)''')
words('问~wen4~ask')
words('''和~he2~and; with (coordination or conversation partner)
对待~dui4 dai4~relate to; treat
按~an4~according to
中~zhong1~among; within
范围内~fan4 wei2 nei4~within the scope
第一~di4 yi1~first; top rank
低于~di1 yu2~be lower than
高于~gao1 yu2~exceed in height
指~zhi3~refer to
所属~suo3 shu3~belong to
使用~shi3 yong4~use
操作~cao1 zuo4~operate
或~huo4~or
知道~zhi1 dao4~know
哪里~na3 li3~where
们~men5~plural marker
和朋友~he2 peng2 you5~with a friend''')
words('''上~shang4~at (a meeting); on
谈~tan2~talk about
内~nei4~within''')
TARGET={'e000611':'执行','e000612':'最高','e000613':'机关','e000614':'水','e000615':'生'}
def seg(s,e):
 out=[];i=0
 while i<len(s):
  if s[i].isspace(): i+=1;continue
  if not s[i].isalnum():out.append(dict(surface=s[i],entry_id=None,gloss=None,pinyin=None));i+=1;continue
  matches=[z for z in M if s.startswith(z,i)]
  if not matches:raise ValueError('Missing authored chunk: '+s[i:]+' in '+s)
  z=max(matches,key=len);py,g=M[z];out.append(dict(surface=z,entry_id=e if z==TARGET[e] else None,gloss=g,pinyin=py));i+=len(z)
 return out
def py(s,e):return ' '.join(t['pinyin'] or t['surface'] for t in seg(s,e))
def bi(z,en):return {'zh':z,'en':en}
def record(text,instr,payload,e,grammar):
 x=dict(text=text,instructions=instr,payload=payload,grammar_prerequisites=grammar)
 x['segments']=seg(text,e);x['field_segments']=[dict(path=p,segments=seg(z,e)) for p,z in field_coverage.discover_fields(x)]
 return x

def pack(e,d):
 grammar=d.get('grammar',['g-aspect-le','g-svo','g-possessive-de','g-shi','g-you','g-location-zai','g-negation-bu','g-negation-mei','g-time-before-verb','g-reason-yinwei','g-question-word'])
 q=dict(id='q1',prompt=bi(*d['question']),options=[dict(id=k,text=bi(*v)) for k,v in zip('ABC',d['options'])],answer=d['answer'],explanation=bi(*d['explanation']),evidence_quote=d['evidence'],target_dependent=True)
 receptive=dict(scenario=bi(*d.get('receptive_scenario',('学校的活动。','An activity at school.'))),pinyin=py(d['passage'],e),translation_en=d['translation'],questions=[q])
 result={}
 for kind in ('listening','reading'):
  payload=copy.deepcopy(receptive)
  if kind=='listening':payload.update(speakers=[dict(id='n',role='narrator')],turns=[dict(speaker='n',text=d['passage'])],delivery_notes='Read clearly and neutrally.',pronunciation_notes='Use the contextual numbered readings supplied.')
  result[kind]=record(d['passage'],P['receptive_directions'][kind],payload,e,grammar)
 intro=d['intro'];itext=intro[0]
 result['introduction']=record(itext,bi('读例句，了解意思。','Read the example and learn the meaning.'),dict(explanation_en=d['meaning_en'],meaning_zh=d['meaning_zh'],example=dict(zh=itext,pinyin=py(itext,e),en=intro[1]),usage_notes=d['notes'],pronunciation_notes='Target source reading: '+M[TARGET[e]][0]),e,grammar)
 sp=d['speaking'];stext=sp['example'][0]
 result['speaking']=record(stext,bi('请回答。','Respond aloud.'),dict(scenario=bi(*sp['scenario']),goal=bi(*sp['goal']),opening=bi(*sp['opening']),example_response=dict(zh=stext,pinyin=py(stext,e),en=sp['example'][1]),reference_visibility='post_submission_only',completion_protocol='rehearsal_only',common_mistakes=[dict(mistake=sp['mistake'][0],correction=sp['mistake'][1])]),e,grammar)
 wr=d['writing'];wtext=wr['reference']
 result['writing']=record(wtext,bi('请写两句，说明原因。','Write two sentences and give a reason.'),dict(task=bi(*wr['task']),target_construction=d['construction'],expectations=bi('说明原因。','Give a reason as well as the requested target statement.'),content_guidance={'0':'Missing required reason, off-task, or no requested information.','1':'Relevant statement with a thin or unclear stated reason.','2':'Requested information and a clear reason tied to this situation.'},usage_guidance={'0':'Target absent or used in the wrong sense.','1':'Target sense recognizable but construction needs repair.','2':'Target meaning and selected construction used accurately.'},reference_response=wtext,reference_explanation=wr['explanation'],acceptable_variation=wr.get('variation',['Other relevant reasons and natural wording are acceptable within the selected construction.']),common_failures=['Omitting the reason scores content 0.','A thin reason scores content at most 1.',*wr.get('failures',[])],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'),e,grammar)
 return result
DATA={}
DATA['e000615']=dict(
passage='今天学校食堂准备午饭。小林看桌上的土豆，老师说：“这是生的土豆。”旁边有两个盘子，一个给老师，一个给同学。大家先看菜单，再做午饭。',
translation='Today the school dining hall is preparing lunch. Xiaolin looks at the potatoes on the table, and the teacher says, “These are raw potatoes.” There are two plates beside them, one for the teacher and one for a classmate. Everyone first looks at the menu, then makes lunch.',
question=('老师说的土豆是什么状态？','What preparation state are the potatoes the teacher mentions in?'),
options=[('土豆已经做熟。','The potatoes have been cooked.'),('土豆还没有做熟。','The potatoes have not been cooked yet.'),('土豆已经坏。','The potatoes have spoiled.')],answer='B',
explanation=('生表示食物还没有做熟。','生 describes the food as uncooked. It does not say it is spoiled.'),evidence='这是生的土豆。',
meaning_en='生 sheng1 means raw or uncooked here. Use 生 + 的 + a food noun; it describes cookedness, not freshness or safety.',meaning_zh='生表示食物还没有做熟。',construction='生 + 的 + food noun',
notes=['Use the modifier 生的 before a food noun, with 生 annotated separately.','Rawness does not establish freshness, spoilage, safety, or whether a food should be eaten.'],
intro=('小王给家里的客人准备生的胡萝卜。','Xiaowang prepares raw carrots for guests at home.'),
speaking=dict(scenario=('你在餐厅点沙拉，喜欢生的黄瓜。','You are ordering salad at a restaurant and prefer raw cucumber.'),goal=('说你想吃什么。','Say what you want to eat, using 生的 before the food.'),opening=('你想吃什么沙拉？','What salad would you like to eat?'),example=('我想吃生的黄瓜。','I would like to eat raw cucumber.'),mistake=('我想吃生黄瓜。','我想吃生的黄瓜。')),
writing=dict(task=('你在学校厨房准备晚饭。土豆还没有做熟。写土豆的状态，说明你为什么先做土豆。','You are preparing dinner in the school kitchen. The potatoes have not been cooked. State their condition using 生的 + food noun and explain why you will prepare the potatoes first.'),reference='这是生的土豆。我先做土豆，因为同学想吃熟的土豆。',explanation='The first sentence uses 生的 + 土豆. The second gives a situation-specific reason: classmates want cooked potatoes. The recommendation comes from their preference, not from 生 alone.'))
DATA['e000614']=dict(receptive_scenario=('学校门口等车。','Waiting for transport at the school entrance.'),
passage='小林今天下午在学校门口等车。下课以后，他先喝水，再看书。他的朋友坐在旁边，手里有茶。两个人都不想去商店，因为车现在来了。',
translation='Xiaolin waits for transport at the school entrance this afternoon. After class he first drinks water, then reads. His friend sits beside him, holding tea. Neither wants to go to the shop, because their transport has now arrived.',
question=('小林下课以后先喝什么饮料？','What drink does Xiaolin have first after class?'),options=[('茶，不是水。','Tea rather than water.'),('咖啡，不是水。','Coffee rather than water.'),('水，不是茶。','Water rather than tea.')],answer='C',
explanation=('小林喝水，不是茶。','水 names water as Xiaolin’s drink; the tea belongs to his friend.'),evidence='他先喝水，再看书。',
meaning_en='水 shui3 means water as a liquid for drinking here. It is the bare object of 喝. It does not itself state temperature, source, or health effects.',meaning_zh='水是这里饮用的液体。',construction='subject + 喝 + 水 (bare mass-noun object)',notes=['Use 水 directly after 喝 in this objective.','The selected noun does not count servings or state temperature or health properties.'],
intro=('小李早上在家喝水。','Xiaoli drinks water at home in the morning.'),
speaking=dict(scenario=('你在餐厅，服务员问你想喝什么。','You are at a restaurant and the server asks what you would like to drink.'),goal=('说你想喝水。','Say that you want to drink water.'),opening=('你想喝什么？','What would you like to drink?'),example=('我想喝水。','I would like to drink water.'),mistake=('我想吃水。','我想喝水。')),
writing=dict(task=('你运动以后口渴。写你喝什么，说明原因。用喝水。','You are thirsty after exercise. State that you drink water and give the reason, using 喝水.'),reference='我运动以后喝水。因为我口渴。',explanation='The response uses 喝 with 水 as its bare object and gives thirst after exercise as an explicit reason. No health effect is claimed.'))

def build_one(e):
 row=next(i for i in P['items'] if i['entry_id']==e)
 path=ROOT/row['semantic_output']
 if path.exists():raise RuntimeError('Sealed output exists; refusing rewrite: '+str(path))
 semantic=pack(e,DATA[e]);starter.assemble(row['objective'],row['job'],semantic);starter.save(path,semantic)
 # Re-read actual saved bytes: canonical sorted-key serialization affects field discovery order.
 saved=starter.read(path);bundle=starter.assemble(row['objective'],row['job'],saved)
 assert not starter.validate_bundle(bundle)
 print(e,starter.file_hash(path),'Han',bundle['assets'][0]['difficulty']['han_characters'],flush=True)
 return dict(entry_id=e,path=str(path.relative_to(ROOT)),sha256=starter.file_hash(path),mechanical_check='starter.read(saved file) -> starter.assemble -> starter.validate_bundle; passed',records=5,sealed=True)
DATA['e000611']=dict(
receptive_scenario=('小组的计划报告。','A team’s plan report.'),
passage='今天上午，小组有一个已经确定的清洁计划。小王在会议上说：“我们今天执行这个计划。”老师听报告，同学看时间安排。会议以后，大家一起吃午饭。',
translation='This morning the team has a cleaning plan that has already been settled. At the meeting Xiaowang says, “Today we will carry out this plan.” The teacher listens to the report, and classmates look at the timetable. After the meeting everyone eats lunch together.',
question=('小组今天怎样对待这个计划？','How will the team relate to this plan today?'),
options=[('小组讨论这个计划。','The team discusses this plan.'),('小组制定这个计划。','The team draws up this plan.'),('小组按这个计划做。','The team puts this plan into action.')],answer='C',
explanation=('执行表示按计划做。','执行 means putting the established plan into action. It does not by itself say that the plan has been completed successfully.'),evidence='我们今天执行这个计划。',
meaning_en='执行 zhi2 xing2 means to carry out an existing plan, putting that plan into action. It does not entail successful completion.',meaning_zh='执行表示按已经确定的计划做。',construction='subject + 执行 + explicit established plan object',
notes=['Use 执行 transitively with an explicit plan object.','Creating, merely discussing, and successfully completing a plan are different claims.'],
intro=('老师执行已经确定的设备检查计划。','The teacher carries out the established equipment-inspection plan.'),
speaking=dict(scenario=('你是公园清洁活动的志愿者。小组已经确定计划，时间到了。','You volunteer for a park cleanup. The team has settled its plan and the scheduled time has arrived.'),goal=('说小组现在执行这个计划。','Say that the team will now carry out this plan.'),opening=('时间到了，小组现在做什么？','It is time. What will the team do now?'),example=('我们现在执行这个计划。','We will now carry out this plan.'),mistake=('我们现在执行。','我们现在执行这个计划。')),
writing=dict(task=('你和朋友有已经确定的旅行计划。朋友想知道你们明天做什么。写你们执行计划，说明原因。','You and a friend have an established travel plan. Your friend wants to know what you will do tomorrow. Write that you will carry out the plan and explain why.'),reference='我们明天执行旅行计划。因为明天有时间。',explanation='The plan is established by the prompt. The response makes it the explicit object of 执行 and gives available time as a reason; it makes no success or completion claim.'))
DATA['e000612']=dict(
receptive_scenario=('同学看学校的楼。','Classmates look at school buildings.'),
passage='今天小林和同学看学校的三座楼：红楼、白楼和蓝楼。老师说：“在这三座楼中，红楼最高。”小林准备画学校的地图，先看照片，再问老师下午的活动安排。',
translation='Today Xiaolin and classmates look at three school buildings: the red, white and blue buildings. The teacher says, “Of these three buildings, the red building is tallest.” Xiaolin is preparing to draw a school map, first looking at photos and then asking the teacher about the afternoon activity arrangements.',
question=('在这三座楼中，红楼的高度怎样？','How does the red building’s height relate to these three buildings?'),
options=[('红楼的高度不低于另外两座。','The red building is no lower than either of the other two.'),('红楼的高度低于另外两座。','The red building is lower than both of the other two.'),('红楼的高度只高于白楼。','The red building exceeds only the white building in height.')],answer='A',
explanation=('最高表示在这个范围内高度第一。','最高 places the red building at the maximum height within these three buildings. It does not establish a world record or rule out a tie.'),evidence='在这三座楼中，红楼最高。',
meaning_en='最高 zui4 gao1 means tallest within an explicitly stated comparison set of buildings. It does not itself exclude a tie.',meaning_zh='最高表示在这个范围内高度第一。',construction='explicit set of buildings; building subject + 最高',
notes=['Compare physical vertical height of buildings within the stated set.','Do not add 很 before 最高 in this pattern. No claim beyond the named set or of unique maximum is licensed.'],
intro=('在家附近的三座住宅楼中，白楼最高。','Of the three residential buildings near home, the white building is tallest.'),
speaking=dict(scenario=('你参观城市的三座酒店：红楼、白楼和蓝楼。蓝楼的高度不低于另外两座。','You visit three city hotels: the red, white and blue buildings. The blue building is no lower than the other two.'),goal=('比较这三座酒店，说蓝楼最高。','Compare these three hotels and say that the blue building is tallest.'),opening=('这三座酒店，哪个楼最高？','Which of these three hotel buildings is tallest?'),example=('这三座酒店，蓝楼最高。','Of these three hotels, the blue building is tallest.'),mistake=('这三座酒店，蓝楼很最高。','这三座酒店，蓝楼最高。')),
writing=dict(task=('你给朋友写会议地点。三座办公楼中，红楼的高度不低于另外两座。写红楼最高，说明你为什么选择红楼。','Write a meeting-location note to a friend. Of three office buildings, the red building is no lower than the other two. State that the red building is tallest within the set and give a reason for choosing it as the meeting place.'),reference='这三座办公楼，红楼最高。我选择红楼，因为朋友在红楼工作。',explanation='The first sentence explicitly limits the comparison to three office buildings. The second gives a friend’s workplace as the reason for choosing this meeting location. The comparison does not imply a unique maximum.'))
DATA['e000613']=dict(
receptive_scenario=('家里谈政府工作。','A family conversation about government work.'),
passage='晚上，小林和爸爸在家谈政府工作。爸爸说：“我在机关工作。”小林想了解爸爸的工作，准备明天下课以后再问。妈妈坐在旁边看书，桌上有茶和水果。',
translation='In the evening Xiaolin and his dad talk about government work at home. Dad says, “I work in an administrative agency.” Xiaolin wants to learn about his dad’s work and plans to ask again after class tomorrow. Mum sits beside them reading, and there are tea and fruit on the table.',
question=('爸爸说的机关指什么？','What does 机关 refer to in Dad’s statement?'),
options=[('爸爸使用的办公房间。','The physical office room Dad uses.'),('爸爸所属的行政工作单位。','The administrative organization Dad works for.'),('爸爸操作的工作设备。','The work equipment Dad operates.')],answer='B',
explanation=('这里的机关是行政组织，不是房间或设备。','In this work context, 机关 denotes an administrative body, rather than a physical room or equipment.'),evidence='我在机关工作。',
meaning_en='机关 ji1 guan1 here means an administrative agency or body in a government-work context. In 在机关工作 it identifies the organizational workplace.',meaning_zh='机关是行政组织，不是办公房间。',construction='subject + 在 + 机关 + 工作',
notes=['Use locative 在, not a progressive reading.','The selected referent is an administrative organization in government work, not an office room, equipment or every private business.'],
intro=('小李的妈妈在机关工作，负责公共事务。','Xiaoli’s mother works in an administrative agency and is responsible for public affairs.'),
speaking=dict(scenario=('你申请政府工作实习。朋友问你想在哪里工作。','You are applying for an internship in government work. A friend asks where you would like to work.'),goal=('说你想在机关工作。','Say that you want to work in an administrative agency.'),opening=('你想在哪里工作？','Where would you like to work?'),example=('我想在机关工作。','I would like to work in an administrative agency.'),mistake=('我想在机关。','我想在机关工作。')),
writing=dict(task=('你介绍退休前负责公共事务的邻居。写他退休前在机关工作，说明你为什么想了解他的工作。','Introduce a neighbour who handled public affairs before retirement. State that he worked in an administrative agency before retiring and explain why you want to learn about his work.'),reference='他退休前在机关工作。我想了解他的工作，因为我想学习公共事务。',explanation='The response keeps the organizational workplace in 在机关工作, explicitly marks the time before retirement, and gives interest in public affairs as a reason.'))
if __name__=='__main__':
 for e in sys.argv[1:]:build_one(e)
