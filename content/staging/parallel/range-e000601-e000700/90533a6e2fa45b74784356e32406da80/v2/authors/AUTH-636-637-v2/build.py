from pathlib import Path
import sys,json,copy,hashlib,datetime
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41')
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter,field_coverage
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'
OWN=BASE/'authors/AUTH-636-637-v2'
p=json.loads((BASE/'packets/AUTH-636-637-v2.json').read_text())
M={}
def add(rows):
 for row in rows.strip().split('\n'):
  s,py,g=row.split('~'); M[s]=(py,g)
add('''不到~bu4 dao4~less than the stated numerical quantity, strictly below it
儿子~er2 zi5~son, a male child in relation to his parent, including an adult
价格~jia4 ge2~price
三十~san1 shi2~thirty
元~yuan2~yuan, currency unit
这个~zhe4 ge5~this
水杯~shui3 bei1~drinking cup
的~de5~possessive or modifier marker
比~bi3~in comparison with
给定~gei3 ding4~specified
数量~shu4 liang4~quantity
小~xiao3~smaller
不~bu4~not
等于~deng3 yu2~equal to
也~ye3~also
说明~shuo1 ming2~indicate
接近~jie1 jin4~close to
它~ta1~it
活动~huo2 dong4~activity
记录~ji4 lu4~record
放在~fang4 zai4~is placed on or in
桌上~zhuo1 shang4~on the table
今天~jin1 tian1~today
是~shi4~is
画画~hua4 hua4~drawing
地点~di4 dian3~location
东边~dong1 bian5~east side
教室~jiao4 shi4~classroom
写着~xie3 zhe5~has written on it
人数~ren2 shu4~number of people
二十~er4 shi2~twenty
人~ren2~people, headcount unit
请~qing3~please
看~kan4~look at
这一栏~zhe4 yi1 lan2~this column
其他~qi2 ta1~other
内容~nei4 rong2~content
明天~ming2 tian1~tomorrow
再写~zai4 xie3~write later
听~ting1~listen to
录音~lu4 yin1~recording
回答~hui2 da2~answer
问题~wen4 ti2~question
读~du2~read
短文~duan3 wen2~short passage
中~zhong1~in
与~yu3~in relation to
什么~shen2 me5~what
关系~guan1 xi5~relationship
少于~shao3 yu2~fewer than
多于~duo1 yu2~more than
表示~biao3 shi4~indicates
上限~shang4 xian4~upper bound
实际~shi2 ji4~actual
总数~zong3 shu4~total
没有~mei2 you3~does not
给出~gei3 chu1~give
具体~ju4 ti3~exact
接电话~jie1 dian4 hua4~answer the phone
你~ni3~you
需要~xu1 yao4~need
取~qu3~fetch
文件~wen2 jian4~document
来电者~lai2 dian4 zhe3~caller
问~wen4~asks
等待~deng3 dai4~waiting
时间~shi2 jian1~time duration
少~shao3~less
五~wu3~five
分钟~fen1 zhong1~minutes
用~yong4~use
说~shuo1~say
等待时间~deng3 dai4 shi2 jian1~waiting time
不要~bu2 yao4~do not
承诺~cheng2 nuo4~promise
准确~zhun3 que4~exact
多久~duo1 jiu3~how long
我~wo3~I or me
要~yao4~need
等~deng3~wait
建议~jian4 yi4~recommend
邻居~lin2 ju1~neighbor
步行~bu4 xing2~walk
去~qu4~go to
邮局~you2 ju2~post office
路程~lu4 cheng2~route distance
一~yi1~one
公里~gong1 li3~kilometer
喜欢~xi3 huan5~likes
散步~san4 bu4~taking walks
写~xie3~write
便条~bian4 tiao2~short note
并~bing4~and
因为~yin1 wei4~because
解释~jie3 shi4~explain
理由~li3 you2~reason
同时~tong2 shi2~at the same time
距离~ju4 li2~distance
和~he2~and
偏好~pian1 hao4~preference
父母~fu4 mu3~parents
男性~nan2 xing4~male
子女~zi3 nv3~offspring, including adults
可以~ke3 yi3~can
成年~cheng2 nian2~be an adult
陈伟~Chen2 Wei3~Chen Wei, a person's name
我的~wo3 de5~my
资料~zi1 liao4~information sheet
办公室~ban4 gong1 shi4~office
上面~shang4 mian4~on it
林安~Lin2 An1~Lin An, a person's name
周明~Zhou1 Ming2~Zhou Ming, a person's name
还有~hai2 you3~also has
地址~di4 zhi3~address
电话~dian4 hua4~telephone number
先~xian1~first
工作人员~gong1 zuo4 ren2 yuan2~staff member
核对~he2 dui4~check against the record
暂时~zan4 shi2~for now
改~gai3~change
父亲~fu4 qin1~father
兄弟~xiong1 di4~brother
指出~zhi3 chu1~identifies
为~wei2~as
家长~jia1 zhang3~parent
养老院~yang3 lao3 yuan4~care facility
住户~zhu4 hu4~resident
赵平~Zhao4 Ping2~Zhao Ping, a person's name
成年儿子~cheng2 nian2 er2 zi5~adult son
打电话~da3 dian4 hua4~call by phone
确认~que4 ren4~confirm
约定~yue1 ding4~already arranged
接人~jie1 ren2~pickup of a person
安排~an1 pai2~arrangement
身份~shen1 fen4~identity or relationship here
对方~dui4 fang1~the other person
您~nin2~you, polite
请问~qing3 wen4~may I ask
跟~gen1~in relation to
把~ba3~marks the affected object
家庭~jia1 ting2~family
历史~li4 shi3~history
信~xin4~letter
留给~liu2 gei3~save for
刘宁~Liu2 Ning2~Liu Ning, a person's name
他~ta1~he or him
希望~xi1 wang4~hope
了解~liao3 jie3~learn about
这封~zhe4 feng1~this, for a letter
为此~wei4 ci3~for this purpose
写下~xie3 xia4~write down
收信人~shou1 xin4 ren2~intended letter recipient
原因~yuan2 yin1~reason
阅读~yue4 du2~read
例句~li4 ju4~example sentence
练习~lian4 xi2~practice
按~an4~according to
情境~qing2 jing4~situation
作答~zuo4 da2~respond
完成~wan2 cheng2~complete
写作~xie3 zuo4~writing task
小于~xiao3 yu2~less than
数字~shu4 zi4~number
时长~shi2 chang2~duration
估计~gu1 ji4~estimate
只~zhi3~only
''')
# Every pipe-delimited unit below is deliberately selected by the author.
registry={}
def Z(s):
 chunks=s.split('|'); out=''.join(chunks); registry[out]=chunks; return out
def B(zh,en): return {'zh':Z(zh),'en':en}
def seg(text,eid):
 chunks=registry.get(text)
 if chunks is None: raise ValueError('No manual segmentation: '+text)
 result=[]
 for s in chunks:
  if s.isspace(): continue
  if not any(c.isalnum() for c in s): py=g=None
  else:
   if s not in M: raise ValueError('No manual annotation: '+s)
   py,g=M[s]
  target={'e000636':'不到','e000637':'儿子'}[eid]
  result.append(dict(surface=s,pinyin=py,gloss=g,entry_id=eid if s==target else None))
 return result
def instr(): return B('按|情境|作答|。','Respond according to the situation.')
def intro(text,meaning,en,py,tr,notes,pron,grammar):
 return dict(text=Z(text),instructions=B('阅读|例句|。','Read the example sentence.'),payload=dict(explanation_en=en,meaning_zh=Z(meaning),example={'zh':Z(text),'pinyin':py,'en':tr},usage_notes=notes,pronunciation_notes=pron),grammar_prerequisites=grammar)
def receptive(text,scenario,question,opts,key,explanation,evidence,py,tr,pron,grammar):
 q=dict(id='q1',prompt=question,options=[dict(id=i,text=t) for i,t in zip('ABC',opts)],answer=key,explanation=explanation,evidence_quote=evidence,target_dependent=True)
 payload=dict(scenario=scenario,questions=[q],pinyin=py,translation_en=tr,support_display_policy='Before submission show only non-target contextual scaffolds and bilingual question/options. Target-token gloss, full passage translation, key, explanation and evidence are post_submission_only; revealing any is assistance, not fresh independent evidence.')
 li=dict(text=Z(text),instructions=p['receptive_directions']['listening'],payload={**copy.deepcopy(payload),'speakers':[{'id':'n','role':'neutral record reader'}],'turns':[{'speaker':'n','text':Z(text)}],'delivery_notes':'Read neutrally, without emphasis that cues an option. Written script only.','pronunciation_notes':pron},grammar_prerequisites=grammar)
 re=dict(text=Z(text),instructions=p['receptive_directions']['reading'],payload=copy.deepcopy(payload),grammar_prerequisites=grammar)
 Z('听|录音|，|回答|这个|问题|。'); Z('读|短文|，|回答|这个|问题|。')
 return li,re
def speaking(scenario,goal,opening,text,py,tr,mistake,correction,grammar):
 return dict(text=Z(text),instructions=instr(),payload=dict(scenario=scenario,goal=goal,opening=opening,example_response=dict(zh=Z(text),pinyin=py,en=tr),reference_visibility='post_submission_only',common_mistakes=[{'mistake':Z(mistake),'correction':Z(correction)}],completion_protocol='rehearsal_only'),grammar_prerequisites=grammar)
def writing(task,expect,text,tr,construction,explanation,usage,grammar):
 return dict(text=Z(text),instructions=B('完成|写作|练习|。','Complete the writing task.'),payload=dict(task=task,target_construction=construction,expectations=expect,content_guidance={'0':'No required reason, or irrelevant response.','1':'A relevant response with a stated but thin reason or incomplete supplied facts.','2':'Addresses the recipient or recommendation and supplies the requested reason with the relevant supplied facts.'},usage_guidance=usage,reference_response=Z(text),reference_translation_en=tr,reference_explanation=explanation,acceptable_variation=['A change in clause order is acceptable if the same target construction, referent direction, and reason scope remain clear.'],common_failures=['Omitting the required reason gives content 0. A thin stated reason may receive content 1; score target usage separately.'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'),grammar_prerequisites=grammar)
S={}
s={}
s['introduction']=intro('这个|水杯|的|价格|不到|三十|元|。','比|给定|数量|小|，|不|等于|它|，|也|不|说明|接近|它|。','A shopper describes a cup price: quantitative bu dao means strictly less than a stated numerical quantity. It excludes equality and gives neither an exact price nor a claim that the price is close to the threshold.','zhe4 ge5 shui3 bei1 de5 jia4 ge2 bu4 dao4 san1 shi2 yuan2','This drinking cup costs less than thirty yuan.',['Use explicit measured subject + bu dao + positive number + unit. Here the subject is the cup price and yuan is the currency unit. Do not insert a copula. This selected use does not itself mean cheap or insufficient.'],['Citation bu4 dao4; in connected speech, bu before fourth-tone dao commonly sounds bu2. The mapped reading remains bu4 dao4.'],['g-possessive-de'])
text='活动|记录|放在|桌上|。|今天|的|活动|是|画画|，|地点|是|东边|的|教室|。|记录|写着|：|人数|不到|二十|人|。|请|看|人数|这一栏|，|其他|内容|明天|再写|。'
s['listening'],s['reading']=receptive(text,B('活动|记录|。','An activity record.'),B('记录|中|的|人数|与|二十|人|是|什么|关系|？','How does the recorded attendance compare with twenty people?'),[B('人数|等于|二十|人|。','Attendance equals twenty people.'),B('人数|多于|二十|人|。','Attendance is above twenty people.'),B('人数|少于|二十|人|。','Attendance is below twenty people.')],'C',B('不到|表示|比|给定|数量|小|。|人数|小于|二十|人|，|不|等于|二十|人|；|没有|给出|具体|人数|。','Here bu dao means strictly less than the stated quantity. Attendance is below twenty, excluding equality; the exact total is not given.'),'人数不到二十人','huo2 dong4 ji4 lu4 fang4 zai4 zhuo1 shang4. jin1 tian1 de5 huo2 dong4 shi4 hua4 hua4, di4 dian3 shi4 dong1 bian5 de5 jiao4 shi4. ji4 lu4 xie3 zhe5: ren2 shu4 bu4 dao4 er4 shi2 ren2. qing3 kan4 ren2 shu4 zhe4 yi1 lan2, qi2 ta1 nei4 rong2 ming2 tian1 zai4 xie3.','The activity record is on the table. Today’s activity is drawing, and the location is the classroom on the east side. The record says: attendance is less than twenty people. Please look at the attendance column; the other content will be written tomorrow.',['Citation bu4 dao4; connected-speech bu2 before dao4. Do not emphasize the target to cue the key.'],['g-shi','g-possessive-de','g-time-before-verb'])
s['speaking']=speaking(B('你|接电话|，|需要|取|文件|。|来电者|问|等待时间|。|你|的|估计|：|等待时间|少于|五|分钟|。','You answer a call and need to fetch a document. The caller asks about the wait. Your estimate is less than five minutes.'),B('用|等待时间|、|不到|、|五|分钟|回答|。|只|说|上限|，|不要|承诺|准确|时间|。','Answer with waiting time + bu dao + five minutes. State only an upper bound; do not promise an exact time.'),B('我|要|等|多久|？','How long do I need to wait?'),'等待时间|不到|五|分钟|。','deng3 dai4 shi2 jian1 bu4 dao4 wu3 fen1 zhong1','The waiting time is less than five minutes.','等待时间|是|不到|五|分钟|。','等待时间|不到|五|分钟|。',[])
s['writing']=writing(B('建议|邻居|步行|去|邮局|。|路程|少于|一|公里|，|邻居|喜欢|散步|。|写|便条|，|用|路程|、|不到|、|一|公里|，|并|用|因为|解释|建议|的|理由|。','Recommend walking to the post office to a neighbor. The route is less than one kilometer, and the neighbor likes taking walks. Write a note using route distance + bu dao + one kilometer, and use because to explain the recommendation.'),B('用|不到|说明|距离|，|同时|用|距离|和|散步|偏好|解释|建议|。','Use bu dao to report the distance and explain the recommendation using both the distance and the preference for walks.'),'我|建议|你|步行|去|邮局|，|因为|路程|不到|一|公里|，|你|也|喜欢|散步|。','I recommend that you walk to the post office because the route is less than one kilometer and you also like taking walks.','explicit route-distance subject + bu dao + positive distance quantity','The because clause justifies the walking recommendation with the distance bound and the supplied preference. The bound itself does not mean nearby or suitable.',{'0':'No interpretable quantitative target predicate.','1':'The strict bound is recognizable but subject, positive quantity, or unit has a recoverable error.','2':'Uses explicit route-distance subject + bu dao + one kilometer accurately as a strict upper bound.'},['g-svo','g-reason-yinwei'])
S['e000636']=s
s={}
s['introduction']=intro('陈伟|是|我的|儿子|。','父母|的|男性|子女|，|也|可以|成年|。','A parent introduces Chen Wei, an adult son, to a colleague. Erzi means son: a male child in relation to his parent, including an adult son. Chen Wei is the son and the speaker is his parent.','Chen2 Wei3 shi4 wo3 de5 er2 zi5','Chen Wei is my son.',['Use identified person + shi + explicit possessor + de + erzi. Keep de in this practice frame. The parent may be a mother or father; this noun alone gives no age or only-child information.'],['Source-exact er2 zi5. Zi is neutral tone; this is a whole noun, not an erhua suffix.'],['g-shi','g-possessive-de'])
text='资料|放在|办公室|。|上面|写着|：|林安|是|周明|的|儿子|。|资料|还有|地址|和|电话|，|今天|先|看|关系|这一栏|。|工作人员|明天|核对|地址|，|电话|暂时|不|改|。'
s['listening'],s['reading']=receptive(text,B('资料|中|的|关系|。','A relationship in an information sheet.'),B('林安|与|周明|是|什么|关系|？','What is Lin An’s relationship to Zhou Ming?'),[B('林安|是|周明|的|父亲|。','Lin An is Zhou Ming’s father.'),B('林安|是|周明|的|男性|子女|。','Lin An is Zhou Ming’s son.'),B('林安|是|周明|的|兄弟|。','Lin An is Zhou Ming’s brother.')],'B',B('儿子|表示|父母|的|男性|子女|，|也|可以|成年|。|林安|是|周明|的|儿子|，|周明|是|林安|的|家长|。','Erzi means son, a male child in relation to his parent, including an adult son. Lin An is the son and Zhou Ming is his parent.'),'林安是周明的儿子','zi1 liao4 fang4 zai4 ban4 gong1 shi4. shang4 mian4 xie3 zhe5: Lin2 An1 shi4 Zhou1 Ming2 de5 er2 zi5. zi1 liao4 hai2 you3 di4 zhi3 he2 dian4 hua4, jin1 tian1 xian1 kan4 guan1 xi5 zhe4 yi1 lan2. gong1 zuo4 ren2 yuan2 ming2 tian1 he2 dui4 di4 zhi3, dian4 hua4 zan4 shi2 bu4 gai3.','The information sheet is in the office. It says: Lin An is Zhou Ming’s son. The sheet also has an address and telephone number; today, look at the relationship column first. Staff will check the address tomorrow; the telephone number will remain unchanged for now.',['Read er2 zi5 with neutral-tone zi. Names are Lin2 An1 and Zhou1 Ming2.'],['g-shi','g-possessive-de','g-svo','g-time-before-verb','g-negation-bu'])
s['speaking']=speaking(B('你|是|养老院|住户|赵平|的|成年儿子|。|你|打电话|确认|约定|的|接人|安排|。|工作人员|问|你|的|身份|。','You are the adult son of care-facility resident Zhao Ping. You call to confirm an already arranged pickup. The staff member asks your relationship.'),B('用|我|是|赵平|的|儿子|回答|。','Answer using I am + Zhao Ping’s + son. You are the son; Zhao Ping is your parent.'),B('请问|，|您|跟|赵平|是|什么|关系|？','May I ask, what is your relationship to Zhao Ping?'),'我|是|赵平|的|儿子|。','wo3 shi4 Zhao4 Ping2 de5 er2 zi5','I am Zhao Ping’s son.','赵平|是|我的|儿子|。','我|是|赵平|的|儿子|。',['g-shi','g-possessive-de'])
s['writing']=writing(B('你|把|家庭|历史|信|留给|刘宁|。|刘宁|是|你的|儿子|。|你|希望|他|了解|家庭|历史|。|写|便条|，|用|刘宁|是|我的|儿子|，|并|用|因为|解释|留给|他|的|原因|。','You are saving a family-history letter for Liu Ning, your son. You hope he will learn the family’s history. Write a note using Liu Ning is my son, and use because to explain why you are saving the letter for him.'),B('说明|收信人|是|我的|儿子|，|并|解释|留给|他|的|原因|。','Identify the recipient as my son and explain why the letter is being saved for him.'),'刘宁|是|我的|儿子|。|我|把|这封|家庭|历史|信|留给|他|，|因为|我|希望|他|了解|家庭|历史|。','Liu Ning is my son. I am saving this family-history letter for him because I hope he will learn the family’s history.','recipient + shi + wo de + erzi','The first sentence identifies Liu Ning as the writer’s son. The because clause explains saving the letter for him, with the supplied wish to pass on family history. It does not explain why he is the writer’s son or claim inheritance rights.',{'0':'No interpretable use identifying the recipient as the writer’s son, or the relationship is reversed.','1':'The relationship is recognizable but the selected explicit possessive frame has a recoverable error.','2':'Accurately uses recipient + shi + wo de + erzi, with the recipient as son and writer as parent.'},['g-shi','g-possessive-de','g-svo','g-reason-yinwei'])
S['e000637']=s
# Scaffold the written object-fronting frame as one authored chunk, without assigning a new grammar ID.
add('''你的~ni3 de5~your
''')
for eid,s in S.items():
 for kind,item in s.items():
  item['segments']=seg(item['text'],eid)
  item['field_segments']=[{'path':path,'segments':seg(value,eid)} for path,value in field_coverage.discover_fields(item)]
 path=OWN/(eid+'-semantic.json')
 if path.exists(): raise RuntimeError('Refuse overwrite '+str(path))
 starter.save(path,s)
print('Saved semantic sources')
