import json,sys,copy,re,hashlib
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41');sys.path.insert(0,str(ROOT/'content/production/starter'));import starter
R=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'
P=json.loads((R/'packets/AUTH-647-648-v2.json').read_text());O=R/'authors/AUTH-647-648-v2'
def b(zh,en):return dict(zh=zh,en=en)
def item(text,instructions,payload,g):return dict(text=text,instructions=instructions,payload=payload,grammar_prerequisites=g)
def intro(text,meaning,ex,en,py,notes,g):return item(text,b('看例句，学习词义。','Read the example and learn the meaning.'),dict(explanation_en=ex,meaning_zh=meaning,example=dict(zh=text,en=en,pinyin=py),usage_notes=notes,pronunciation_notes='Use the exact numbered citation reading; contextual support is scaffolded separately.'),g)
def speak(text,scenario,goal,opening,en,py,mistake,g):return item(text,b('回答同伴。','Answer your companion.'),dict(scenario=scenario,goal=goal,opening=opening,example_response=dict(zh=text,en=en,pinyin=py),reference_visibility='post_submission_only',common_mistakes=[dict(mistake=mistake,correction=text)],completion_protocol='rehearsal_only',error_explanation_en='The mistake inserts identification 是 into this locative/time-modifier practice frame. Use the supplied correction.'),g)
def write(text,task,construction,expectation,exp,g):return item(text,b('写短回复，说明理由。','Write a short reply and give a reason.'),dict(task=task,target_construction=construction,expectations=expectation,content_guidance={'0':'No relevant response or missing required reason.','1':'Relevant response with a thin reason, or another required content detail missing.','2':'All requested facts and a clear supplied practical reason.'},usage_guidance={'0':'Target absent or meaning/frame incorrect.','1':'Target meaning recoverable with a local construction error.','2':'Correct target meaning and selected construction, independently of reason presence, position or because-clause accuracy.'},reference_response=text,reference_explanation=exp,acceptable_variation=['Equivalent short phrasing with the same target frame and a reason supporting the requested decision.'],common_failures=['Omitting the reason gives content 0; correct target usage can still receive usage 2.'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'),g)
def receptive(text,scenario,prompt,opts,key,expl,quote,py,en,g):
 q=dict(id='q1',prompt=prompt,options=[dict(id=k,text=v) for k,v in zip('ABC',opts)],answer=key,explanation=expl,evidence_quote=quote,target_dependent=True)
 base=dict(scenario=scenario,questions=[q],pinyin=py,translation_en=en,exposure_metadata={'required_attempt':'unassisted','pre_submission_visible':['passage or script audio','scenario','question','options','non-target contextual scaffolds'], 'post_submission_only':['passage translation','target gloss and target annotation','explanation','answer','evidence'],'pinyin_visibility':'post_submission_only','optional_assisted_view':'Label assisted if target gloss or answer-equivalent translation is revealed.','runtime_enforcement_verified':False})
 out={}
 for kind in ['listening','reading']:
  p=copy.deepcopy(base)
  if kind=='listening':p.update(speakers=[dict(id='s1',role='Colleague giving a neutral information message')],delivery_notes='One speaker; stable perspective; neutral delivery.',turns=[dict(speaker='s1',text=text)],pronunciation_notes='Use the authored pinyin; no audio has been produced.')
  out[kind]=item(text,P['receptive_directions'][kind],p,g)
 return out
S={}
g=['g-location-zai'];t='导览书在那里。'
s={'introduction':intro(t,'那里指上下文中明确的另一个地方。','A museum educator points to an identified display table across the gallery. There locates the guidebook at that contextually identified place, separate from the speaker’s here. 在 supplies location, not movement.','The guidebook is there.','dao3 lan3 shu1 zai4 na4 li5',['A concrete referent must be established. Use subject + 在那里; no minimum distance, movement or permanence is asserted.'],g)}
text='我在接待处，给你一份工作说明。我们说的是库房，库房在另一栋楼。清单文件夹在那里。文件夹是蓝色的，封面有白字。说明到此结束。'
s.update(receptive(text,b('同事发来工作说明。','A colleague sends you an operational handover.'),b('文件夹的位置与发信人有什么关系？','What relation does the folder’s location have to the sender?'),[b('文件夹在发信人所在的地方。','The folder is at the sender’s present place.'),b('文件夹在已明确的另一个地方。','The folder is at the other, identified place.'),b('文件夹在未明确的某个地方。','The folder is at some unidentified place.')],'B',b('那里指已明确的库房；“在”说明位置关系。','那里 refers to the identified storage room; 在 supplies the location relation.'),'清单文件夹在那里。','wo3 zai4 jie1 dai4 chu4, gei3 ni3 yi1 fen4 gong1 zuo4 shuo1 ming2. wo3 men5 shuo1 de5 shi4 ku4 fang2, ku4 fang2 zai4 ling4 yi1 dong4 lou2. qing1 dan1 wen2 jian4 jia1 zai4 na4 li5. wen2 jian4 jia1 shi4 lan2 se4 de5, feng1 mian4 you3 bai2 zi4. shuo1 ming2 dao4 ci3 jie2 shu4.','I am at reception, giving you an operational note. We are talking about the storage room, which is in another building. The inventory folder is there. The folder is blue, and the cover has white lettering. This ends the note.',g))
s['speaking']=speak('姐姐在那里。',b('社区节上，同伴找姐姐。你们已谈到远处的服务帐篷，姐姐在服务帐篷。','At a community festival your companion is looking for your older sister. You have identified the help tent away from you; your sister is at the tent.'),b('用姐姐加在那里，告诉同伴位置。','Use 姐姐 + 在那里 to tell your companion her location.'),b('姐姐在哪个地方？','Where is your older sister?'),'My older sister is there.','jie3 jie5 zai4 na4 li5.','姐姐是那里。',g)
s['writing']=write('电钻在那里。因为需要安全检查，暂不外借。',b('你管理工具借用。你和借用人已谈到外面的仓库。电钻在仓库。用电钻加在那里写位置；再说明暂不外借，因为需要安全检查。','You manage tool loans. You and the borrower have identified an offsite depot. The drill is at the depot. Use 电钻 + 在那里 to state its location; then explain that it is temporarily unavailable for loan because it needs a safety inspection.'),'[object] + 在那里',b('写电钻的位置和暂不外借的理由。','Give the drill’s location and the reason for withholding the loan.'),'The drill is there. Because it needs a safety inspection, it is temporarily not available for loan. The reason justifies withholding the loan, not a movement claim.',g+['g-reason-yinwei'])
S['e000647']=s
g=['g-time-before-verb','g-svo'];t='我今年学钢琴。'
s={'introduction':intro(t,'今年指说话时所在的日历年。','A tutor uses an ordinary calendar to explain a learner’s instrument-learning example. 今年 places the activity in the calendar year containing the utterance. It does not itself mark completion, intention or whole-year duration.','I study piano this year.','wo3 jin1 nian2 xue2 gang1 qin2.',['Use subject + 今年 + simple activity predicate. The calendar-year referent follows utterance time; it is not a rolling twelve months.'],g)}
text='这是教师工作信息，供办公室同事阅读。王老师今年教音乐。信息只介绍教师姓名和教学科目，文字没有课程地点，也没有每周上课时间。'
s.update(receptive(text,b('办公室同事收到教师工作信息。以发信时为时间参照。','An office colleague receives a neutral teacher-information message. Use the live message time as the calendar anchor.'),b('王老师教音乐的陈述涉及哪个日历年？','Which calendar year does the statement about Teacher Wang teaching music concern?'),[b('发信时所在的日历年。','The calendar year containing the message time.'),b('发信时所在日历年的前一年。','The calendar year before the one containing the message time.'),b('发信时所在日历年的后一年。','The calendar year after the one containing the message time.')],'A',b('今年指发信时所在的日历年，不表示持续一整年。','今年 selects the calendar year containing the message time; it does not assert whole-year duration.'),'王老师今年教音乐。','zhe4 shi4 jiao4 shi1 gong1 zuo4 xin4 xi1, gong1 ban4 gong1 shi4 tong2 shi4 yue4 du2. wang2 lao3 shi1 jin1 nian2 jiao1 yin1 yue4. xin4 xi1 zhi3 jie4 shao4 jiao4 shi1 xing4 ming2 he2 jiao4 xue2 ke1 mu4, wen2 zi4 mei2 you3 ke4 cheng2 di4 dian3, ye3 mei2 you3 mei3 zhou1 shang4 ke4 shi2 jian1.','This is teacher work information for office colleagues to read. Teacher Wang teaches music this year. The information gives only the teacher’s name and subject; the text gives neither the course location nor the weekly class time.',g))
s['speaking']=speak('我今年学游泳。',b('你和家人谈休闲安排。你的选择是在说话时所在的日历年学游泳。','You discuss leisure commitments with a household partner. Your supplied choice is to learn swimming in the calendar year containing this conversation.'),b('用我加今年加学游泳，告诉家人你的安排。','Use 我 + 今年 + 学游泳 to tell your household partner your commitment.'),b('你学什么？请说明时间。','What do you study? Please state the time.'),'I learn swimming this year.','wo3 jin1 nian2 xue2 you2 yong3.','我是今年学游泳。',g)
s['speaking']['payload']['error_explanation_en']='是 can introduce other constructions in Mandarin; it is unnecessary in this selected plain subject + time + predicate practice frame. This is task-form guidance, not a universal ungrammaticality claim.'
s['writing']=write('我们今年举办读书活动。请提供经费，因为居民需要免费阅读。',b('你代表社区读书组写给资助人。用我们加今年加举办读书活动，说明活动在说话时所在的日历年；再请求经费，并用因为说明请求的理由：居民需要免费阅读。','Write to a funder for a neighborhood reading group. Use 我们 + 今年 + 举办读书活动 to place the activities in the calendar year containing the utterance; then request funding and use 因为 to justify the request: residents need free access to reading.'),'subject + 今年 + simple activity predicate',b('写活动的日历年、经费请求和支持请求的理由。','State the activities’ calendar-year frame, the funding request and a reason supporting the request.'),'We hold reading activities this year. Please provide funding because residents need free access to reading. The because-clause supports the funding request; it does not explain why the year is current.',g+['g-reason-yinwei'])
S['e000648']=s
# Every mapping below is an author-selected contextual scaffold, never dictionary inference.
LEX={}
def lex(rows):
 for row in rows.strip().splitlines():
  a,p,e=row.split('|');LEX[a]=(p,e)
lex('''那里|na4 li5|there, at the contextually identified other place
今年|jin1 nian2|this year, the calendar year containing utterance time
我|wo3|I
我们|wo3 men5|we
在|zai4|at, be located at
是|shi4|is (identification)
的|de5|modifier marker
和|he2|and
因为|yin1 wei4|because
需要|xu1 yao4|need
看|kan4|read; look at
例句|li4 ju4|example sentence
学习|xue2 xi2|learn
词义|ci2 yi4|word meaning
指|zhi3|refers to
上下文|shang4 xia4 wen2|context
中|zhong1|in
明确|ming2 que4|identified; clear
另一个|ling4 yi1 ge4|another
地方|di4 fang5|place
导览书|dao3 lan3 shu1|guidebook
接待处|jie1 dai4 chu4|reception desk
给|gei3|give; to
你|ni3|you
一份|yi1 fen4|one (document)
工作|gong1 zuo4|work
说明|shuo1 ming2|explanation; note
说|shuo1|say; talk about
库房|ku4 fang2|storage room
另一栋|ling4 yi1 dong4|another (building)
楼|lou2|building
清单|qing1 dan1|inventory list
文件夹|wen2 jian4 jia1|folder
蓝色|lan2 se4|blue
封面|feng1 mian4|cover
有|you3|has
白字|bai2 zi4|white lettering
到此结束|dao4 ci3 jie2 shu4|ends here
同事|tong2 shi4|colleague
发来|fa1 lai2|sends to the recipient
位置|wei4 zhi5|location
与|yu3|in relation to
发信人|fa1 xin4 ren2|message sender
什么|shen2 me5|what
关系|guan1 xi5|relation
所在|suo3 zai4|be situated in
已|yi3|already
未|wei4|not yet
某个|mou3 ge4|some unspecified
回答|hui2 da2|answer
同伴|tong2 ban4|companion
姐姐|jie3 jie5|older sister
社区节|she4 qu1 jie2|community festival
上|shang4|at (an event)
找|zhao3|look for
你们|ni3 men5|you (plural)
谈到|tan2 dao4|have discussed
远处|yuan3 chu4|a place away from here
服务帐篷|fu2 wu4 zhang4 peng5|help tent
用|yong4|use
加|jia1|plus
告诉|gao4 su5|tell
哪个|na3 ge4|which
写|xie3|write
短回复|duan3 hui2 fu4|short reply
理由|li3 you2|reason
电钻|dian4 zuan4|electric drill
安全检查|an1 quan2 jian3 cha2|safety inspection
暂不|zan4 bu4|temporarily not
外借|wai4 jie4|lend out
管理|guan3 li3|manage
工具|gong1 ju4|tools
借用|jie4 yong4|borrowing
借用人|jie4 yong4 ren2|borrower
外面|wai4 mian5|outside; offsite here
仓库|cang1 ku4|depot
再|zai4|then
说话时|shuo1 hua4 shi2|at the time of speaking
日历年|ri4 li4 nian2|calendar year
学|xue2|study; learn
钢琴|gang1 qin2|piano
这|zhe4|this
教师|jiao4 shi1|teacher
信息|xin4 xi1|information
供|gong1|for (someone) to use
办公室|ban4 gong1 shi4|office
阅读|yue4 du2|reading; read
王老师|wang2 lao3 shi1|Teacher Wang
教|jiao1|teach
音乐|yin1 yue4|music
只|zhi3|only
介绍|jie4 shao4|introduce; give information about
姓名|xing4 ming2|name
教学|jiao4 xue2|teaching
科目|ke1 mu4|subject
文字|wen2 zi4|text
没有|mei2 you3|does not have
课程|ke4 cheng2|course
地点|di4 dian3|location
也|ye3|also
每周|mei3 zhou1|weekly
上课|shang4 ke4|attend or hold class
时间|shi2 jian1|time
收到|shou1 dao4|receive
陈述|chen2 shu4|statement
涉及|she4 ji2|concerns
发信时|fa1 xin4 shi2|at the time of sending the message
前一年|qian2 yi1 nian2|preceding year
后一年|hou4 yi1 nian2|following year
不表示|bu4 biao3 shi4|does not indicate
持续|chi2 xu4|last for
一整年|yi1 zheng3 nian2|an entire year
家人|jia1 ren2|household member
谈|tan2|discuss
休闲|xiu1 xian2|leisure
安排|an1 pai2|arrangement; commitment
选择|xuan3 ze2|choice
游泳|you2 yong3|swimming
请|qing3|please
代表|dai4 biao3|represent
社区|she4 qu1|neighborhood
读书组|du2 shu1 zu3|reading group
写给|xie3 gei3|write to
资助人|zi1 zhu4 ren2|funder
举办|ju3 ban4|hold (an event)
读书活动|du2 shu1 huo2 dong4|reading activities
活动|huo2 dong4|activities
请求|qing3 qiu2|request
经费|jing1 fei4|funding
并|bing4|and
居民|ju1 min2|residents
免费|mian3 fei4|free of charge
支持|zhi1 chi2|support
提供|ti2 gong1|provide
录音|lu4 yin1|recording
听|ting1|listen to
这个|zhe4 ge4|this
问题|wen4 ti2|question
读|du2|read
短文|duan3 wen2|short passage''')
lex('''以|yi3|use as
为|wei2|as
参照|can1 zhao4|reference
在说话时所在的日历年|zai4 shuo1 hua4 shi2 suo3 zai4 de5 ri4 li4 nian2|in the calendar year containing the utterance''')
def seg(text,eid):
 out=[];i=0;keys=sorted(LEX,key=len,reverse=True)
 while i<len(text):
  c=text[i]
  if c.isspace():i+=1;continue
  if not ('\u3400'<=c<='\u9fff'):
   out.append(dict(surface=c,entry_id=None,gloss=None,pinyin=None));i+=1;continue
  match=next((k for k in keys if text.startswith(k,i)),None)
  if not match:raise ValueError('Missing scaffold: '+text[i:]+' in '+text)
  py,en=LEX[match]
  if match=='和' and '你和家人谈' in text:en='with'
  out.append(dict(surface=match,entry_id=eid if match=={'e000647':'那里','e000648':'今年'}[eid] else None,gloss=en,pinyin=py));i+=len(match)
 return out
if __name__=='__main__':
 pre=[]
 for x in P['items']:
  eid=x['entry_id'];s=S[eid]
  for v in s.values():
   v['segments']=seg(v['text'],eid);v['field_segments']=[dict(path=p,segments=seg(t,eid)) for p,t in starter.field_coverage.discover_fields(v)]
  path=O/(eid+'-semantic-002.json');starter.save(path,s)
  try:
   bundle=starter.assemble(x['objective'],x['job'],s)
   pre.append(dict(entry_id=eid,semantic_path=str(path.relative_to(ROOT)),semantic_sha256=starter.file_hash(path),han_characters=sum('\u3400'<=c<='\u9fff' for c in s['reading']['text']),errors=starter.validate_bundle(bundle),bindings=starter.bindings(bundle)))
  except Exception as exc:
   pre.append(dict(entry_id=eid,error=str(exc)));starter.save(O/'preflight-002.json',pre);raise
 starter.save(O/'preflight-002.json',pre)
 print(json.dumps(pre,ensure_ascii=False,indent=2))
