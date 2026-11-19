import json,sys,re,copy,hashlib
from pathlib import Path
ROOT=Path('/workspace/language-learning');sys.path.insert(0,str(ROOT/'content/production/starter'));import starter,field_coverage
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2'; PACK=json.loads((BASE/'packets/AUTH-676-680-v2.json').read_text());OUT=BASE/'authors/AUTH-676-680-v2'
M={}
def vocab(s):
 for line in s.strip().splitlines():
  a,b,c=line.split('=',2);M[a]=(b,c)
vocab('''我=wo3=I
你=ni3=you
他=ta1=he
她=ta1=she
的=de5=possessive or modifying particle
身体=shen1 ti3=body; physical condition
很=hen3=affirmative adjective predicate marker
健康=jian4 kang1=in good physical health
场=chang3=classifier for sporting matches
比赛=bi3 sai4=sporting match
一=yi1=one
两=liang3=two
三=san1=three
四=si4=four
是=shi4=is
有=you3=there is; there are
在=zai4=at
了=le5=completed action marker
不=bu4=not
没=mei2=did not
和=he2=and
因为=yin1 wei4=because
所以=suo3 yi3=therefore
说=shuo1=say
写=xie3=write
用=yong4=use
请=qing3=please
听=ting1=listen to
读=du2=read
回答=hui2 da2=answer
这个=zhe4 ge5=this
问题=wen4 ti2=question
录音=lu4 yin1=recording
短文=duan3 wen2=short passage
句子=ju4 zi5=sentence
练习=lian4 xi2=practice
说明=shuo1 ming2=explain
原因=yuan2 yin1=reason
情况=qing2 kuang4=condition; situation
表示=biao3 shi4=express
良好=liang2 hao3=good
爸爸=ba4 ba5=father
妈妈=ma1 ma5=mother
爷爷=ye2 ye5=paternal grandfather
奶奶=nai3 nai5=paternal grandmother
姐姐=jie3 jie5=older sister
朋友=peng2 you5=friend
同事=tong2 shi4=colleague
同学=tong2 xue2=classmate
老师=lao3 shi1=teacher
今天=jin1 tian1=today
明天=ming2 tian1=tomorrow
昨天=zuo2 tian1=yesterday
周末=zhou1 mo4=weekend
下午=xia4 wu3=afternoon
晚上=wan3 shang5=evening
现在=xian4 zai4=now
这次=zhe4 ci4=this time
回家=hui2 jia1=return home
旅行=lv3 xing2=travel
照片=zhao4 pian4=photograph
看=kan4=look at; watch
一起=yi4 qi3=together
聊天=liao2 tian1=chat
给=gei3=to; for
家人=jia1 ren2=family members
介绍=jie4 shao4=introduce
告诉=gao4 su5=tell
问=wen4=ask
怎么样=zen3 me5 yang4=how
运动=yun4 dong4=sport; exercise
每天=mei3 tian1=every day
走路=zou3 lu4=walk
吃饭=chi1 fan4=eat meals
睡觉=shui4 jiao4=sleep
都=dou1=all; in each case
好=hao3=well; good
想=xiang3=want to
了解=liao3 jie3=learn about
也=ye3=also
住=zhu4=live
北京=Bei3 jing1=Beijing
下个月=xia4 ge4 yue4=next month
来=lai2=come
见面=jian4 mian4=meet
身体状况=shen1 ti3 zhuang4 kuang4=physical condition
心情=xin1 qing2=mood
愉快=yu2 kuai4=cheerful
经济状况=jing1 ji4 zhuang4 kuang4=financial situation
富裕=fu4 yu4=well off
足球=zu2 qiu2=soccer
篮球=lan2 qiu2=basketball
网球=wang3 qiu2=tennis
乒乓球=ping1 pang1 qiu2=table tennis
学校=xue2 xiao4=school
安排=an1 pai2=arrange
节目=jie2 mu4=program
节目单=jie2 mu4 dan1=program schedule
海报=hai3 bao4=poster
体育馆=ti3 yu4 guan3=sports hall
体育=ti3 yu4=sports
活动=huo2 dong4=event; activity
上午=shang4 wu3=morning
开始=kai1 shi3=begin
结束=jie2 shu4=end
门口=men2 kou3=entrance
等=deng3=wait for
时间=shi2 jian1=time
地点=di4 dian3=location
数量=shu4 liang4=quantity
运动员=yun4 dong4 yuan2=athlete
分数=fen1 shu4=score; points
座位=zuo4 wei4=seat
统计=tong3 ji4=tally
计数=ji4 shu4=count
分别=fen1 bie2=separately
需要=xu1 yao4=need
加=jia1=add
中间=zhong1 jian1=in between
不能=bu4 neng2=must not
个=ge4=general classifier
本=ben3=classifier for books
数=shu4=number
量词=liang4 ci2=classifier
单独=dan1 du2=separate; individual
理由=li3 you2=reason
选择=xuan3 ze2=choose
计划=ji4 hua4=plan
报名=bao4 ming2=register
参加=can1 jia1=participate in
校队=xiao4 dui4=school team
训练=xun4 lian4=training
有空=you3 kong4=have free time
通知=tong1 zhi1=notice
写信=xie3 xin4=write a letter
写消息=xie3 xiao1 xi5=write a message
写留言=xie3 liu2 yan2=write a note
开口=kai1 kou3=begin speaking
开始说=kai1 shi3 shuo1=begin by saying
周六=zhou1 liu4=Saturday
周日=zhou1 ri4=Sunday
只有=zhi3 you3=only have
可用=ke3 yong4=available
电视=dian4 shi4=television
直播=zhi2 bo1=live broadcast
预告=yu4 gao4=preview announcement
广播=guang3 bo1=broadcast
人数=ren2 shu4=number of people
次数=ci4 shu4=number of occurrences
每=mei3=each
天=tian1=day
对=dui4=regarding
做=zuo4=do
检查=jian3 cha2=checkup
以后=yi3 hou4=afterward
报告=bao4 gao4=report
村里=cun1 li3=in the village
跟=gen1=with
叔叔=shu1 shu5=uncle
久=jiu3=a long time
欢迎=huan1 ying2=welcome
消息=xiao1 xi5=message
最近=zui4 jin4=recently
视频=shi4 pin2=video
通话=tong1 hua4=call
生活=sheng1 huo2=life
哪种=na3 zhong3=which kind of
描述=miao2 shu4=description
意思=yi4 si5=meaning
指=zhi3=refer to
不是=bu2 shi4=is not
总数=zong3 shu4=total count
很多=hen3 duo1=many; much
重复=chong2 fu4=repeat
一句=yi2 ju4=one sentence
两句=liang3 ju4=two sentences
使用=shi3 yong4=use
并=bing4=and
解释=jie3 shi4=explain
判断=pan4 duan4=assessment
依据=yi1 ju4=basis
基本=ji1 ben3=basic
正常=zheng4 chang2=normal
爷爷的=ye2 ye5 de5=grandfather's
练习句型=lian4 xi2 ju4 xing2=practice the sentence pattern''')
def bi(zh,en):return {'zh':zh,'en':en}
def seg(text,eid):
 out=[];at=0;keys=sorted(M,key=len,reverse=True)
 while at<len(text):
  c=text[at]
  if c.isspace():at+=1;continue
  if not c.isalnum():out.append(dict(surface=c,entry_id=None,gloss=None,pinyin=None));at+=1;continue
  word=next((k for k in keys if text.startswith(k,at)),None)
  if not word:raise ValueError('NO SCAFFOLD '+text[at:]+' IN '+text)
  p,g=M[word];out.append(dict(surface=word,entry_id=eid if word==TARGET[eid] else None,gloss=g,pinyin=p));at+=len(word)
 return out
TARGET={'e000678':'健康','e000679':'场','e000676':'些','e000677':'保证','e000680':'大量'}
def pin(text,eid):return ' '.join(t['pinyin'] or t['surface'] for t in seg(text,eid))
def pack(eid,intro,meaning,explain,notes,passage,translation,scenario,question,opts,key,evidence,explanation,sp,wr):
 obj=next(i for i in PACK['items'] if i['entry_id']==eid)
 def item(text,ins,payload):return dict(text=text,instructions=ins,payload=payload,grammar_prerequisites=['g-svo','g-possessive-de','g-time-before-verb','g-reason-yinwei','g-you','g-location-zai','g-negation-bu','g-negation-mei','g-shi'])
 S={}
 S['introduction']=item(intro,bi('读句子，了解意思。','Read the sentence and learn the meaning.'),dict(explanation_en=explain,meaning_zh=meaning,example={'zh':intro,'en':notes[0],'pinyin':pin(intro,eid)},usage_notes=notes[1:],pronunciation_notes='Use the frozen numbered reading '+obj['objective']['pronunciation']['pinyin_numbered']+'.'))
 q=dict(id='q1',prompt=question,options=[dict(id=k,text=v) for k,v in zip('ABC',opts)],answer=key,evidence_quote=evidence,explanation=explanation,target_dependent=True)
 for kind in ['listening','reading']:
  payload=dict(scenario=scenario,questions=[copy.deepcopy(q)],pinyin=pin(passage,eid),translation_en=translation,exposure_policy={'required_attempt':'Withhold translation_en, target glosses, question explanations, answer and evidence until submission.','optional_assisted_view':'Explicitly optional assisted view; do not count as an unassisted attempt.','renderer_enforcement':'Not inspected; written metadata only.'})
  if kind=='listening':payload.update(speakers=[dict(id='narrator',role={'e000678':'personal narrator','e000676':'personal book donor','e000677':'umbrella borrower','e000680':'institutional materials-notice narrator'}.get(eid,'sports-program announcer'))],turns=[dict(speaker='narrator',text=passage)],delivery_notes='Clear Standard Mandarin, natural phrase pauses.',pronunciation_notes='Target reading '+obj['objective']['pronunciation']['pinyin_numbered'],rate_han_per_minute=180,estimated_seconds=0,audio_status='not_produced')
  S[kind]=item(passage,PACK['receptive_directions'][kind],payload)
 sc,goal,opening,response,eng,mistake,correction=sp
 S['speaking']=item(response,bi('开口练习。','Practise speaking.'),dict(scenario=sc,goal=goal,opening=opening,example_response={'zh':response,'en':eng,'pinyin':pin(response,eid)},reference_visibility='post_submission_only',common_mistakes=[dict(mistake=mistake,correction=correction)],completion_protocol='rehearsal_only'))
 if eid=='e000677':S['speaking']['payload']['common_mistakes'][0]['scope_note_en']='An assurance about a past action may be grammatical in another sense. This task specifically practises a commitment to the speaker’s own future action.'
 if eid=='e000680':S['speaking']['payload']['common_mistakes'][0]['scope_note_en']='This correction practises the selected 大量的 + material noun form; it does not claim that every construction without 的 is ungrammatical.'
 task,expect,ref,refen,construction,usage=wr
 S['writing']=item(ref,bi('写句子，说明理由。','Write a response and give a reason.') if eid in ('e000676','e000677','e000680') else bi('写两句，说明理由。','Write two sentences and give a reason.'),dict(task=task,target_construction=construction,expectations=expect,content_guidance={'0':'No relevant response, or required reason absent.','1':'Relevant response with a stated but thin reason.','2':'Requested claim or choice and a clear relevant reason.'},usage_guidance={'0':'Target construction absent or meaning incorrect.','1':'Target meaning recognizable but construction has an error.','2':usage+' Score independently of reason presence, because-clause grammar or placement.'},reference_response=ref,reference_translation_en=refen,reference_explanation='The reference makes the requested claim or choice; its because clause gives the reason for that same claim or choice.',acceptable_variation=['Other contextually suitable details and reasons are acceptable within the selected target construction.'],common_failures=['Missing required reason: content 0; thin reason: content 1. Target usage is scored separately.'],reference_visibility='post_submission_only',feedback_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1))
 for val in S.values():
  val['segments']=seg(val['text'],eid)
  val['field_segments']=[dict(path=p,segments=seg(t,eid)) for p,t in field_coverage.discover_fields(val)]
 bundle=starter.assemble(obj['objective'],obj['job'],S)
 path=OUT/(eid+'-semantic.json'); data=json.dumps(S,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'
 if path.exists():
  assert path.read_text()==data, 'Selected file immutable: '+eid
 else:path.write_text(data)
 print(eid,len(bundle['assets']),sum('\u3400'<=c<='\u9fff' for c in passage),str(path.relative_to(ROOT)),hashlib.sha256(path.read_bytes()).hexdigest())
 return path
vocab('''家=jia1=home
我家=wo3 jia1=my home
联系=lian2 xi4=contact
身体好=shen1 ti3 hao3=be in good physical condition
日常=ri4 chang2=daily
作为=zuo4 wei2=as
支持=zhi1 chi2=support
自己的=zi4 ji3 de5=one's own
每天的=mei3 tian1 de5=daily
作息=zuo4 xi1=daily routine
规律=gui1 lv4=regular
合理=he2 li3=reasonable
检查结果=jian3 cha2 jie2 guo3=checkup results
基本正常=ji1 ben3 zheng4 chang2=generally normal
消息中=xiao1 xi5 zhong1=in the message
视频通话=shi4 pin2 tong1 hua4=video call
朋友问=peng2 you5 wen4=the friend asks
久没见面=jiu3 mei2 jian4 mian4=have not met for a long time
评语=ping2 yu3=comment
身体的=shen1 ti3 de5=of the body
一般=yi4 ban1=general
变成=bian4 cheng2=turn into
名词=ming2 ci2=noun
不用=bu2 yong4=do not use
的健康=de5 jian4 kang1=health as a noun
今晚=jin1 wan3=tonight
频道=pin2 dao4=channel
节目里=jie2 mu4 li3=in the program
节目前=jie2 mu4 qian2=before the program
大家=da4 jia1=everyone
可以=ke3 yi3=may; can
先=xian1=first
吃晚饭=chi1 wan3 fan4=eat dinner
再=zai4=then
打开=da3 kai1=turn on
具体=ju4 ti3=specific
还=hai2=still; also
知道=zhi1 dao4=know
其中=qi2 zhong1=among them
数字=shu4 zi4=numeral
数的是=shu3 de5 shi4=what is being counted is
什么=shen2 me5=what
应=ying1=should
放在=fang4 zai4=place in
之间=zhi1 jian1=between
而=er2=whereas
多加=duo1 jia1=add an extra
可用时间=ke3 yong4 shi2 jian1=available time
根据=gen1 ju4=on the basis of
观看=guan1 kan4=watch
完整=wan2 zheng3=complete
先说=xian1 shuo1=first say
安排的=an1 pai2 de5=scheduled
数量的=shu4 liang4 de5=of the quantity
肯定=ken3 ding4=affirmative
形式=xing2 shi4=form
保持=bao3 chi2=retain
后=hou4=after
前=qian2=before''')
vocab('''我们=wo3 men5=we
多少=duo1 shao3=how many
中=zhong1=in
多=duo1=extra
把=ba3=object disposal marker
这=zhe4=this
数的=shu3 de5=being counted
体育节目=ti3 yu4 jie2 mu4=sports program''')
vocab('''这里=zhe4 li3=here
的形式=de5 xing2 shi4=the form of''')
vocab('''从=cong2=from''')
vocab('''次=ci4=occurrence; time''')
vocab('''编辑=bian1 ji2=editor
拍=pai1=photograph
排球=pai2 qiu2=volleyball
要=yao4=will; intend to
拍摄=pai1 she4=photograph
数量选择=shu4 liang4 xuan3 ze2=quantity choice''')
if __name__=='__main__':
 pack('e000678','妈妈的身体很健康。','表示身体情况良好。','健康 here means in good physical health. Use a person’s body as subject: [person]的身体很健康. It does not promise absence of every illness.', ['My mother is in good physical health.','Retain 很 in this affirmative predicate; it need not mean emphatic very.','This practice uses the adjective about a person’s body, not the noun health.'],
 '今天我给朋友看爷爷的照片。朋友问爷爷最近怎么样。我说，爷爷的身体很健康。他现在住在北京，下个月来我家，我们想一起吃饭聊天。',
 'Today I showed a friend a photograph of my grandfather. My friend asked how he had been recently. I said that my grandfather is in good physical health. He now lives in Beijing and will come to my home next month. We want to eat and chat together.',
 bi('给朋友看照片。','Showing a friend a photograph.'),bi('我对爷爷的情况做了哪种描述？','What kind of description did I give of my grandfather’s condition?'),
 [bi('身体状况良好。','His physical condition is good.'),bi('心情愉快。','His mood is cheerful.'),bi('经济状况富裕。','He is financially well off.')],'A','爷爷的身体很健康',bi('健康在这里表示身体情况良好。','Here 健康 describes good physical condition, not mood or finances.'),
 (bi('视频通话中，朋友问姐姐最近怎么样。','During a video call, a friend asks how your older sister has been recently.'),bi('用健康介绍姐姐的身体情况。','Use 健康 to describe your older sister’s physical condition.'),bi('朋友问：姐姐的身体怎么样？','Your friend asks: How is your older sister’s physical condition?'),'姐姐的身体很健康。','My older sister is in good physical health.','姐姐的身体是健康。','姐姐的身体很健康。'),
 (bi('给家人写消息，用健康说明爸爸的身体情况，并用爸爸每天的作息说明判断的依据。','Write a message to family. Use 健康 to describe your father’s physical condition and give his daily routine as the reason for your assessment.'),bi('用身体很健康的形式，并说明判断的依据。','Use the body-subject 很健康 form and explain the basis for your assessment.'),'爸爸的身体很健康，因为他每天吃饭、睡觉都很规律。','My father is in good physical health because his meals and sleep are very regular every day.','[person]的身体 + 很健康','Correct person的身体 + 很健康 adjective predicate.'))
 pack('e000679','学校今天有一场篮球比赛。','在数字和体育比赛之间使用，表示比赛的次数。','场 chang3 is the classifier between a positive numeral and sporting 比赛. The numeral counts separate matches, not players, points, or venues.', ['The school has one basketball match today.','Keep numeral + 场 + 比赛; do not add 个 inside that phrase.','Only the sporting-match classifier with the chang3 reading is taught here.'],
 '今天体育频道有三场足球比赛。节目从下午开始，晚上结束。大家可以先吃晚饭，再打开电视看直播。具体时间请看节目单，地点还不知道。',
 'Today the sports channel has three soccer matches. The program starts in the afternoon and ends in the evening. Everyone can eat dinner first and then turn on the television to watch the live broadcast. Please see the program schedule for the specific times; the locations are not yet known.',
 bi('电视体育节目预告。','A television sports-program preview.'),bi('预告中的三，数的是什么？','What does the number three in the preview count?'),
 [bi('运动员的人数。','The number of athletes.'),bi('比赛的次数。','The number of separate matches.'),bi('比赛的分数。','The points scored in the matches.')],'B','三场足球比赛',bi('场在这里是量词，三数的是单独的比赛。','Here 场 is a classifier: three counts separate sporting matches, not players or points.'),
 (bi('你报名参加乒乓球活动，同事问你参加比赛的数量。','You are registering for a table-tennis event. A colleague asks how many matches you will participate in.'),bi('用两、场和比赛回答。','Answer using 两, 场 and 比赛.'),bi('同事问：你参加多少次乒乓球比赛？','Your colleague asks: How many table-tennis matches will you participate in?'),'我参加两场乒乓球比赛。','I will participate in two table-tennis matches.','我参加两个场乒乓球比赛。','我参加两场乒乓球比赛。'),
 (bi('给编辑写消息，用数字、场和比赛说明明天要拍多少次排球比赛，并说明选择这个数量的理由。','Write a message to your editor. Use a numeral, 场 and 比赛 to say how many volleyball matches you will photograph tomorrow and give a reason for choosing that number.'),bi('写拍摄的数量，并解释选择数量的理由。','State the number of matches to photograph and explain why you chose that number.'),'我明天要拍一场排球比赛，因为下午要回家。','I will photograph one volleyball match tomorrow because I need to return home in the afternoon.','[positive numeral] + 场 + [sporting 比赛]','Correct numeral + 场 + sporting 比赛 with no extra classifier.'))
