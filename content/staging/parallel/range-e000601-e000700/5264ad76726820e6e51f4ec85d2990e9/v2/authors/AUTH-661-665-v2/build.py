import sys,json,copy,hashlib,re
from pathlib import Path
ROOT=Path('/workspace/language-learning');sys.path.insert(0,str(ROOT/'content/production/starter'));sys.path.insert(0,str(ROOT/'content/tools'))
import starter,field_coverage
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2'
p=json.load(open(BASE/'packets/AUTH-661-665-v2.json'));OUT=BASE/'authors/AUTH-661-665-v2'
D={}
def vocab(s):
 for row in s.strip().split('\n'):
  a,b,c=row.split('|');D[a]=(b,c)
vocab('''读|du2|read
例子|li4 zi5|example
学习|xue2 xi2|study
这个|zhe4 ge5|this
词|ci2|word
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
问题|wen4 ti2|question
短文|duan3 wen2|short passage
说|shuo1|say
写|xie3|write
用|yong4|use
说明|shuo1 ming2|explain
因为|yin1 wei4|because
原因|yuan2 yin1|reason
一个|yi1 ge5|one
和|he2|and
的|de5|attributive marker
是|shi4|be
不|bu4|not
没|mei2|did not
有|you3|have
在|zai4|at
很|hen3|very
大|da4|great
他|ta1|he
她|ta1|she
我|wo3|I
我们|wo3 men5|we
你|ni3|you
他们|ta1 men5|they
这|zhe4|this
那|na4|that
两人|liang3 ren2|the two people
三人|san1 ren2|the three people
一起|yi1 qi3|together
完成|wan2 cheng2|complete
共同|gong4 tong2|jointly, working on one shared task
农业|nong2 ye4|agriculture as a field of work
力量|li4 liang5|physical strength
原|yuan2|former, before a role noun
取得|qu3 de2|achieve, with success as object
成功|cheng2 gong1|success
从事|cong2 shi4|work in a field
校长|xiao4 zhang3|school principal
以前|yi3 qian2|previously
现在|xian4 zai4|now
已经|yi3 jing1|already
退休|tui4 xiu1|retire
学校|xue2 xiao4|school
老师|lao3 shi1|teacher
学生|xue2 sheng5|student
认识|ren4 shi5|know a person
照片|zhao4 pian4|photograph
今天|jin1 tian1|today
明天|ming2 tian1|tomorrow
下午|xia4 wu3|afternoon
上午|shang4 wu3|morning
晚上|wan3 shang5|evening
来|lai2|come
到|dao4|to
看|kan4|look at
书|shu1|book
家|jia1|home
家里|jia1 li3|at home
朋友|peng2 you5|friend
介绍|jie4 shao4|introduce
请|qing3|invite
参加|can1 jia1|attend
活动|huo2 dong4|event
讲|jiang3|tell
故事|gu4 shi5|story
工作|gong1 zuo4|work
什么|shen2 me5|what
哪|na3|which
谁|shei2|who
为什么|wei4 shen2 me5|why
关系|guan1 xi4|relationship
李老师|li3 lao3 shi1|Teacher Li
王老师|wang2 lao3 shi1|Teacher Wang
张老师|zhang1 lao3 shi1|Teacher Zhang
陈老师|chen2 lao3 shi1|Teacher Chen
刘老师|liu2 lao3 shi1|Teacher Liu
小林|xiao3 lin2|Xiaolin
小王|xiao3 wang2|Xiaowang
小李|xiao3 li3|Xiaoli
姐姐|jie3 jie5|older sister
哥哥|ge1 ge5|older brother
爸爸|ba4 ba5|father
妈妈|ma1 ma5|mother
爷爷|ye2 ye5|grandfather
叔叔|shu1 shu5|uncle
报告|bao4 gao4|report
海报|hai3 bao4|poster
地图|di4 tu2|map
计划|ji4 hua4|plan
调查|diao4 cha2|survey
任务|ren4 wu5|task
不同|bu4 tong2|different
各自|ge4 zi4|each separately
同一份|tong2 yi1 fen4|the same single document
一份|yi1 fen4|one document
一张|yi1 zhang1|one sheet
一项|yi1 xiang4|one task
合作|he2 zuo4|cooperate
需要|xu1 yao4|need
时间|shi2 jian1|time
不够|bu2 gou4|insufficient
准备|zhun3 bei4|prepare
班级|ban1 ji2|class
小组|xiao3 zu3|group
图书馆|tu2 shu1 guan3|library
社区|she4 qu1|community
公园|gong1 yuan2|park
房间|fang2 jian1|room
桌子|zhuo1 zi5|table
上|shang4|on
旁边|pang2 bian1|beside
门口|men2 kou3|entrance
纸|zhi3|paper
笔|bi3|pen
带|dai4|bring
等|deng3|wait for
再|zai4|then
开始|kai1 shi3|begin
可以|ke3 yi3|may
都|dou1|all
也|ye3|also
只|zhi3|only
还|hai2|still
很多|hen3 duo1|many
每天|mei3 tian1|every day
种|zhong4|grow
菜|cai4|vegetables
水稻|shui3 dao4|rice crop
种菜|zhong4 cai4|grow vegetables
种水稻|zhong4 shui3 dao4|grow rice
土地|tu3 di4|land
农村|nong2 cun1|countryside
城市|cheng2 shi4|city
农场|nong2 chang3|farm
商店|shang1 dian4|shop
医院|yi1 yuan4|hospital
卖|mai4|sell
衣服|yi1 fu5|clothes
照顾|zhao4 gu4|care for
病人|bing4 ren2|patients
职业|zhi2 ye4|occupation
喜欢|xi3 huan5|like
选择|xuan3 ze2|choose
生活|sheng1 huo2|life
了解|liao3 jie3|understand
经验|jing1 yan4|experience
多|duo1|much
合适|he2 shi4|suitable
邀请|yao1 qing3|invite
客人|ke4 ren2|guest
重|zhong4|heavy
箱子|xiang1 zi5|box
搬|ban1|move by carrying
推|tui1|push
石头|shi2 tou5|stone
抬|tai2|lift
木头|mu4 tou5|timber
身体|shen1 ti3|body
高|gao1|tall
个子|ge4 zi5|stature
声音|sheng1 yin1|voice
响|xiang3|loud
能|neng2|can, physically
帮助|bang1 zhu4|help
运动员|yun4 dong4 yuan2|athlete
训练|xun4 lian4|training
比赛|bi3 sai4|competition
练习|lian4 xi2|practice
实验|shi2 yan4|experiment
演出|yan3 chu1|performance
展览|zhan3 lan3|exhibition
试验|shi4 yan4|trial experiment
结果|jie2 guo3|result
失败|shi1 bai4|failure
努力|nu3 li4|work hard
满意|man3 yi4|satisfied
排练|pai2 lian4|rehearse
认真|ren4 zhen1|carefully
检查|jian3 cha2|check
方法|fang1 fa3|method
有效|you3 xiao4|effective
祝贺|zhu4 he4|congratulate
消息|xiao1 xi5|news
通知|tong1 zhi1|notice
回信|hui2 xin4|reply letter
建议|jian4 yi4|suggestion
感谢|gan3 xie4|thank
理由|li3 you2|reason
以前的|yi3 qian2 de5|previous
担任|dan1 ren4|hold a role
职务|zhi2 wu4|post
不再|bu2 zai4|no longer
表示|biao3 shi4|express
人的|ren2 de5|a person's
身体的|shen1 ti3 de5|bodily
力气|li4 qi5|bodily strength
两个|liang3 ge5|two
或|huo4|or
更多|geng4 duo1|more
人|ren2|people
同一|tong2 yi1|one shared
事情|shi4 qing5|undertaking
获得|huo4 de2|attain
好的|hao3 de5|good
以前担任|yi3 qian2 dan1 ren4|previously held
不再担任|bu2 zai4 dan1 ren4|no longer hold
这所|zhe4 suo3|this institution
那所|na4 suo3|that institution
这位|zhe4 wei4|this person
一位|yi1 wei4|one person
但是|dan4 shi4|but
去年|qu4 nian2|last year
今年|jin1 nian2|this year
下周|xia4 zhou1|next week
周末|zhou1 mo4|weekend
参观|can1 guan1|visit
欢迎|huan1 ying2|welcome
校史|xiao4 shi3|school history
采访|cai3 fang3|interview
编辑|bian1 ji2|editor
报纸|bao4 zhi3|newspaper
写信|xie3 xin4|write a letter
旧|jiu4|old
新|xin1|new
使用|shi3 yong4|use
句子|ju4 zi5|sentence
并|bing4|and
说明理由|shuo1 ming2 li3 you2|explain the reason
写出|xie3 chu1|write down
说出|shuo1 chu1|say aloud
应|ying1|should
谁来|shei2 lai2|who will
一所|yi1 suo3|one school
知道|zhi1 dao4|know
一段|yi1 duan4|a short piece
记录|ji4 lu4|record
只是|zhi3 shi4|merely
刚|gang1|just
以后|yi3 hou4|afterward
结束|jie2 shu4|end
小时|xiao3 shi2|hour
休息|xiu1 xi5|rest
讨论|tao3 lun4|discuss
会面|hui4 mian4|meeting
内容|nei4 rong2|content
是否|shi4 fou3|whether
做|zuo4|do
出|chu1|out
力|li4|force
用于|yong4 yu2|used for
生产|sheng1 chan3|production
领域|ling3 yu4|field
等工作|deng3 gong1 zuo4|and similar work
种植|zhong4 zhi2|cultivate
农作物|nong2 zuo4 wu4|crops''')
TARGET={'e000661':'共同','e000662':'农业','e000663':'力量','e000664':'原','e000665':'取得'}
def seg(t,e):
 r=[];i=0
 while i<len(t):
  if t[i].isspace():i+=1;continue
  if t[i] in '，。？！、；：“”（）':r.append(dict(surface=t[i],entry_id=None,gloss=None,pinyin=None));i+=1;continue
  keys=[k for k in D if t.startswith(k,i)]
  if not keys:raise ValueError('Unannotated '+t[i:]+' IN '+t)
  k=max(keys,key=len);py,g=D[k];r.append(dict(surface=k,entry_id=e if k==TARGET[e] else None,gloss=g,pinyin=py));i+=len(k)
 return r
def py(t,e):return ' '.join(x['pinyin'] if x['pinyin'] else x['surface'] for x in seg(t,e))
def bi(zh,en):return dict(zh=zh,en=en)
def rec(text,inst,payload,e):return dict(text=text,instructions=inst,payload=payload,grammar_prerequisites=['g-svo','g-time-before-verb','g-negation-bu','g-negation-mei','g-shi','g-you','g-possessive-de','g-question-word','g-reason-yinwei','g-location-zai','g-modal-hui','g-aspect-le'],segments=seg(text,e))
def build(e,c):
 intro,meaning,ien,passage,trans,scenario,q,opts,ev,exp,sp,goal,opening,example,exen,mist,cor,task,tasken,ref,refen,reason=c
 sem={};sem['introduction']=rec(intro,bi('读例子，学习这个词。','Read the example and learn this word.'),dict(meaning_zh=meaning,explanation_en=ien,example={**bi(intro,c_intro_en[e]),'pinyin':py(intro,e)},usage_notes=[ien],pronunciation_notes='Preserve the frozen numbered target reading; supporting readings are supplied explicitly.'),e)
 question=dict(id='q1',prompt=bi(*q),options=[dict(id=x,text=bi(*y)) for x,y in zip('ABC',opts)],answer='A',evidence_quote=ev,explanation=bi(*exp),target_dependent=True)
 payload=dict(scenario=bi(*scenario),questions=[question],pinyin=py(passage,e),translation_en=trans,assessment_exposure=dict(required_attempt='Withhold passage translation, target gloss, support annotations that reveal the answer, and explanations until submission.',optional_assisted_view='Optional assisted practice must be explicitly labeled as assisted; it does not replace the required unassisted attempt.',renderer_enforcement='Not inspected; this is written exposure metadata only.'))
 lp=copy.deepcopy(payload);lp.update(speakers=[dict(id='n',role='narrator')],turns=[dict(speaker='n',text=passage)],delivery_notes='Single narrator. Pause at sentence boundaries. Written script; audio not produced.',pronunciation_notes='Standard Mandarin; numbered pinyin supplied.')
 sem['listening']=rec(passage,p['receptive_directions']['listening'],lp,e);sem['reading']=rec(passage,p['receptive_directions']['reading'],copy.deepcopy(payload),e)
 sem['speaking']=rec(example,bi('说出句子。','Say your sentence.'),dict(scenario=bi(*sp),goal=bi(*goal),opening=bi(opening,'Begin by addressing your listener and giving the requested statement.'),example_response={**bi(example,exen),'pinyin':py(example,e)},reference_visibility='post_submission_only',common_mistakes=[dict(mistake=mist,correction=cor)],completion_protocol='rehearsal_only'),e)
 sem['writing']=rec(ref,bi('写出句子，并说明理由。','Write your response and explain the reason.'),dict(task=bi(task,tasken),target_construction=next(x for x in p['items'] if x['entry_id']==e)['objective']['patterns'][0]['construction'],expectations=bi(task,tasken),content_guidance={'0':'No required reason, or the response does not address the requested claim or choice.','1':'The claim or choice is addressed with a thin or vague reason.','2':'The requested claim or choice and a specific coherent reason supporting it are clear.'},usage_guidance={'0':'Target construction missing or meaning incorrect.','1':'Recognizable target meaning with a local form error.','2':'Correct selected target construction and meaning. Score independently of reason presence, placement, or unrelated grammar.'},reference_response=ref,reference_translation_en=refen,reference_pinyin=py(ref,e),reference_explanation=reason,acceptable_variation=['Other coherent specific reasons for the same requested claim or choice are acceptable; keep the selected construction.'],common_failures=['Missing required reason: content 0. Thin stated reason: content 1. Independently score target usage.'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'),e)
 for a in sem.values():a['field_segments']=[dict(path=path,segments=seg(txt,e)) for path,txt in field_coverage.discover_fields(a)]
 item=next(x for x in p['items'] if x['entry_id']==e)
 path=OUT/(e+'-semantic-r2.json' if e=='e000664' else e+'-semantic.json');assert not path.exists();path.write_text(json.dumps(sem,ensure_ascii=False,indent=2)+'\n')
 try:starter.assemble(item['objective'],item['job'],sem)
 except Exception as err:print('FAILED',e,str(err));raise
 h=hashlib.sha256(path.read_bytes()).hexdigest();print(str(path.relative_to(ROOT)),h,flush=True)
 return {'entry_id':e,'semantic_path':str(path.relative_to(ROOT)),'sha256':h,'mechanical_check':'starter.assemble in memory passed','scenarios':{'introduction':intro,'receptive':scenario[1],'speaking':sp[1],'writing':tasken},'target_dependency':exp[1],'family_comparison':'All six pairs compared: introduction, receptive, speaking, and writing concern different concrete undertakings or communicative purposes. Listening and reading alone intentionally reuse one passage/question/family. Shared target lexical action is not shared story.','uncertainties':[]}
c_intro_en={
'e000664':'Teacher Li is a former principal of this school. She is now retired.',
'e000661':'My older brother and I jointly complete a map.',
'e000662':'My grandfather works in agriculture and grows rice every day.',
'e000663':'My older sister has great physical strength and can push a heavy stone.',
'e000665':'Our group achieves success in the experiment.'}
C={}
C['e000664']=(
'李老师是这所学校的原校长。她现在已经退休。','以前担任职务，现在不再担任。','原 directly modifies 校长: a former principal, someone who previously held that office. It does not mean the first principal or founder.',
'王老师是这所学校的原校长，去年已经退休。今天下午他来参加校史活动。学生在门口等他，准备听他讲学校的故事。桌子上有旧照片和书。',
'Teacher Wang is a former principal of this school and retired last year. This afternoon he is coming to a school history event. Students wait for him at the entrance, ready to hear him tell stories of the school. There are old photographs and books on the table.',
('校史活动。','A school history event.'),('王老师和这所学校有什么关系？','What is Teacher Wang’s relationship to this school?'),[('他以前担任校长。','He previously served as principal.'),('他以前只是学生。','He was previously only a student.'),('他以前只是老师。','He was previously only a teacher.')],
'王老师是这所学校的原校长',('原校长表示以前担任校长，现在不再担任。','原校长 identifies a former holder of the principal’s office, not merely a former student or teacher.'),
('你在家里介绍旧照片。陈老师现在已经退休。','At home, introduce an old photograph of Teacher Chen, who is now retired.'),('用原校长介绍陈老师。','Introduce Teacher Chen as a former principal using 原校长.'),'这位是陈老师。','陈老师是那所学校的原校长。','Teacher Chen is a former principal of that school.',
'陈老师是原的校长。','陈老师是原校长。',
'报纸编辑需要采访客人。张老师是学校的原校长，现在已经退休。用原校长写出邀请张老师的建议，并说明理由。',
'A newspaper editor needs to interview a guest. Teacher Zhang is a former principal of the school and is now retired. Write a suggestion to invite Teacher Zhang, using 原校长, and explain your reason for inviting him.',
'我建议邀请张老师，因为他是学校的原校长，了解学校以前的生活。',
'I suggest inviting Teacher Zhang because he is a former principal of the school and understands the school’s past life.',
'The because clause supports inviting Zhang: his former principal role and knowledge of the school’s past make him a useful interview guest. 原校长 means former principal throughout.')
vocab('''建议|jian4 yi4|suggest
设计|she4 ji4|design
安排|an1 pai2|arrange
保护|bao3 hu4|protect
环境|huan2 jing4|environment
人数|ren2 shu4|number of people
分工|fen1 gong1|divide the work
快|kuai4|quick
清楚|qing1 chu5|clear
比较|bi3 jiao4|compare
每人|mei3 ren2|each person
相同|xiang1 tong2|same
决定|jue2 ding4|decide
画|hua4|draw
村里|cun1 li3|in the village
田里|tian2 li3|in the field
蔬菜|shu1 cai4|vegetables
记者|ji4 zhe3|reporter
回答问题|hui2 da2 wen4 ti2|answer questions
名单|ming2 dan1|list of names
报名|bao4 ming2|register
课程|ke4 cheng2|course
队员|dui4 yuan2|team member
运动会|yun4 dong4 hui4|sports meet
举|ju3|lift
手臂|shou3 bi4|arm
强|qiang2|strong
不大|bu2 da4|not great
好|hao3|good
就|jiu4|then
修|xiu1|repair
机器|ji1 qi4|machine
清理|qing1 li3|clear away
河道|he2 dao4|river channel
这次|zhe4 ci4|this time
每天的|mei3 tian1 de5|daily
信|xin4|letter
舞台|wu3 tai2|stage
歌|ge1|song
门|men2|door
开|kai1|open
测试|ce4 shi4|test
作品|zuo4 pin3|work produced
画展|hua4 zhan3|art exhibition
小陈|xiao3 chen2|Xiaochen
去年|qu4 nian2|last year
能不能|neng2 bu5 neng2|whether able
实际|shi2 ji4|actual
只能|zhi3 neng2|can only
正在|zheng4 zai4|in the process of
努力的|nu3 li4 de5|hard-working
活动室|huo2 dong4 shi4|activity room
关心|guan1 xin1|care about
教|jiao1|teach
请问|qing3 wen4|may I ask
交流|jiao1 liu2|exchange
当|dang1|serve as
同学|tong2 xue2|classmate
所有|suo3 you3|all
问|wen4|ask
推动|tui1 dong4|push
谈|tan2|talk about
承受|cheng2 shou4|bear
这样|zhe4 yang4|in this way
结论|jie2 lun4|conclusion
参加者|can1 jia1 zhe3|participant
一定|yi1 ding4|definitely
所|suo3|institution classifier''')
C['e000661']=(
'我和哥哥共同完成一张地图。','两人或更多人一起完成同一任务。','共同 before 完成 means that two or more people work jointly on a shared task, rather than merely doing separate tasks at the same time.',
'今天下午，小林和小王在图书馆共同完成一份报告。桌子上有书和纸。他们上午参加社区活动，晚上各自在家休息。明天老师来图书馆看报告。',
'This afternoon, Xiaolin and Xiaowang jointly complete one report at the library. There are books and paper on the table. They attended a community event in the morning and will each rest at home in the evening. Tomorrow the teacher will come to the library to look at the report.',
('图书馆的报告任务。','A report task at the library.'),('小林和小王怎样完成报告？','How do Xiaolin and Xiaowang complete the report?'),[('两人合作做同一份。','They cooperate on the same report.'),('每人各自做一份。','Each makes a separate report.'),('只是小林做一份。','Only Xiaolin makes a report.')],
'小林和小王在图书馆共同完成一份报告',('共同表示两人合作完成同一任务。','共同 indicates joint contributions to the same task; separate reports or one person working alone do not satisfy that meaning.'),
('班级需要一张海报。你和朋友合作。','The class needs one poster. You and a friend will cooperate.'),('用共同完成说出你和朋友的计划。','Use 共同完成 to state your plan with your friend.'),'我们有一个计划。','我和朋友共同完成一张海报。','My friend and I will jointly complete a poster.',
'我和朋友完成共同一张海报。','我和朋友共同完成一张海报。',
'社区需要一项环境调查。用共同完成写出你和姐姐的计划，并说明合作的理由。','The community needs an environmental survey. Use 共同完成 to write your plan with your sister and explain your reason for cooperating.',
'我和姐姐共同完成一项环境调查，因为任务需要两人分工。','My sister and I will jointly complete an environmental survey because the task needs two people to divide the work.',
'The because clause justifies cooperating on the survey: the task needs a division of work between two people. Target usage is jointly completing a single survey, not parallel unrelated work.')
C['e000662']=(
'爷爷从事农业，每天种水稻。','种植农作物等工作的领域。','农业 is agriculture or farming as a field of work. In 从事农业, 从事 means to work in a field; 农业 is not the individual farmer, a farm, or a crop.',
'村里今天有一个交流活动。叔叔从事农业，每天在田里工作。小林准备问他几个问题，了解他的生活。下午大家在学校会面，桌子上有茶和纸。',
'There is an exchange event in the village today. My uncle works in agriculture and works in the fields every day. Xiaolin is preparing to ask him a few questions to learn about his life. In the afternoon everyone meets at the school; there is tea and paper on the table.',
('村里的职业交流。','An exchange about occupations in a village.'),('叔叔的工作是什么？','What kind of work does the uncle do?'),[('种植农作物。','Cultivating crops.'),('在商店卖衣服。','Selling clothes in a shop.'),('在医院照顾病人。','Caring for patients in a hospital.')],
'叔叔从事农业',('农业是种植农作物等工作的领域。','农业 names farming as a field of work, so crop cultivation matches; clothing retail and hospital care do not.'),
('你在课程报名时介绍妈妈。妈妈每天种菜。','At course registration, introduce your mother, who grows vegetables every day.'),('用从事农业说明妈妈的工作。','Use 从事农业 to describe your mother’s field of work.'),'我介绍妈妈的工作。','妈妈从事农业，每天种菜。','My mother works in agriculture and grows vegetables every day.',
'妈妈农业从事。','妈妈从事农业。',
'记者需要了解种水稻的生活。爸爸每天种水稻。用从事农业写出邀请爸爸的建议，并说明理由。','A reporter wants to learn about life growing rice. Your father grows rice daily. Use 从事农业 to suggest inviting your father, and explain why he is a suitable guest.',
'我建议邀请爸爸，因为他从事农业，了解种水稻的生活。','I suggest inviting my father because he works in agriculture and understands life growing rice.',
'The because clause supports inviting the father as a guest on rice growing: his agricultural work gives relevant firsthand understanding.')
C['e000663']=(
'姐姐的力量很大，能推重石头。','人身体的力气。','力量 here is bodily strength, a person’s capacity to exert physical force. In 人的力量很大, 大 describes strength, not body size, and does not itself guarantee success in an attempted action.',
'今天下午，小陈来活动室搬箱子。老师说小陈的力量很大。桌子旁边有两个重箱子，门口有纸和笔。小王先看房间的地图，再和老师讨论安排。',
'This afternoon Xiaochen comes to the activity room to move boxes. The teacher says Xiaochen has great physical strength. There are two heavy boxes beside the table and paper and pens at the entrance. Xiaowang first looks at the room map, then discusses arrangements with the teacher.',
('活动室搬箱子的安排。','Arranging to move boxes in an activity room.'),('老师说明小陈什么？','What does the teacher say about Xiaochen?'),[('他能出很大的力。','He can exert great bodily force.'),('他的个子很高。','He is very tall.'),('他的声音很响。','He has a very loud voice.')],
'小陈的力量很大',('力量说明身体的力气，不是个子或声音。','力量 refers to physical strength, rather than height or voice volume. Having great strength does not by itself guarantee that the boxes were moved.'),
('你在公园看哥哥推重石头。','In the park, you watch your older brother push a heavy stone.'),('用力量很大说明哥哥的身体。','Use 力量很大 to describe your older brother’s physical strength.'),'我说说哥哥。','哥哥的力量很大，能推重石头。','My older brother has great physical strength and can push heavy stones.',
'哥哥的很大力量。','哥哥的力量很大。',
'运动会需要一位队员举重木头。姐姐每天训练。用力量很大写出选择姐姐的建议，并说明理由。','The sports meet needs a team member to lift heavy timber. Your sister trains every day. Use 力量很大 to recommend choosing your sister and explain your reason for choosing her.',
'我建议选择姐姐，因为她每天训练，力量很大，能抬重木头。','I suggest choosing my sister because she trains every day, has great physical strength, and can lift heavy timber.',
'The because clause justifies choosing the sister for timber lifting through her training, physical strength, and lifting capacity. It does not claim an actual event has already succeeded.')
C['e000665']=(
'我们小组的实验取得成功。','获得成功的结果。','取得 is a transitive verb meaning achieve in the selected collocation 取得成功. 成功 is the noun success. The construction says the undertaking attains success; merely trying does not suffice.',
'小林和朋友准备社区演出，每天晚上都排练。今天老师在学校说他们的演出取得成功。明天下午大家在公园会面，讨论下周的活动，再看照片。',
'Xiaolin and friends prepare a community performance and rehearse every evening. Today at school the teacher says their performance achieved success. Tomorrow afternoon everyone will meet in the park, discuss next week’s event, and then look at photographs.',
('社区演出的消息。','News about a community performance.'),('老师说演出的结果怎样？','What result does the teacher report for the performance?'),[('结果是好的。','It had a successful outcome.'),('结果是失败。','It ended in failure.'),('只是开始准备。','Preparation has only begun.')],
'他们的演出取得成功',('取得成功表示获得成功的结果，不只是努力。','取得成功 reports attaining a successful outcome, rather than failure or merely beginning preparations.'),
('朋友完成一个机器测试，结果很好。你向老师介绍。','Your friend has finished a machine test with a good result. Tell the teacher about it.'),('用取得成功说明测试结果。','Use 取得成功 to report the test result.'),'老师，我有一个消息。','朋友的机器测试取得成功。','My friend’s machine test achieved success.',
'朋友的测试成功取得。','朋友的测试取得成功。',
'小组的画展结果很好，大家每天认真准备。用取得成功写出画展的结果，并说明成功的理由。','The group’s art exhibition had a good outcome, and everyone prepared carefully every day. Use 取得成功 to report the exhibition’s outcome and explain the reason for its success.',
'我们小组的画展取得成功，因为大家每天认真准备。','Our group’s art exhibition achieved success because everyone prepared carefully every day.',
'The because clause gives careful daily preparation as the reason for the exhibition’s successful outcome. It supports the same outcome claim requested in both task languages.')
vocab('''怎样|zen3 yang4|how
几个|ji3 ge5|a few
大家|da4 jia1|everyone
茶|cha2|tea
时|shi2|when
先|xian1|first
向|xiang4|to
小组的|xiao3 zu3 de5|the group's''')
if __name__=='__main__':
 R=[]
 for e in ['e000661','e000662','e000663','e000665']:R.append(build(e,C[e]))
 # Include the already streamed selected audit pack without rewriting its consumed bytes.
 path=OUT/'e000664-semantic-r2.json';R.insert(0,{'entry_id':'e000664','semantic_path':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'mechanical_check':'starter.assemble in memory passed','scenarios':{'introduction':'Li retired principal introduced independently','receptive':'Wang visiting a school-history event','speaking':'Chen identified in an old photograph at home','writing':'Suggest Zhang as newspaper interview guest'},'target_dependency':'Former principal office holder versus merely former student or teacher; retirement establishes ended tenure but does not itself establish which former school role.','family_comparison':'All six pairs compared: introduction is a biographical example, receptive is a school-history visit, speaking identifies a home photograph, writing selects a newspaper interview guest. Writing and receptive share school background but not event, task, person, or communicative purpose. No common story or outcome; only selected former-role meaning recurs.','uncertainties':[]})
 hand={'job_id':p['job_id'],'author_identity':p['worker_identity'],'actual_model':None,'release_commit':p['release_commit'],'profile':p['profile'],'selected_outputs':R,'failed_drafts':[{'path':str((OUT/'e000664-semantic.json').relative_to(ROOT)),'reason':'Canonical speaking/writing text mismatch in mechanical assembly; retained unchanged. Superseded by selected e000664-semantic-r2.json.'}],'review_status':'Authoring and mechanical assembly only; independent review pending. No self-approval.','unresolved_issues':[],'written_exposure_metadata':'Required receptive attempt withholds answer-equivalent translation, target gloss/support annotations and explanations until submission. Optional assisted practice labeled. Renderer enforcement was not inspected.','quantity':{'objectives':5,'semantic_packs':5,'records':25,'unique_receptive_passages':5},'family_comparison_scope':'Each entry compares all four concrete contexts; listening/reading share only the reserved receptive family. No cross-entry narrative reused.','model_identity_note':'Actual model identity unavailable; null retained.'}
 hp=ROOT/p['handoff_path'];assert not hp.exists();hp.write_text(json.dumps(hand,ensure_ascii=False,indent=2)+'\n');print('HANDOFF',str(hp.relative_to(ROOT)),hashlib.sha256(hp.read_bytes()).hexdigest())
