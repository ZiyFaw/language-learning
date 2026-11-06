import json,sys,re,hashlib,copy
from pathlib import Path
ROOT=Path.cwd(); sys.path.insert(0,str(ROOT/'content/production/starter')); import starter,field_coverage
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'
P=json.load(open(BASE/'packets/AUTH-616-618-v2.json')); OWN=BASE/'authors/AUTH-616-618-v2'
# Every lexical annotation below is author selected for these contexts. No lookup or fallback.
DATA='''
该|gai1|that
用户|yong4 hu4|user of the service
确定|que4 ding4|settle a choice
解释|jie3 shi4|explain the meaning of
我|wo3|I
你|ni3|you
他|ta1|he
是|shi4|am/is
的|de5|of; association marker
词典|ci2 dian3|dictionary
应用|ying4 yong4|app
每天|mei3 tian1|every day
查|cha2|look up
词|ci2|word
使用|shi3 yong4|use
数字|shu4 zi4|digital
服务|fu2 wu4|service
人|ren2|person
小林|xiao3 lin2|Xiaolin
来电|lai2 dian4|incoming call
客服|ke4 fu2|support agent
您好|nin2 hao3|hello (polite)
这里|zhe4 li3|here
时刻表|shi2 ke4 biao3|timetable
平台|ping2 tai2|platform
请问|qing3 wen4|may I ask
哪位|na3 wei4|who (polite)
你好|ni3 hao3|hello
想|xiang3|would like to
问|wen4|ask about
车站|che1 zhan4|station
名称|ming2 cheng1|name
页面|ye4 mian4|page
今天|jin1 tian1|today
下午|xia4 wu3|afternoon
有|you3|there is/have
空|kong4|free time
现在|xian4 zai4|now
方便|fang1 bian4|convenient
吗|ma5|question particle
在|zai4|at
这次|zhe4 ci4|this time
通话|tong1 hua4|call
中|zhong1|in
说明|shuo1 ming2|state
什么|shen2 me5|what
关系|guan1 xi5|relationship
接受|jie1 shou4|receive
提供|ti2 gong1|provide
出售|chu1 shou4|sell
表示|biao3 shi4|indicates
不是|bu4 shi4|is not
销售|xiao1 shou4|sales
身份|shen1 fen4|role
分账|fen1 zhang4|shared-expense
记录|ji4 lu4|record
没有|mei2 you3|has not
显示|xian3 shi4|appear on screen
联系|lian2 xi4|contact
帮助|bang1 zhu4|help
说|shuo1|say
并|bing4|and
请求|qing3 qiu2|request
检查|jian3 cha2|check
请|qing3|please (request)
少|shao3|missing
阅读|yue4 du2|reading
反馈|fan3 kui4|feedback
文字|wen2 zi4|text
太|tai4|too
小|xiao3|small
建议|jian4 yi4|suggest
放大|fang4 da4|enlarge
因为|yin1 wei4|because
难读|nan2 du2|hard to read
写|xie3|write
用|yong4|use
和|he2|and
理由|li3 you2|reason
排练|pai2 lian4|rehearsal
时间|shi2 jian1|time
再|zai4|then
订|ding4|reserve
房间|fang2 jian1|room
从|cong2|from
选择|xuan3 ze2|choose
做出|zuo4 chu1|make
决定|jue2 ding4|decision
诊所|zhen3 suo3|clinic
预约|yu4 yue1|appointment
还|hai2|still
没|mei2|has not
安排|an1 pai2|arrange
上午|shang4 wu3|morning
都|dou1|both/all
可以|ke3 yi3|possible
刚才|gang1 cai2|just now
了|le5|completed-action marker
好|hao3|okay
谢谢|xie4 xie5|thank you
明天|ming2 tian1|tomorrow
来|lai2|come
带|dai4|bring
卡|ka3|card
工作人员|gong1 zuo4 ren2 yuan2|staff member
做|zuo4|do
哪种|na3 zhong3|which kind of
工作|gong1 zuo4|work
选定|xuan3 ding4|settle on
商量|shang1 liang5|discuss
可能|ke3 neng2|possible
核对|he2 dui4|verify
原来|yuan2 lai2|previous
要求|yao1 qiu2|request
同事|tong2 shi4|colleague
设备|she4 bei4|equipment
测试|ce4 shi4|test
以后|yi3 hou4|afterwards
发|fa1|send
邀请|yao1 qing3|invitations
协调员|xie2 tiao2 yuan2|coordinator
主动|zhu3 dong4|proactively
开口|kai1 kou3|start speaking
说出|shuo1 chu1|say explicitly
活动|huo2 dong4|event
时段|shi2 duan4|time slot
简报会|jian3 bao4 hui4|briefing
志愿者|zhi4 yuan4 zhe3|volunteer
值班|zhi2 ban1|be on duty
之前|zhi1 qian2|before
组织者|zu3 zhi1 zhe3|organizer
博物馆|bo2 wu4 guan3|museum
告示|gao4 shi4|notice
老师|lao3 shi1|instructor
这个|zhe4 ge5|this
词语|ci2 yu3|word
意思|yi4 si5|meaning
清楚|qing1 chu5|clear
新|xin1|new
员工|yuan2 gong1|worker
任务|ren4 wu4|task
便条|bian4 tiao2|note
上|shang4|on
不|bu4|not
认识|ren4 shi5|recognize
那个|na4 ge5|that
旁边|pang2 bian1|beside
名字|ming2 zi5|name
日期|ri4 qi1|date
笔|bi3|pen
也|ye3|also
桌上|zhuo1 shang4|on the table
两人|liang3 ren2|the two people
坐|zuo4|sit
一起|yi4 qi3|together
做了|zuo4 le5|did
哪件事|na3 jian4 shi4|which action
讲|jiang3|tell
抄写|chao1 xie3|copy in writing
读出|du2 chu1|read aloud
声音|sheng1 yin1|sound
图书馆|tu2 shu1 guan3|library
实习生|shi2 xi2 sheng1|trainee
书|shu1|book
标签|biao1 qian1|label
分类|fen1 lei4|sort into categories
前|qian2|before
伙伴|huo3 ban4|partner
帮忙|bang1 mang2|help
礼貌|li3 mao4|polite
表格|biao3 ge2|form
编辑|bian1 ji2|editor
发布|fa1 bu4|release
读者|du2 zhe3|readers
可能不懂|ke3 neng2 bu4 dong3|may not understand
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
问题|wen4 ti2|question
读|du2|read
短文|duan3 wen2|short passage
学习|xue2 xi2|study
例句|li4 ju4|example sentence
练习|lian4 xi2|practice
口语|kou3 yu3|speaking
完成|wan2 cheng2|complete
任务中|ren4 wu4 zhong1|in the task
需要|xu1 yao4|need
词义|ci2 yi4|word meaning
'''
M={}
for line in DATA.strip().splitlines():
 w,p,g=line.split('|'); M[w]=(p,g)
def seg(s,e):
 out=[]; pos=0
 while pos<len(s):
  if s[pos].isspace():pos+=1;continue
  hits=[w for w in M if s.startswith(w,pos)]
  if hits:
   w=max(hits,key=len);p,g=M[w];out.append(dict(surface=w,pinyin=p,gloss=g,entry_id=e if w==TARGETS[e] else None));pos+=len(w)
  elif not s[pos].isalnum():out.append(dict(surface=s[pos],pinyin=None,gloss=None,entry_id=None));pos+=1
  else:raise ValueError('missing contextual annotation '+s[pos:]+' IN '+s)
 return out
TARGETS={'e000616':'用户','e000617':'确定','e000618':'解释'}
def bi(z,e):return {'zh':z,'en':e}
def py(s,e):return ' '.join(t['pinyin'] if t['pinyin'] else t['surface'] for t in seg(s,e))
def item(text,ins,pay,gram):return dict(text=text,instructions=ins,payload=pay,grammar_prerequisites=gram)
def intro(e,meaning,ex,en,explain,notes):
 return item(ex,bi('学习例句。','Study the example.'),dict(explanation_en=explain,meaning_zh=meaning,example=dict(zh=ex,en=en,pinyin=py(ex,e)),usage_notes=notes,pronunciation_notes='Use the frozen full-tone numbered reading.'),['g-svo','g-shi','g-possessive-de','g-time-before-verb'])
def recept(e,turns,scenario,q,opts,answer,quote,explain,translation,gram):
 text='\n'.join(t[1] for t in turns)
 question=dict(id='q1',prompt=q,options=[dict(id=x,text=y) for x,y in zip('ABC',opts)],answer=answer,explanation=explain,evidence_quote=quote,target_dependent=True)
 common=dict(scenario=scenario,questions=[question],pinyin=py(text,e),translation_en=translation)
 r={}
 for k in ['listening','reading']:
  pay=copy.deepcopy(common)
  if k=='listening':pay.update(speakers=[dict(id=x,role='caller' if x=='s1' else 'respondent') for x in dict(turns)],turns=[dict(speaker=x,text=y) for x,y in turns],delivery_notes='Natural clear speech; short pauses at sentence boundaries.',pronunciation_notes='Retain the target citation reading.',rate_han_per_minute=180,estimated_seconds=0,audio_status='not_produced')
  r[k]=item(text,P['receptive_directions'][k],pay,gram)
 return r
def speaking(e,sc,goal,opening,ex,en,mistake,correction,gram):
 return item(ex,bi('练习口语。','Rehearse aloud.'),dict(scenario=sc,goal=goal,opening=opening,example_response=dict(zh=ex,en=en,pinyin=py(ex,e)),reference_visibility='post_submission_only',completion_protocol='rehearsal_only',common_mistakes=[dict(mistake=mistake,correction=correction)]),gram)
def writing(e,task,expect,ref,construction,gram):
 return item(ref,bi('完成任务。','Complete the task.'),dict(task=task,target_construction=construction,expectations=expect,content_guidance={'0':'No required reason, or the response does not address the task.','1':'Relevant request with a stated but thin reason, or an incomplete required content element.','2':'All requested content is supplied with a clear relevant reason.'},usage_guidance={'0':'Target absent or used outside its selected meaning/pattern.','1':'Target meaning is recoverable but the required construction has an error.','2':'Target is accurate in the selected construction.'},reference_response=ref,reference_explanation='The response uses the selected target construction, makes the requested recommendation and provides a concrete reason.',acceptable_variation=['Other clear wording of the same recommendation and a relevant reason is acceptable.'],common_failures=['Missing reason scores content 0; a thin stated reason can score 1.','Omitting the target or replacing its required construction loses target-usage credit.'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'),gram)
S={}
e='e000616'
s={ 'introduction':intro(e,'使用数字服务的人。','我是词典应用的用户，每天查词。','I am a user of a dictionary app; I look up words every day.','用户 names a person by their use of a digital service. Payment or ownership is not implied.',['Use the identification pattern: person + 是 + service + 的用户.'])}
s.update(recept(e,[('s1','您好，这里是时刻表平台客服。请问哪位？'),('s2','你好，我是时刻表平台的用户小林。我想问车站名称页面。今天下午有空，现在方便吗？')],bi('时刻表平台来电。','A call to a timetable platform.'),bi('小林在这次通话中说明什么关系？','Which relationship does Xiaolin identify in this call?'),[bi('小林接受时刻表平台的服务。','Xiaolin receives the timetable platform’s service.'),bi('小林提供时刻表平台的服务。','Xiaolin provides the timetable platform’s service.'),bi('小林出售时刻表平台的服务。','Xiaolin sells the timetable platform’s service.')],'A','我是时刻表平台的用户小林。',bi('用户表示接受服务的身份。','用户 identifies the service-use role in this exchange, without saying whether Xiaolin pays.'),'Hello, this is timetable-platform support. Who is calling? Hello, I am Xiaolin, a user of the timetable platform. I want to ask about the station-name page. I have time this afternoon; is now convenient?',['g-shi','g-possessive-de','g-svo','g-you','g-question-word','g-question-ma','g-time-before-verb','g-location-zai']))
s['speaking']=speaking(e,bi('你是分账应用的用户。记录没有显示。联系该应用客服。','You use a shared-expense app. A record has not appeared. Contact that app’s support.'),bi('用用户说明身份，并请求检查记录。','Use 用户 to identify your relationship to the app, and ask support to check the record.'),bi('主动开口，说明身份并请求帮助。','Start the call by identifying your role and requesting help.'),'你好，我是分账应用的用户。记录没有显示，请检查。','Hello, I am a user of the shared-expense app. A record has not appeared; please check.','我是分账应用用户。','我是分账应用的用户。',['g-shi','g-possessive-de','g-svo','g-negation-mei'])
s['writing']=writing(e,bi('你写阅读平台反馈。用“我是阅读平台的用户”说明身份，建议放大文字，并写理由：文字太小，难读。','Write feedback to a reading platform. Identify yourself with 我是阅读平台的用户, recommend larger text, and give the reason: the text is too small and hard to read.'),bi('写身份、建议和理由。','Include your user identity, recommendation and reason.'),'我是阅读平台的用户。建议放大文字，因为文字太小，难读。','person + 是 + service + 的用户',['g-shi','g-possessive-de','g-svo','g-reason-yinwei'])
S[e]=s
e='e000617'
s={'introduction':intro(e,'从选择中做出决定。','我确定排练时间，再订房间。','I settle the rehearsal time, then reserve a room.','确定 here means to settle an open choice of event time, with that time as its explicit object.',['This decision verb does not mean merely checking a previously fixed time.'])}
s.update(recept(e,[('s1','诊所预约还没安排。我上午、下午都可以。'),('s2','我刚才确定了预约时间。'),('s1','好，谢谢。明天上午我来诊所，我带卡。现在我有空，你有时间吗？')],bi('诊所安排预约。','Scheduling a clinic appointment.'),bi('工作人员刚才做哪种工作？','What kind of scheduling action did the staff member just perform?'),[bi('商量可能的预约时间。','Discussed possible appointment times.'),bi('核对原来的预约时间。','Checked a previously arranged appointment time.'),bi('选定预约时间。','Settled the choice of appointment time.')],'C','我刚才确定了预约时间。',bi('确定表示从选择中做出决定。','确定 describes settling the open time choice; 刚才 and 了 locate the completed act, but do not distinguish deciding from discussing or checking.'),'The clinic appointment has not yet been arranged. Either morning or afternoon works for me. I just settled the appointment time. Okay, thank you. I will come to the clinic tomorrow morning and bring my card. I have free time now; do you have time?',['g-svo','g-time-before-verb','g-negation-mei','g-modal-hui','g-aspect-le','g-you','g-question-ma']))
s['speaking']=speaking(e,bi('你是协调员。设备测试时间还没安排。你需要同事确定时间，以后发邀请。','You coordinate a team. The equipment-test time is still open. Ask a colleague to settle it so you can send invitations afterwards.'),bi('请求同事确定设备测试时间。','Ask the colleague to settle the equipment-test time, using 确定 with the explicit event-time object.'),bi('主动开口，说出活动和要求。','Start by naming the event and asking for the time decision.'),'请确定设备测试时间，我以后发邀请。','Please settle the equipment-test time; I will send invitations afterwards.','请确定设备测试。','请确定设备测试时间。',['g-svo','g-time-before-verb','g-negation-mei'])
s['writing']=writing(e,bi('你是志愿者，下午值班。写建议：请组织者确定简报会时间，并写理由：你下午值班。用确定和活动时间。','You are a volunteer on duty in the afternoon. Write a recommendation asking the organizer to settle the briefing time, and give your afternoon shift as the reason. Use 确定 with the event-time object.'),bi('写确定简报会时间的建议和理由。','Include the request to settle the briefing time and a reason.'),'请确定简报会时间，因为我下午值班。','确定 + explicit event-time noun phrase',['g-svo','g-time-before-verb','g-reason-yinwei'])
S[e]=s
e='e000618'
s={'introduction':intro(e,'讲清楚词语的意思。','老师解释博物馆告示上的这个词。','The instructor explains this word on the museum notice.','解释 here means to clarify what a word means. The object is a word-denoting noun phrase.',['Explaining does not guarantee that the listener understands; it need not be a translation.'])}
s.update(recept(e,[('s1','我是新员工。任务便条上有这个词，我不认识。今天同事解释这个词。那个词旁边有名字和日期，笔也在桌上。两人现在坐在一起。')],bi('新员工读任务便条。','A new worker reads a task note.'),bi('同事做了哪件事？','What did the colleague do with the word?'),[bi('讲这个词的意思。','Clarified what the word means.'),bi('抄写这个词。','Copied the word in writing.'),bi('读出这个词的声音。','Repeated the sound of the word.')],'A','同事解释这个词。',bi('解释表示讲清楚词义。','解释 supplies the meaning-clarification action; the passage gives no definition or claim that understanding succeeded.'),'I am a new worker. There is this word on the task note, and I do not recognize it. Today the colleague explains this word. Beside that word are a name and date; a pen is on the table too. The two people are sitting together now.',['g-svo','g-shi','g-you','g-negation-bu','g-location-zai','g-time-before-verb','g-possessive-de','g-aspect-le','g-question-word']))
s['speaking']=speaking(e,bi('你是图书馆实习生。书标签上有不认识的词。分类前，请伙伴帮忙。','You are a library trainee. You do not recognize a word on a book label. Ask your partner for help before sorting the books.'),bi('用请和解释，请求伙伴解释这个词。','Use 请 and 解释 to ask your partner to explain this word, with a simple verb-object request.'),bi('主动开口，礼貌请求帮助。','Begin with a polite request for clarification.'),'请解释书标签上的这个词。','Please explain this word on the book label.','请解释。','请解释书标签上的这个词。',['g-svo','g-shi','g-you','g-negation-bu','g-possessive-de'])
s['writing']=writing(e,bi('表格发布前，你写建议。用解释，请编辑解释表格上的这个词，并写理由：读者可能不懂。','Before a form is released, write a recommendation. Use 解释 to ask the editor to explain this word on the form and give the reason that readers may not understand it.'),bi('写解释这个词的建议和理由。','Include a recommendation to explain the word and a relevant reader-focused reason.'),'请解释表格上的这个词，因为读者可能不懂。','解释 + word-denoting noun phrase',['g-svo','g-possessive-de','g-reason-yinwei','g-negation-bu'])
S[e]=s
# Explicit task-form qualifications: corrections do not invent grammatical prohibitions.
S['e000616']['speaking']['payload']['common_mistakes'][0]['note_en']='Omitting 的 can be natural in some compact noun phrases. This correction practises the frozen explicit 是 + service + 的用户 form; it is not a universal ungrammaticality claim.'
S['e000617']['speaking']['payload']['common_mistakes'][0]['note_en']='The shorter request leaves the intended time object unstated and can suggest deciding the test itself. Name the event time for this task.'
S['e000618']['speaking']['payload']['common_mistakes'][0]['note_en']='请解释 can be grammatical with a recoverable object. This task deliberately practises an explicit word-denoting object; the correction meets that form requirement.'
if __name__=='__main__':
 for it in P['items']:
  e=it['entry_id']; semantic=S[e]
  for k,v in semantic.items():
   v['segments']=seg(v['text'],e)
   v['field_segments']=[dict(path=p,segments=seg(t,e)) for p,t in field_coverage.discover_fields(v)]
  path=OWN/(e+'-semantic.json')
  if not path.exists():starter.save(path,semantic)
  saved=starter.read(path)
  assert saved==semantic,'sealed bytes differ'
  b=starter.assemble(it['objective'],it['job'],saved)
  print(e,starter.file_hash(path),'Han',b['assets'][0]['difficulty']['han_characters'],'fields',sum(len(a['field_annotations']) for a in b['assets']))
