import json,sys,re,hashlib,copy
from pathlib import Path
ROOT=Path('/workspace/language-learning');sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2'
P=json.loads((BASE/'packets/AUTH-691-695-v2.json').read_text()); OUT=BASE/'authors/AUTH-691-695-v2'
D={}
D['我']=('wo3','I')
def lex(s):
 for row in s.strip().splitlines():
  w,p,g=row.split('\t');D[w]=(p,g)
lex('''位于	wei4 yu2	be located at
医院	yi1 yuan4	hospital
市中心	shi4 zhong1 xin1	city center
固定	gu4 ding4	fixed
地点	di4 dian3	location
听	ting1	listen to
录音	lu4 yin1	recording
回答	hui2 da2	answer
这个	zhe4 ge5	this
问题	wen4 ti2	question
读	du2	read
短文	duan3 wen2	short passage
看	kan4	look at
例句	li4 ju4	example sentence
练习	lian4 xi2	practice
说	shuo1	say
写	xie3	write
两句	liang3 ju4	two sentences
用	yong4	use
因为	yin1 wei4	because
说明	shuo1 ming2	explain
原因	yuan2 yin1	reason
建筑	jian4 zhu4	building
或	huo4	or
地理	 di4 li3	geographical
的	de5	modifier linker
位置	wei4 zhi4	position
学校	xue2 xiao4	school
公园	gong1 yuan2	park
北门	bei3 men2	north gate
旁边	pang2 bian1	beside
今天	jin1 tian1	today
我们	wo3 men5	we
介绍	jie4 shao4	introduce
这座	zhe4 zuo4	this (building classifier)
博物馆	bo2 wu4 guan3	museum
河边	he2 bian1	riverside
门口	men2 kou3	entrance
有	you3	there is
地图	di4 tu2	map
游客	you2 ke4	visitors
可以	ke3 yi3	may
先	xian1	first
看地图	kan4 di4 tu2	look at the map
再	zai4	then
进去	jin4 qu4	go inside
星期六	xing1 qi1 liu4	Saturday
上午	shang4 wu3	morning
九点	jiu3 dian3	nine o'clock
开门	kai1 men2	open for visitors
下午	xia4 wu3	afternoon
五点	wu3 dian3	five o'clock
关门	guan1 men2	close
它	ta1	it
和	he2	and
河	he2	river
是什么	shi4 shen2 me5	is what
关系	guan1 xi4	relationship
就在	jiu4 zai4	is right at
那里	na4 li3	there
搬到	ban1 dao4	move to
经过	jing1 guo4	pass by
表示	biao3 shi4	indicates
不是	bu2 shi4	is not
移动	yi2 dong4	movement
你	ni3	you
给	gei3	to
朋友	peng2 you5	friend
车站	che1 zhan4	station
南边	nan2 bian1	south side
请	qing3	please
开始	kai1 shi3	begin
说话	shuo1 hua4	speak
在哪儿	zai4 nar3	where is
旅馆	lu:3 guan3	inn
山脚下	shan1 jiao3 xia4	foot of the mountain
推荐	tui1 jian4	recommend
安静	an1 jing4	quiet
第一句	di4 yi1 ju4	first sentence
第二句	di4 er4 ju4	second sentence
是	shi4	is
在	zai4	at
很	hen3	very
不	bu4	not
要	yao4	should
加	jia1	add
直接	zhi2 jie1	directly
接	jie1	be followed by
名词	ming2 ci2	noun
''')
def bi(zh,en):return {'zh':zh,'en':en}
def seg(text,eid):
 target=next(x for x in P['items'] if x['entry_id']==eid)['objective']['pronunciation']['pinyin_numbered']
 targetword={'e000691':'精神','e000692':'考虑','e000693':'重点','e000694':'位于','e000695':'免费'}[eid]
 out=[];i=0
 while i<len(text):
  c=text[i]
  if c.isspace():i+=1;continue
  if not c.isalnum():out.append(dict(surface=c,entry_id=None,gloss=None,pinyin=None));i+=1;continue
  matches=[w for w in D if text.startswith(w,i)]
  if not matches:raise ValueError('Missing annotation: '+text[i:]+' IN '+text)
  w=max(matches,key=len);p,g=D[w];out.append(dict(surface=w,entry_id=eid if w==targetword else None,gloss=g,pinyin=target if w==targetword else p.strip()));i+=len(w)
 return out

def make(eid,intro,meaning,usage,passage,pinyin,translation,scene,question,options,key,evidence,explanation,speak,goal,opening,response,response_en,response_py,mistake,correction,task,reference,reference_en,construction,expectations):
 semantic={}
 def item(text,instructions,payload):return dict(text=text,instructions=instructions,payload=payload,grammar_prerequisites=['g-svo','g-possessive-de','g-shi','g-location-zai','g-reason-yinwei','g-time-before-verb','g-you','g-question-word'],segments=seg(text,eid))
 semantic['introduction']=item(intro[0],bi('看例句。','Look at the example.'),dict(explanation_en=meaning[1],meaning_zh=meaning[0],example=bi(intro[0],intro[2])|{'pinyin':intro[1]},usage_notes=usage,pronunciation_notes=['Use the frozen reading '+next(x for x in P['items'] if x['entry_id']==eid)['objective']['pronunciation']['pinyin_numbered']+'.']))
 q=dict(id='q1',prompt=question,options=[dict(id=c,text=t) for c,t in zip('ABC',options)],answer=key,explanation=explanation,evidence_quote=evidence,target_dependent=True)
 rp=dict(scenario=scene,questions=[q],pinyin=pinyin,translation_en=translation,exposure_control={'required_attempt':'unassisted','pre_submission_withhold':['translation_en','target_gloss','explanation','answer','evidence_quote'],'optional_assisted_view':'Separate assisted practice; excluded from unassisted attempt evidence.','renderer_enforcement':'not_inspected'})
 semantic['reading']=item(passage,P['receptive_directions']['reading'],copy.deepcopy(rp))
 lp=copy.deepcopy(rp);lp.update(speakers=[{'id':'n','role':'narrator'}],turns=[{'speaker':'n','text':passage}],delivery_notes='Natural clear narration; brief pauses at punctuation.',pronunciation_notes='Standard Mandarin; preserve the target reading.',rate_han_per_minute=180,estimated_seconds=0,audio_status='not_produced')
 semantic['listening']=item(passage,P['receptive_directions']['listening'],lp)
 semantic['speaking']=item(response,bi('练习说话。','Practice speaking.'),dict(scenario=speak,goal=goal,opening=opening,example_response=bi(response,response_en)|{'pinyin':response_py},reference_visibility='post_submission_only',completion_protocol='rehearsal_only',common_mistakes=[dict(mistake=mistake,correction=correction)]))
 semantic['writing']=item(reference,bi('写两句。','Write two sentences.'),dict(task=task,target_construction=construction,expectations=expectations,reference_response=reference,reference_translation_en=reference_en,reference_explanation='The first sentence supplies the requested target statement. The second gives the requested reason: '+reference_en,acceptable_variation=['Other relevant, explicit reasons are acceptable; preserve the selected target construction.'],common_failures=['Missing reason: content 0. Thin reason: content 1. Score target usage independently.'],content_guidance={'0':'Off task or missing required reason.','1':'Relevant response with a stated but thin reason, or another requested content detail missing.','2':'Both requested sentences and a clear relevant reason satisfying the task.'},usage_guidance={'0':'Target absent or wrong meaning.','1':'Intended target meaning recognizable but target construction has an error.','2':'Correct target meaning and selected construction; reason presence or because-clause grammar does not determine this score.'},reference_visibility='post_submission_only',feedback_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1))
 for a in semantic.values():a['field_segments']=[dict(path=path,segments=seg(text,eid)) for path,text in starter.field_coverage.discover_fields(a)]
 itempacket=next(x for x in P['items'] if x['entry_id']==eid)
 bundle=starter.assemble(itempacket['objective'],itempacket['job'],semantic)
 path=OUT/(eid+'-semantic.json')
 if path.exists():raise RuntimeError('Preserve existing '+str(path))
 path.write_text(json.dumps(semantic,ensure_ascii=False,indent=2)+'\n')
 print(eid,str(path.relative_to(ROOT)),hashlib.sha256(path.read_bytes()).hexdigest(), 'han',bundle['assets'][1]['difficulty']['han_characters'],flush=True)
 return semantic

def e694():
 return make('e000694',('医院位于市中心。','yi1 yuan4 wei4 yu2 shi4 zhong1 xin1.','The hospital is located in the city center.'),('建筑或地理地点的固定位置。','位于 states the fixed spatial location of a building or geographical place.'),['A building/place subject is followed by 位于 and a literal location noun phrase. Do not insert 是 before 位于 or 在 after it. The target location frame is explicitly scaffolded here.'],
 '今天上午我们介绍这座博物馆。博物馆位于河边，门口有地图。游客可以先看地图再进去。星期六上午九点开门，下午五点关门。',
 'jin1 tian1 shang4 wu3 wo3 men5 jie4 shao4 zhe4 zuo4 bo2 wu4 guan3. bo2 wu4 guan3 wei4 yu2 he2 bian1, men2 kou3 you3 di4 tu2. you2 ke4 ke3 yi3 xian1 kan4 di4 tu2 zai4 jin4 qu4. xing1 qi1 liu4 shang4 wu3 jiu3 dian3 kai1 men2, xia4 wu3 wu3 dian3 guan1 men2.',
 'This morning we introduce this museum. The museum is located beside the river, and there is a map at the entrance. Visitors may look at the map first and then go inside. On Saturday it opens at nine in the morning and closes at five in the afternoon.',bi('博物馆介绍。','A museum introduction.'),bi('博物馆和河是什么关系？','What is the museum’s relationship to the river?'),[bi('博物馆就在那里。','The museum stands there.'),bi('博物馆搬到那里。','The museum is moving there.'),bi('博物馆经过那里。','The museum passes by there.')],'A','博物馆位于河边',bi('位于表示固定位置，不是移动。','位于 expresses a fixed location, rather than movement.'),
 bi('你给朋友介绍车站：公园南边。','You are introducing a station to a friend: south side of the park.'),bi('用位于说明车站的位置。','Use 位于 to state the station’s location.'),bi('请开始介绍车站的位置。','Begin by introducing the station’s location.'),'车站位于公园南边。','The station is located on the south side of the park.','che1 zhan4 wei4 yu2 gong1 yuan2 nan2 bian1.','车站位于在公园南边。','车站位于公园南边。',
 bi('推荐旅馆：山脚下，很安静。写两句：第一句用位于说明旅馆的位置；第二句用因为说明推荐的原因。','Recommend an inn: at the foot of the mountain, very quiet. Write two sentences: first use 位于 to state the inn’s location; second use 因为 to explain why you recommend it.'),'旅馆位于山脚下。因为那里很安静，我推荐这个旅馆。','The inn is located at the foot of the mountain. Because it is quiet there, I recommend this inn.','[building/geographical place] + 位于 + [location noun phrase]',bi('说明位置和推荐的原因。','State the location and the reason for the recommendation.'))
if __name__=='__main__':e694()
