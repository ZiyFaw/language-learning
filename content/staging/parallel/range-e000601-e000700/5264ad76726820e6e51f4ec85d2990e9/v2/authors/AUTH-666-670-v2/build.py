import json,sys,re,copy,hashlib
from pathlib import Path
ROOT=Path('/workspace/language-learning'); sys.path.insert(0,str(ROOT/'content/production/starter')); import starter
sys.path.insert(0,str(ROOT/'content/tools')); import field_coverage
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2'
PACK=json.loads((BASE/'packets/AUTH-666-670-v2.json').read_text()); OUT=BASE/'authors/AUTH-666-670-v2'
D={}
def vocab(rows):
 for line in rows.strip().splitlines():
  z,p,e=line.split('|'); D[z]=(p,e)
vocab('''读|du2|read
例子|li4 zi5|example
学习|xue2 xi2|learn
这个|zhe4 ge5|this
词|ci2|word
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
问题|wen4 ti2|question
短文|duan3 wen2|short passage
说出|shuo1 chu1|say aloud
句子|ju4 zi5|sentence
写出|xie3 chu1|write
并|bing4|and
说明|shuo1 ming2|explain
理由|li3 you2|reason
用|yong4|use
和|he2|and
有|you3|there is / there are
的|de5|modifier marker
因为|yin1 wei4|because
我|wo3|I
你|ni3|you
是|shi4|is
不|bu4|not
在|zai4|at
这块|zhe4 kuai4|this plot of
一块|yi1 kuai4|a plot of
土地|tu3 di4|plot of land
用来|yong4 lai2|be used for
种菜|zhong4 cai4|growing vegetables
爷爷|ye2 ye5|grandfather
家后面|jia1 hou4 mian4|behind the home
可种菜|ke3 zhong4 cai4|suitable for growing vegetables
一处地面|yi1 chu4 di4 mian4|an area of ground
不是|bu2 shi4|is not
泥土材料|ni2 tu3 cai2 liao4|soil as material
或|huo4|or
所有权|suo3 you3 quan2|ownership right
今天上午|jin1 tian1 shang4 wu3|this morning
大家|da4 jia1|everyone
来|lai2|come
学校|xue2 xiao4|school
参观|can1 guan1|visit
老师|lao3 shi1|teacher
说|shuo1|say
学生|xue2 sheng1|students
明天|ming2 tian1|tomorrow
还|hai2|also
要|yao4|will
到|dao4|go to
这里|zhe4 li3|here
门口|men2 kou3|entrance
两张|liang3 zhang1|two (flat objects)
桌子|zhuo1 zi5|tables
桌上|zhuo1 shang4|on the table
纸|zhi3|paper
笔|bi3|pens
活动|huo2 dong4|activity
下午|xia4 wu3|afternoon
三点|san1 dian3|three o'clock
结束|jie2 shu4|end
学校参观|xue2 xiao4 can1 guan1|school visit
这里指什么|zhe4 li3 zhi3 shen2 me5|what does it refer to here
栽种|zai1 zhong4|planting
者|zhe3|person who
对|dui4|with respect to
地面|di4 mian4|ground
实物|shi2 wu4|physical thing
指|zhi3|refers to
家庭|jia1 ting2|family
花园|hua1 yuan2|garden
种植区|zhong4 zhi2 qu1|planting area
给|gei3|to
朋友|peng2 you5|friend
介绍|jie4 shao4|introduce
一处|yi1 chu4|an area of
能|neng2|can
表示|biao3 shi4|express
一个|yi1 ge4|one
地方|di4 fang5|place
请|qing3|please
介绍一下|jie4 shao4 yi1 xia4|briefly introduce
你家的|ni3 jia1 de5|your family's
帮|bang1|help
社区|she4 qu1|community
选|xuan3|choose
菜园|cai4 yuan2|vegetable garden
靠近|kao4 jin4|near
水龙头|shui3 long2 tou2|water tap
建议|jian4 yi4|recommend
选择|xuan3 ze2|choose
它|ta1|it
写|xie3|write
把|ba3|object disposal marker
作为|zuo4 wei2|as
选择的理由|xuan3 ze2 de5 li3 you2|reason for the choice
很近|hen3 jin4|very near
这|zhe4|this
块|kuai4|classifier for a plot''')
def bi(z,e): return {'zh':z,'en':e}
def seg(text,eid):
 target=next(x['objective'] for x in PACK['items'] if x['entry_id']==eid)
 ztarget={'e000666':'同样','e000667':'土地','e000668':'实施','e000669':'手','e000670':'旅游'}[eid]
 ans=[]; i=0
 while i<len(text):
  if text[i].isspace(): i+=1;continue
  if not text[i].isalnum(): ans.append(dict(surface=text[i],entry_id=None,gloss=None,pinyin=None));i+=1;continue
  candidates=[z for z in D if text.startswith(z,i)]
  if not candidates: raise ValueError(f'MISSING {eid}: {text[i:]} in {text}')
  z=max(candidates,key=len)
  # A target is never swallowed by support chunks.
  if ztarget in z and z!=ztarget: raise ValueError('target swallowed '+z)
  p,g=D[z]; g=('with (the body part used for holding)' if text[i+len(z):].startswith('手') else g) if z=='用' else g; g=('have (a shared color property)' if text[i+len(z):].startswith('同样') else 'there is / there are') if z=='有' else g; ans.append(dict(surface=z,entry_id=eid if z==ztarget else None,gloss=g,pinyin=target['pronunciation']['pinyin_numbered'] if z==ztarget else p));i+=len(z)
 return ans
def py(z,eid):return ' '.join(s['pinyin'] or s['surface'] for s in seg(z,eid))
EXPOSURE={'required_attempt':'Withhold passage translation, target gloss, answer-equivalent support annotations, key and explanation until submission.','optional_assisted_view':'An optional assisted view must be explicitly labeled assisted practice and cannot replace the required unassisted attempt.','renderer_enforcement':'Not inspected; written exposure metadata only.'}
def make(eid,intro,meaning,explain,passage,translation,scenario,question,options,answer,evidence,qex,sp_scenario,goal,opening,sp_example,sp_translation,error,correction,task,reference,reference_en,reference_explanation):
 def item(text,instructions,payload):return dict(text=text,instructions=instructions,payload=payload,grammar_prerequisites=['g-svo','g-time-before-verb','g-negation-bu','g-negation-mei','g-shi','g-you','g-possessive-de','g-question-word','g-reason-yinwei','g-location-zai','g-modal-hui','g-aspect-le'])
 s={};s['introduction']=item(intro,bi('读例子，学习这个词。','Read the example and learn this word.'),dict(meaning_zh=meaning,explanation_en=explain,example={**bi(intro,spare:=intro), 'en':intro_en[eid],'pinyin':py(intro,eid)},usage_notes=[explain],pronunciation_notes='Use the frozen numbered target reading; supporting readings are contextual scaffolds.'))
 q=dict(id='q1',prompt=question,options=[dict(id=c,text=o) for c,o in zip('ABC',options)],answer=answer,evidence_quote=evidence,explanation=qex,target_dependent=True)
 payload=dict(scenario=scenario,questions=[q],pinyin=py(passage,eid),translation_en=translation,assessment_exposure=EXPOSURE)
 s['reading']=item(passage,bi('读短文，回答这个问题。','Read the passage and answer the question.'),copy.deepcopy(payload))
 payload.update(speakers=[dict(id='n',role='narrator')],turns=[dict(speaker='n',text=passage)],delivery_notes='One narrator; pause at sentence boundaries. Written script only.',pronunciation_notes='Standard Mandarin. Numbered contextual pinyin supplied.')
 s['listening']=item(passage,bi('听录音，回答这个问题。','Listen to the recording and answer the question.'),payload)
 s['speaking']=item(sp_example,bi('说出句子。','Say your sentence.'),dict(scenario=sp_scenario,goal=goal,opening=opening,example_response={**bi(sp_example,sp_translation),'pinyin':py(sp_example,eid)},reference_visibility='post_submission_only',common_mistakes=[dict(mistake=error,correction=correction)],completion_protocol='rehearsal_only'))
 s['writing']=item(reference,bi('写出句子，并说明理由。','Write your response and explain the reason.'),dict(task=task,target_construction=next(x['objective']['patterns'][0]['construction'] for x in PACK['items'] if x['entry_id']==eid),expectations=task,content_guidance={'0':'No required reason, or response does not address the requested claim or choice.','1':'Requested claim or choice with a thin or vague reason.','2':'Requested claim or choice and a specific coherent supporting reason are clear.'},usage_guidance={'0':'Target construction absent or meaning incorrect.','1':'Selected target meaning recognizable with a local form error.','2':'Correct selected target meaning and construction. Score independently of reason presence, reason placement, or unrelated grammar.'},reference_response=reference,reference_translation_en=reference_en,reference_pinyin=py(reference,eid),reference_explanation=reference_explanation,acceptable_variation=['Other coherent reasons for the requested claim or choice are acceptable; preserve the selected construction and sense.'],common_failures=['Missing required reason: content 0; thin stated reason: content 1. Score target usage independently.'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'))
 for a in s.values():
  a['segments']=seg(a['text'],eid);a['field_segments']=[dict(path=p,segments=seg(z,eid)) for p,z in field_coverage.discover_fields(a)]
 packet=next(x for x in PACK['items'] if x['entry_id']==eid)
 bundle=starter.assemble(packet['objective'],packet['job'],s)
 out=OUT/(eid+('-semantic-v2.json' if eid=='e000670' else '-semantic.json')); assert not out.exists(),out
 out.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
 print(eid,hashlib.sha256(out.read_bytes()).hexdigest(),len(bundle['assets']),flush=True)
 return s
vocab('''农场|nong2 chang3|farm
新同事|xin1 tong2 shi4|new colleague
菜|cai4|vegetables
种|zhong4|grow''')
intro_en={'e000667':'There is a plot of land behind Grandfather’s home used for growing vegetables.'}
def e667():
 return make('e000667','爷爷家后面有一块土地，用来种菜。','可种菜的一处地面，不是泥土材料或所有权。','土地 here is a physical plot of land used for vegetable cultivation, in 这块土地用来种菜. 块 marks a plot and establishes no ownership. The reading is tu3 di4, not the local-god reading.',
 '今天上午，大家来学校参观。老师说这块土地用来种菜。学生明天还要到这里来。门口有两张桌子，桌上有纸和笔。参观活动下午三点结束。',
 'This morning everyone comes to visit the school. The teacher says this plot of land is used for growing vegetables. The students will also come here tomorrow. There are two tables at the entrance, with paper and pens on them. The visit ends at three in the afternoon.',bi('学校参观。','A school visit.'),bi('老师说的土地这里指什么？','What does 土地 refer to in the teacher’s statement?'),
 [bi('栽种的一处地面。','An area of ground for planting.'),bi('栽种用的泥土材料。','The soil material used for planting.'),bi('栽种者对地面的所有权。','The planter’s ownership right over the ground.')],'A','这块土地用来种菜',bi('土地指种菜的地方，不是泥土材料或所有权。','土地 denotes the physical plot used for growing vegetables, not soil as a material or a right of ownership.'),
 bi('你在农场给新同事介绍种植区。','At a farm, you introduce the planting area to a new colleague.'),bi('用土地和用来，介绍一处能种菜的地方。','Use 土地 and 用来 to introduce an area where vegetables can be grown.'),bi('请介绍一下农场的种植区。','Please briefly introduce the farm’s planting area.'),'这块土地用来种菜。','This plot of land is used for growing vegetables.','这块土地用来菜种。','这块土地用来种菜。',
 bi('帮社区选菜园。一处地面靠近水龙头。用这块土地和用来写建议，并说明选择它的理由。','Help the community choose a vegetable garden site. An area of ground is near a tap. Use 这块土地 and 用来 to write a recommendation and explain your reason for choosing it.'),
 '我建议这块土地用来种菜，因为水龙头很近。','I recommend that this plot of land be used for growing vegetables because the tap is very near.','The nearby tap is the reason for recommending this particular plot as a vegetable garden. 块 marks a plot without claiming ownership. The reference uses 土地 as a physical land noun.')
vocab('''同样|tong2 yang4|the same (specified color)
颜色|yan2 se4|color
杯子|bei1 zi5|cup
盘子|pan2 zi5|plate
两个东西|liang3 ge5 dong1 xi5|two things
相同|xiang1 tong2|the same
只|zhi3|only
比较|bi3 jiao4|compare
商店|shang1 dian4|shop
小林|xiao3 lin2|Xiaolin
买|mai3|buy
帽子|mao4 zi5|hat
围巾|wei2 jin1|scarf
店员|dian4 yuan2|shop assistant
小林先|xiao3 lin2 xian1|Xiaolin first
看|kan4|look at
价钱|jia4 qian2|price
再|zai4|then
问|wen4|ask
旁边|pang2 bian1|beside
妈妈|ma1 ma5|mother
也|ye3|also
一张|yi1 zhang1|one (flat object)
长椅|chang2 yi3|bench
外面|wai4 mian4|outside
很冷|hen3 leng3|very cold
冬天购物|dong1 tian1 gou4 wu4|winter shopping
哪一点|na3 yi1 dian3|which aspect
两者|liang3 zhe3|the two
大小|da4 xiao3|size
相等|xiang1 deng3|equal
价格|jia4 ge2|price
一样|yi1 yang4|the same
相同的颜色|xiang1 tong2 de5 yan2 se4|the same color
美术课|mei3 shu4 ke4|art lesson
海报|hai3 bao4|poster
旗子|qi2 zi5|flag
都是红色|dou1 shi4 hong2 se4|are both red
向|xiang4|to
报告|bao4 gao4|report
它们|ta1 men5|they
只说|zhi3 shuo1|only say
共有的|gong4 you3 de5|shared
哪|na3|which
相同的地方|xiang1 tong2 de5 di4 fang5|aspect that is the same
演出|yan3 chu1|performance
服装|fu2 zhuang1|costume
上衣|shang4 yi1|top (clothing)
裙子|qun2 zi5|skirt
都是蓝色|dou1 shi4 lan2 se4|are both blue
想|xiang3|want
搭配|da1 pei4|pair together
写一句话|xie3 yi1 ju4 hua4|write a sentence
解释|jie3 shi4|explain
适合|shi4 he2|suitable
一起穿|yi1 qi3 chuan1|wear together
色彩|se4 cai3|color scheme
协调|xie2 tiao2|harmonious
我选|wo3 xuan3|I choose
所以|suo3 yi3|therefore''')
intro_en['e000666']='The cup and plate have the same color.'
def e666():
 # In this selected color construction 有 describes a shared property, not existential presence.
 old=D['有'];D['有']=('you3','have (a specified color property)')
 try:
  return make('e000666','杯子和盘子有同样的颜色。','两个东西的颜色相同。','同样 means the same when comparing the color of two named things in A和B有同样的颜色. Keep 的 before 颜色. This states sameness of color, not identity of objects or other properties; adverbial also/similarly uses are outside this objective.',
  '小林来商店买帽子和围巾。店员说帽子和围巾有同样的颜色。小林先看价钱，再问旁边的妈妈。商店门口也有一张长椅，今天外面很冷。',
  'Xiaolin comes to the shop to buy a hat and scarf. The shop assistant says the hat and scarf have the same color. Xiaolin first looks at the price, then asks his mother beside him. There is also a bench at the shop entrance. It is very cold outside today.',bi('冬天购物。','Shopping for winter accessories.'),bi('店员说两者哪一点相同？','Which aspect does the assistant say the two share?'),[bi('两者颜色一样。','Their colors match.'),bi('两者大小相等。','Their sizes match.'),bi('两者价格相等。','Their prices match.')],'A','帽子和围巾有同样的颜色',bi('同样的颜色只比较颜色。','同样的颜色 compares color: the two colors match. It makes no claim about equal size or price.'),
  bi('美术课，海报和旗子都是红色。你向老师报告。','In art class, the poster and flag are both red. You report to the teacher.'),bi('用同样的颜色，比较海报和旗子。','Use 同样的颜色 to compare the poster and flag.'),bi('请说出海报和旗子相同的地方。','Please say what the poster and flag have in common.'),'海报和旗子有同样的颜色。','The poster and flag have the same color.','海报和旗子有同样颜色。','海报和旗子有同样的颜色。',
  bi('为演出选服装。上衣和裙子都是蓝色。用同样的颜色比较它们，并说明为什么适合一起穿。','Choose a costume for a performance. The top and skirt are both blue. Use 同样的颜色 to compare them and explain why they are suitable to wear together.'),
  '上衣和裙子有同样的颜色，适合一起穿，因为色彩协调。','The top and skirt have the same color and are suitable to wear together because the color scheme is harmonious.','The because clause justifies wearing these costume pieces together through color harmony. The target explicitly compares the color of the two named garments.')
 finally:D['有']=old

vocab('''今天|jin1 tian1|today
为什么|wei4 shen2 me5|why
为|wei4|for''')
vocab('''实施|shi2 shi1|implement (put a plan into action)
计划|ji4 hua4|plan (noun)
节水|jie2 shui3|water saving
把计划付诸行动|ba3 ji4 hua4 fu4 zhu1 xing2 dong4|put a plan into action
不说明|bu4 shuo1 ming2|does not indicate
完成|wan2 cheng2|completion
医院|yi1 yuan4|hospital
新计划|xin1 ji4 hua4|new plan
院长|yuan4 zhang3|hospital director
通知|tong1 zhi1|notice
下周|xia4 zhou1|next week
预约|yu4 yue1|appointment booking
今天中午|jin1 tian1 zhong1 wu3|noon today
工作人员|gong1 zuo4 ren2 yuan2|staff
会议室|hui4 yi4 shi4|meeting room
开会|kai1 hui4|hold a meeting
每人|mei3 ren2|each person
带|dai4|bring
本子|ben3 zi5|notebook
可以|ke3 yi3|may
会后|hui4 hou4|after the meeting
医院的|yi1 yuan4 de5|hospital's
对新计划|dui4 xin1 ji4 hua4|concerning the new plan
做什么|zuo4 shen2 me5|do what
付诸行动|fu4 zhu1 xing2 dong4|put into action
起草|qi3 cao3|draft
内容|nei4 rong2|content
批准|pi1 zhun3|approve
提出|ti2 chu1|propose
才|cai2|only then
图书馆|tu2 shu1 guan3|library
新借书计划|xin1 jie4 shu1 ji4 hua4|new book-borrowing plan
正在|zheng4 zai4|currently in progress
实行|shi2 xing2|put into effect
读者|du2 zhe3|reader
组织|zu3 zhi1|organization
行动|xing2 dong4|action
请告诉我|qing3 gao4 su4 wo3|please tell me
工厂|gong1 chang3|factory
安全计划|an1 quan2 ji4 hua4|safety plan
减少|jian3 shao3|reduce
事故|shi4 gu4|accidents
需要|xu1 yao4|need to
降低|jiang4 di1|lower
工人|gong1 ren2|workers
受伤|shou4 shang1|be injured
风险|feng1 xian3|risk
应该|ying1 gai1|should
并给出|bing4 gei3 chu1|and give
一个具体|yi1 ge4 ju4 ti3|a specific
支持|zhi1 chi2|support
写建议|xie3 jian4 yi4|write a recommendation (noun)
已经|yi3 jing1|already
不等于|bu4 deng3 yu2|does not amount to
把计划|ba3 ji4 hua4|the plan (object)
付诸|fu4 zhu1|put into''')
intro_en['e000668']='The school implements a water-saving plan.'
def e668():
 return make('e000668','学校实施节水计划。','把计划付诸行动，不说明完成。','实施 is to implement a plan by putting it into action. Use an organization as subject and a plan as direct object. Proposing, drafting or approving does not establish implementation. The verb alone establishes neither completion nor success.',
 '院长通知大家：医院下周实施新预约计划。今天中午，工作人员在会议室开会，每人带纸和本子。大家可以在会后问问题。会议室门口有两张桌子。',
 'The director notifies everyone: the hospital will implement a new appointment-booking plan next week. At noon today, staff will meet in the meeting room, each bringing paper and a notebook. Everyone may ask questions after the meeting. There are two tables at the meeting-room entrance.',bi('医院的通知。','A hospital notice.'),bi('通知说医院下周对新计划做什么？','What does the notice say the hospital will do with the new plan next week?'),[bi('把计划付诸行动。','Put the plan into action.'),bi('起草计划的内容。','Draft the contents of the plan.'),bi('批准提出的计划。','Approve the proposed plan.')],'A','医院下周实施新预约计划',bi('实施是把计划付诸行动，不等于起草或批准。','实施 means putting the plan into action; drafting or approval alone does not establish implementation. The notice makes no completion or success claim.'),
 bi('图书馆的新借书计划正在实行。你向读者介绍。','The library’s new book-borrowing plan is being put into effect. You introduce it to a reader.'),bi('用实施，说明图书馆对新借书计划的行动。','Use 实施 to state what the library is doing with the new book-borrowing plan.'),bi('请告诉我图书馆对新借书计划做什么。','Please tell me what the library is doing with the new book-borrowing plan.'),'图书馆实施新借书计划。','The library implements a new book-borrowing plan.','图书馆实施。','图书馆实施新借书计划。',
 bi('工厂需要减少事故。用实施写建议，说明工厂应该对安全计划做什么，并给出一个具体理由。','The factory needs to reduce accidents. Use 实施 to write a recommendation stating what the factory should do with its safety plan, and give a specific reason.'),
 '我建议工厂实施安全计划，因为需要降低工人受伤的风险。','I recommend that the factory implement its safety plan because it needs to lower the risk of workers being injured.','The because clause supports the recommendation to implement the safety plan through the need to reduce injury risk; it does not claim actual implementation or successful results.')
vocab('''新|xin1|new
告诉|gao4 su4|tell''')
vocab('''手|shou3|hand (physical body part; number unspecified)
爸爸|ba4 ba5|father
等车|deng3 che1|wait for transport
时|shi2|when
拿|na2|hold
报纸|bao4 zhi3|newspaper
身体|shen1 ti3|body
胳膊|ge1 bo5|arm
末端|mo4 duan1|end
部位|bu4 wei4|body part
今天下午|jin1 tian1 xia4 wu3|this afternoon
戏剧课|xi4 ju4 ke4|drama class
花|hua1|flower
小王|xiao3 wang2|Xiaowang
站|zhan4|stand
门边|men2 bian1|by the door
其他|qi2 ta1|other
同学|tong2 xue2|classmates
坐|zuo4|sit
教室|jiao4 shi4|classroom
后面|hou4 mian4|at the back
记录|ji4 lu4|record
每个人|mei3 ge4 ren2|each person
最后|zui4 hou4|finally
一起|yi1 qi3|together
讨论|tao3 lun4|discuss
下次|xia4 ci4|next time
时间|shi2 jian1|time
排练|pai2 lian4|rehearsal
哪一个|na3 yi1 ge4|which one
腿|tui3|leg
脸上|lian3 shang4|on the face
嘴|zui3|mouth
不是腿|bu2 shi4 tui3|not the leg
动作|dong4 zuo4|action
动词|dong4 ci2|verb
博物馆|bo2 wu4 guan3|museum
体验|ti3 yan4|hands-on experience
陶艺|tao2 yi4|pottery
工作人员请你|gong1 zuo4 ren2 yuan2 qing3 ni3|a staff member asks you
碗|wan3|bowl
怎样|zen3 yang4|how
拿起|na2 qi3|pick up
请说说|qing3 shuo1 shuo5|please describe
不倒序|bu4 dao4 xu4|do not reverse the order
回收|hui2 shou1|recycling
空瓶|kong1 ping2|empty bottle
放进|fang4 jin4|put into
回收箱|hui2 shou1 xiang1|recycling bin
瓶子|ping2 zi5|bottle
很轻|hen3 qing1|very light
活动中|huo2 dong4 zhong1|during the activity
建议怎样|jian4 yi4 zen3 yang4|recommend how to
并说明|bing4 shuo1 ming2|and explain
这种|zhe4 zhong3|this kind of
办法|ban4 fa3|method
带走|dai4 zou3|take away
容易|rong2 yi4|easy
握住|wo4 zhu4|grasp
拿瓶子|na2 ping2 zi5|hold the bottle''')
intro_en['e000669']='Father holds a newspaper with his hand(s) while waiting for transport.'
def e669():
 return make('e000669','爸爸等车时用手拿报纸。','胳膊末端用来拿东西的身体部位。','手 is the physical body part hand in person + 用手 + 拿 + object. 用 introduces the body part used and 拿 is the holding verb. Bare 手 leaves the number of hands unspecified; it does not mean a skilled worker or itself mean to hold in this objective.',
 '今天下午，戏剧课上，小林用手拿花。小王站在门边，其他同学坐在教室后面。老师记录每个人的动作，最后大家一起讨论下次排练的时间。',
 'This afternoon, in drama class, Xiaolin holds a flower with his hand(s). Xiaowang stands by the door, and the other classmates sit at the back of the classroom. The teacher records each person’s actions. Finally everyone discusses the time for the next rehearsal.',bi('戏剧课排练。','A drama-class rehearsal.'),bi('小林拿花时用身体的哪一个部位？','Which body part does Xiaolin use to hold the flower?'),[bi('胳膊末端的部位。','The part at the end of the arm.'),bi('腿末端的部位。','The part at the end of the leg.'),bi('脸上的嘴。','The mouth on the face.')],'A','小林用手拿花',bi('手是胳膊末端的部位，拿是动作动词。','手 denotes the body part at the end of the arm; 拿 expresses the holding action. This does not specify one hand versus two.'),
 bi('你在博物馆体验陶艺。工作人员请你说明怎样拿起碗。','You try pottery at a museum. A staff member asks you to explain how you pick up a bowl.'),bi('用“用手拿”，说明你怎样拿碗。','Use 用手拿 to state how you hold the bowl.'),bi('请说说你怎样拿碗。','Please describe how you hold the bowl.'),'我用手拿碗。','I hold the bowl with my hand(s).','我手用拿碗。','我用手拿碗。',
 bi('回收活动中，要把一个空瓶放进回收箱。瓶子很轻。用“用手拿”建议怎样拿瓶子，并说明选择这种办法的理由。','During a recycling activity, an empty bottle needs to be put in the recycling bin. It is light. Use 用手拿 to recommend how to hold the bottle and explain your reason for choosing that method.'),
 '我建议用手拿空瓶，因为瓶子很轻，容易握住。','I recommend holding the empty bottle with the hand(s) because it is light and easy to grasp.','The because clause explains why holding this bottle by hand is a suitable method. 用手 introduces the physical body part; 拿 is the verb. Neither a hand count nor laterality is asserted.')

vocab('''上|shang4|in / on
东西|dong1 xi5|things
什么|shen2 me5|what''')
vocab('''旅游|lu:3 you2|travel for sightseeing or recreation (verb)
去|qu4|go to
苏州|su1 zhou1|Suzhou
园林|yuan2 lin2|classical gardens
为了|wei4 le5|for the purpose of
休闲|xiu1 xian2|recreation
游览|you2 lan3|sightseeing
而|er2|in order to
外地|wai4 di4|another place
姐姐|jie3 jie5|older sister
今年六月|jin1 nian2 liu4 yue4|June this year
杭州|hang2 zhou1|Hangzhou
她|ta1|she
周一|zhou1 yi1|Monday
早上|zao3 shang4|morning
坐火车|zuo4 huo3 che1|take a train
出发|chu1 fa1|set off
车票|che1 piao4|train ticket
书包|shu1 bao1|schoolbag
里|li3|inside
出发前|chu1 fa1 qian2|before departure
打电话|da3 dian4 hua4|telephone
让|rang4|ask someone to
他|ta1|he
周五|zhou1 wu3|Friday
晚上|wan3 shang4|evening
到车站|dao4 che1 zhan4|go to the station
接|jie1|meet / pick up
家人|jia1 ren2|family member
的电话|de5 dian4 hua4|telephone call (modifier)
目的|mu4 di4|purpose
工作|gong1 zuo4|work
挣钱|zheng4 qian2|earn money
搬家|ban1 jia1|move house
长期|chang2 qi1|long term
居住|ju1 zhu4|reside
这里是|zhe4 li3 shi4|here means
休闲游览|xiu1 xian2 you2 lan3|sightseeing or recreation
不是工作|bu2 shi4 gong1 zuo4|not employment
或搬家|huo4 ban1 jia1|or moving house
假期|jia4 qi1|holiday
成都|cheng2 du1|Chengdu
熊猫|xiong2 mao1|panda
老师问你|lao3 shi1 wen4 ni3|the teacher asks you
假期活动|jia4 qi1 huo2 dong4|holiday activities
去哪儿|qu4 na3 r5|go where
做|zuo4|do
工作很累|gong1 zuo4 hen3 lei4|tired from work
厦门|xia4 men2|Xiamen
海边|hai3 bian1|seaside
散步|san4 bu4|take a walk
放松|fang4 song1|relax
想休息|xiang3 xiu1 xi5|want to rest
地点|di4 dian3|place
说明选择|shuo1 ming2 xuan3 ze2|explain choosing
原因|yuan2 yin1|reason
你建议的|ni3 jian4 yi4 de5|that you recommend
活动和目的地|huo2 dong4 he2 mu4 di4 di4|activity and destination
休息|xiu1 xi5|rest
目的地|mu4 di4 di4|destination
旅行|lu:3 xing2|travel''')
intro_en['e000670']='Grandfather goes to Suzhou for sightseeing, visiting classical gardens.'
def e670():
 return make('e000670','爷爷去苏州旅游，看园林。','去一个地方休闲游览。','旅游 here is an activity verb meaning to travel to a place for sightseeing or recreation. Use subject + 去 + destination + 旅游. Keep the destination before 旅游 in this selected construction. Commuting, moving house and work trips alone do not establish this leisure meaning. Noun uses and other travel constructions remain outside the objective.',
 '姐姐今年六月去杭州旅游。她周一早上坐火车出发，车票在书包里。出发前，她给爸爸打电话，让他周五晚上到车站接她。妈妈也在旁边听。',
 'My older sister is going to Hangzhou for leisure travel in June this year. She sets off by train on Monday morning, and the ticket is in her schoolbag. Before leaving, she calls Father and asks him to meet her at the station on Friday evening. Mother is also beside her listening.',bi('家人的电话。','A family telephone call.'),bi('姐姐去杭州的目的是什么？','What is the purpose of the sister’s visit to Hangzhou?'),[bi('休闲游览。','Sightseeing or recreation.'),bi('工作挣钱。','Working to earn money.'),bi('搬家长期居住。','Moving there to live long term.')],'A','姐姐今年六月去杭州旅游',bi('旅游这里是为了休闲游览，不是工作或搬家。','旅游 here denotes travel for sightseeing or recreation; the target establishes the leisure purpose, rather than a work trip or moving house.'),
 bi('你是学生，假期想去成都看熊猫。老师问你假期活动。','You are a student who wants to see pandas in Chengdu during the holiday. The teacher asks about your holiday activities.'),bi('用旅游，说明假期去哪儿做什么。','Use 旅游 to say where you will go and what you will do during the holiday.'),bi('假期你想做什么？','What do you want to do during the holiday?'),'我假期去成都旅游。','I will go to Chengdu for leisure travel during the holiday.','我旅游成都。','我去成都旅游。',
 bi('朋友工作很累，想休息。厦门有海边。用旅游写建议，说明你建议的活动和目的地，并说明选择厦门的理由。','Your friend is tired from work and wants a rest. Xiamen has a seaside. Use 旅游 to write a recommendation stating your recommended activity and destination, and explain your reason for choosing Xiamen.'),
 '我建议你去厦门旅游，因为可以在海边散步，放松。','I recommend that you go to Xiamen for leisure travel because you can walk by the sea and relax.','The because clause supports recommending Xiamen as the leisure destination through seaside walking and relaxation, addressing the friend’s wish for rest. The destination precedes 旅游 after 去.')
