import json,sys,re,copy,hashlib
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41');sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter,field_coverage
P=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/packets/AUTH-642-643-v2.json'
p=json.loads(P.read_text());OUT=ROOT/p['owned_path']
M={}
def add(lines):
 for line in lines.strip().splitlines():
  z,py,en=line.split('|');assert z not in M or M[z]==(py,en),z;M[z]=(py,en)
add('''当地|dang1 di4|local to the established place under discussion
最近|zui4 jin4|recently, in the unspecified near past of this completed-action report
居民|ju1 min2|residents
修饰|xiu1 shi4|modifies
所说地方|suo3 shuo1 di4 fang5|the place being discussed
的|de5|modifier linking particle
不说明|bu4 shuo1 ming2|does not indicate
出生地|chu1 sheng1 di4|birthplace
离现在不久|li2 xian4 zai4 bu4 jiu3|not long before the present
完成一次动作|wan2 cheng2 yi2 ci4 dong4 zuo4|complete an action
不指定日期|bu4 zhi3 ding4 ri4 qi1|does not specify a date
救援队|jiu4 yuan2 dui4|relief team
培训员|pei2 xun4 yuan2|trainer
介绍|jie4 shao4|introduces
安平镇|an1 ping2 zhen4|Anping Town
物资咨询|wu4 zi1 zi1 xun2|consultation about supplies
我们|wo3 men5|we
咨询|zi1 xun2|consult
这份|zhe4 fen4|this document-sized item
调查文件|diao4 cha2 wen2 jian4|fieldwork document
讨论|tao3 lun4|discusses
青河镇|qing1 he2 zhen4|Qinghe Town
研究员|yan2 jiu1 yuan2|researcher
小林|xiao3 lin2|Xiaolin
在|zai4|at, in
海安市|hai3 an1 shi4|Haian City
工作|gong1 zuo4|works
他|ta1|he
文件里|wen2 jian4 li3|in the document
记录|ji4 lu4|records
我|wo3|I
采访|cai3 fang3|interview
文件|wen2 jian4|document
还有|hai2 you3|also contains
问题|wen4 ti2|questions
和|he2|and
回答|hui2 da2|answers
管理员|guan3 li3 yuan2|administrator
负责|fu4 ze2|is responsible for
整理材料|zheng3 li3 cai2 liao4|organizing material
调查档案|diao4 cha2 dang4 an4|fieldwork file
采访对象|cai3 fang3 dui4 xiang4|interview participants
住|zhu4|reside
哪里|na3 li3|where
东山区|dong1 shan1 qu1|Dongshan District
这里|zhe4 li3|here in this usage
指|zhi3|refers to
不是|bu2 shi4|is not
地点|di4 dian3|location
也|ye3|also
博物馆|bo2 wu4 guan3|museum
协调员|xie2 tiao2 yuan2|coordinator
同事|tong2 shi4|colleague
说明|shuo1 ming2|explain
南城区|nan2 cheng2 qu1|Nancheng District
展览咨询|zhan3 lan3 zi1 xun2|exhibition consultation
参加|can1 jia1|take part in
用|yong4|use
作主语|zuo4 zhu3 yu3|as the subject
谁|shei2|who
看|kan4|look at
这个|zhe4 ge4|this
目标词|mu4 biao1 ci2|target word
公共汽车|gong1 gong4 qi4 che1|bus
服务|fu2 wu4|service
志愿者|zhi4 yuan4 zhe3|volunteer
给|gei3|to
规划员|gui1 hua4 yuan2|planner
写短消息|xie3 duan3 xiao1 xi5|write a short message
河口镇|he2 kou3 zhen4|Hekou Town
建议|jian4 yi4|recommend
先|xian1|first
再|zai4|then
改进|gai3 jin4|improve
说|shuo1|say
了解|liao3 jie3|understand
乘车需要|cheng2 che1 xu1 yao4|bus travel needs
并|bing4|and
因为|yin1 wei4|because
解释|jie3 shi4|explain
这个建议|zhe4 ge4 jian4 yi4|this recommendation
理由|li3 you2|reason
每天|mei3 tian1|every day
坐车|zuo4 che1|ride the bus
先说明|xian1 shuo1 ming2|first explain
再建议|zai4 jian4 yi4|then recommend
他们|ta1 men5|they
学习|xue2 xi2|study
词义|ci2 yi4|word meaning
例句|li4 ju4|example sentence
听|ting1|listen to
录音|lu4 yin1|recording
回答这个问题|hui2 da2 zhe4 ge4 wen4 ti2|answer this question
读|du2|read
短文|duan3 wen2|short passage
根据情境|gen1 ju4 qing2 jing4|according to the situation
作答|zuo4 da2|respond
写出|xie3 chu1|write out
你的回答|ni3 de5 hui2 da2|your answer
并说明理由|bing4 shuo1 ming2 li3 you2|and explain the reason
爱好阅读|ai4 hao4 yue4 du2|enjoys reading as a hobby
小周|xiao3 zhou1|Xiaozhou
谈|tan2|talks about
读书兴趣|du2 shu1 xing4 qu4|reading interests
买|mai3|buy
了|le5|completive aspect marker, without a time interval
一本|yi4 ben3|one book-volume
小说|xiao3 shuo1|novel
俱乐部|ju4 le4 bu4|club
工作记录|gong1 zuo4 ji4 lu4|work record
写着|xie3 zhe5|has the following written in it
秘书|mi4 shu1|secretary
小王|xiao3 wang2|Xiaowang
写|xie3|write
活动名单|huo2 dong4 ming2 dan1|activity roster
名单|ming2 dan1|roster
包括|bao1 kuo4|includes
姓名|xing4 ming2|names
分组|fen1 zu3|group assignments
保存记录|bao3 cun2 ji4 lu4|keeping records
组织人员|zu3 zhi1 ren2 yuan2|organizing staff
按照|an4 zhao4|according to
安排座位|an1 pai2 zuo4 wei4|arrange seats
行政记录|xing2 zheng4 ji4 lu4|administrative record
文字|wen2 zi4|wording
支持|zhi1 chi2|supports
哪种|na3 zhong3|which kind of
时间说明|shi2 jian1 shuo1 ming2|description of timing
很久以前|hen3 jiu3 yi3 qian2|a long time ago
一定|yi2 ding4|definitely
十一月一日|shi2 yi1 yue4 yi1 ri4|November first
不久前|bu4 jiu3 qian2|a short time before now
没有|mei2 you3|does not have
确切日期|que4 qie4 ri4 qi1|an exact date
这里的|zhe4 li3 de5|in this usage, the
表示|biao3 shi4|indicates
这次|zhe4 ci4|this occurrence of
写名单|xie3 ming2 dan1|writing the roster
发生|fa1 sheng1|occurred
只|zhi3|only
完成|wan2 cheng2|completion
家里|jia1 li3|at home
做饭|zuo4 fan4|cook meals
旧锅|jiu4 guo1|old cooking pot
坏|huai4|broken
维修店|wei2 xiu1 dian4|repair shop
店员|dian4 yuan2|shop worker
新锅|xin1 guo1|new cooking pot
你|ni3|you
已经|yi3 jing1|already
买锅|mai3 guo1|buy a pot
说说|shuo1 shuo5|tell me about
购锅情况|gou4 guo1 qing2 kuang4|the pot purchase situation
社区|she4 qu1|community
写消息|xie3 xiao1 xi5|write a message
报告|bao4 gao4|report
一封信|yi4 feng1 xin4|a letter
请求帮助|qing3 qiu2 bang1 zhu4|request assistance
需要|xu1 yao4|need
毛毯|mao2 tan3|blankets
为|wei4|for
写信|xie3 xin4|write the letter
提出|ti2 chu1|give, put forward
具体理由|ju4 ti3 li3 you2|a concrete reason
报告写信|bao4 gao4 xie3 xin4|report the letter-writing
解释写信|jie3 shi4 xie3 xin4|explain writing the letter
目的|mu4 di4|purpose
一次|yi2 ci4|one occurrence
动作|dong4 zuo4|action
之前|zhi1 qian2|before
主语|zhu3 yu3|subject
之后|zhi1 hou4|after
本次练习|ben3 ci4 lian4 xi2|this practice task
要求|yao1 qiu2|requires
放|fang4|place
动词|dong4 ci2|verb
后面|hou4 mian4|after
前面|qian2 mian4|before
说的是|shuo1 de5 shi4|what is being discussed is
住在|zhu4 zai4|reside in
的人|de5 ren2|people who
不是说|bu2 shi4 shuo1|does not mean
出生在那里|chu1 sheng1 zai4 na4 li3|were born there
明确|ming2 que4|explicit
不等于|bu4 deng3 yu2|does not equal
日期|ri4 qi1|date
完成的|wan2 cheng2 de5|completed
日常动作|ri4 chang2 dong4 zuo4|everyday action
之前不久|zhi1 qian2 bu4 jiu3|a short time before
现在|xian4 zai4|now
指明|zhi3 ming2|specify
不|bu4|not
是|shi4|is
''')
# Only these manually chosen phrases are expanded; unmatched lexical material fails.
def seg(z,eid):
 out=[];at=0
 while at<len(z):
  if z[at].isspace():at+=1;continue
  if not z[at].isalnum():out.append(dict(surface=z[at],entry_id=None,gloss=None,pinyin=None));at+=1;continue
  matches=[k for k in M if z.startswith(k,at)]
  if not matches:raise ValueError('Unreviewed lexical span: '+z[at:])
  k=max(matches,key=len);py,en=M[k];out.append(dict(surface=k,entry_id=eid if k==('当地' if eid=='e000642' else '最近') else None,gloss=en,pinyin=py));at+=len(k)
 return out
def bi(z,e):return {'zh':z,'en':e}
def py(z,eid):return ' '.join(x['pinyin'] if x['pinyin'] else x['surface'] for x in seg(z,eid))
def item(z,ins,pay,g):return dict(text=z,instructions=ins,payload=pay,grammar_prerequisites=g)
I={'introduction':bi('学习词义和例句。','Study the meaning and example.'),'speaking':bi('根据情境，用目标词作答。','Respond to the situation using the target word.'),'writing':bi('写出你的回答，并说明理由。','Write a response and give a reason.')}
exposure={'required_attempt':'Withhold answer-equivalent material until first submission.','post_submission_only':['payload.translation_en','target token glosses in tokens and field_annotations','payload.questions[*].answer','payload.questions[*].explanation','payload.questions[*].evidence_quote','payload.questions[*].evidence_span','answer-equivalent pinyin/gloss support'], 'optional_assisted_view':'Any earlier reveal must be explicitly labeled assisted and cannot count as the required unassisted attempt.','renderer_enforcement':'not inspected; written metadata contract only','listening_transcript':'post_submission_only; transcript access before submission is assisted','shared_family':'Reading after exposure to this listening story is reuse, not unseen evidence.'}
allsem={}
for row in p['items']:
 eid=row['entry_id'];g=['g-svo'];S={}
 if eid=='e000642':
  intro='救援队培训员介绍安平镇的物资咨询。我们咨询当地居民。'
  S['introduction']=item(intro,I['introduction'],dict(explanation_en='In the relief trainer’s example, the established locality is Anping Town. In the direct phrase dangdi jumin, dangdi means local to that discussed place, so the phrase denotes its residents. It does not establish birthplace or the trainer’s own location. Only this bounded resident phrase is taught.',meaning_zh='修饰“居民”，表示居民住在所说地方，不说明出生地。',example={**bi(intro,'A relief-team trainer introduces the supplies consultation for Anping Town. We consult the residents of that place.'),'pinyin':py(intro,eid)},usage_notes=['Establish one place first. Put the target directly before the scaffolded resident noun, without a linking de in this practice frame. The phrase may be a simple subject or object. Other local senses remain unresolved.'],pronunciation_notes=['Citation reading dang1 di4; di4 is the place syllable, not neutral de.']),g+['g-possessive-de'])
  passage='这份调查文件讨论青河镇。研究员小林在海安市工作。他在文件里记录：“我采访当地居民。”文件还有问题和回答，管理员负责整理材料。'
  q=dict(id='q1',prompt=bi('采访对象住哪里？','Where do the interview participants reside?'),options=[dict(id=k,text=bi(z,e)) for k,z,e in [('A','居民住海安市。','The residents reside in Haian City.'),('B','居民住青河镇。','The residents reside in Qinghe Town.'),('C','居民住东山区。','The residents reside in Dongshan District.')]],answer='B',explanation=bi('这里“当地”指文件讨论的青河镇，不是研究员工作的地点，也不说明出生地。','Here the target means local to Qinghe Town, the place discussed by the file. It does not anchor residence to the researcher’s workplace or state a birthplace.'),evidence_quote='我采访当地居民。',target_dependent=True)
  scenario=bi('调查档案','Fieldwork file')
  speak='当地居民参加展览咨询。'
  S['speaking']=item(speak,I['speaking'],dict(scenario=bi('你是博物馆协调员。你给同事介绍南城区的展览咨询。南城区的居民参加。','You are a museum outreach coordinator briefing a visiting colleague about Nancheng District’s exhibition consultation. Residents of that district take part.'),goal=bi('用“当地居民”作主语，说明谁参加展览咨询。','Use the target resident phrase as the subject to identify who takes part in the exhibition consultation.'),opening=bi('我们讨论南城区。谁参加展览咨询？','We are discussing Nancheng District. Who takes part in the exhibition consultation?'),example_response={**bi(speak,'Residents of that discussed district take part in the exhibition consultation.'),'pinyin':py(speak,eid)},reference_visibility='post_submission_only',common_mistakes=[dict(mistake='居民当地参加展览咨询。',correction=speak)],completion_protocol='rehearsal_only',feedback_visibility='post_submission_only',correction_explanation_en='In this resident-description task, placing the target after the resident noun does not express the required direct modifier phrase. Put the target directly before the resident noun.'),g+['g-shi','g-possessive-de','g-question-word'])
  ref='我们讨论河口镇。当地居民了解乘车需要。我建议先咨询居民，再改进公共汽车服务，因为他们每天坐车。'
  S['writing']=item(ref,I['writing'],dict(task=bi('你是公共汽车服务志愿者。给规划员写短消息。我们讨论河口镇。用“当地居民”作主语，说居民了解乘车需要；建议先咨询居民，再改进公共汽车服务，并用“因为”解释这个建议：他们每天坐车。','You are a bus-service volunteer writing a short message to a planner about Hekou Town. Use the target resident phrase as subject to say residents understand bus travel needs. Recommend consulting residents before improving bus service, and use because to justify that recommendation: they ride the bus every day.'),target_construction='当地居民',expectations=bi('先说明当地居民了解乘车需要，再建议先咨询居民，再改进服务。用“因为他们每天坐车”解释这个建议。','State residents’ knowledge using the target phrase as subject. Recommend consulting residents before improving service. Because they ride every day must justify this recommendation.'),content_guidance={'0':'Off task or required consultation reason missing.','1':'Relevant recommendation with a stated but thin reason, or incomplete account of practical knowledge.','2':'States residents understand bus travel needs, recommends consultation before improvement, and justifies that recommendation with daily bus use.'},usage_guidance={'0':'Target absent or does not relate the residents to the established town.','1':'Target relation recognizable but resident modifier form or simple clause materially flawed.','2':'Correct direct target-plus-resident phrase as subject of a simple knowledge clause anchored to Hekou Town. Score independently of reason presence, quality or because-clause grammar.'},reference_response=ref,reference_details={**bi(ref,'We are discussing Hekou Town. Residents of that place understand bus travel needs. I recommend consulting residents before improving bus service because they ride the bus every day.'),'pinyin':py(ref,eid)},reference_explanation='The target denotes residents of the established town, without asserting birthplace or unanimous preferences. The because clause justifies consulting them before improvement: their daily use makes their knowledge useful to that decision.',acceptable_variation=['Equivalent town-anchored resident knowledge clauses and consultation recommendations with the same causal scope.'],common_failures=['Reason missing: content 0; a correct target phrase may still receive usage 2.','Treating the target as a birthplace label.','Giving bus improvement as the cause of daily travel reverses the intended reason.'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'),g+['g-possessive-de','g-time-before-verb','g-reason-yinwei'])
 else:
  g=['g-svo','g-time-before-verb','g-aspect-le']
  intro='小周最近买了一本小说。'
  S['introduction']=item(intro,I['introduction'],dict(explanation_en='Xiaozhou enjoys reading and reports a completed novel purchase while discussing reading interests. In this explicit-subject completed-action frame, the target places the purchase in an unspecified near past relative to this present report. It supplies no exact date. Completion marking supplies no recency. Other temporal and spatial uses remain unresolved.',meaning_zh='现在之前不久完成一次日常动作，不指定日期。',example={**bi(intro,'Xiaozhou recently bought a novel.'),'pinyin':py(intro,eid)},scenario=bi('爱好阅读的小周谈读书兴趣。','Xiaozhou, a hobby reader, talks about reading interests.'),usage_notes=['Practice explicit subject + target time expression + dynamic verb + completive particle + explicit object. No continuing habit, future event, spatial comparison or fixed day count is taught.'],pronunciation_notes=['Exact citation reading zui4 jin4; two fourth tones.']),g)
  passage='俱乐部的工作记录写着：“秘书小王最近写了活动名单。”这份名单包括姓名和分组。管理员负责保存记录，组织人员按照名单安排座位。'
  q=dict(id='q1',prompt=bi('文字支持哪种时间说明？','Which timing description does the wording support?'),options=[dict(id=k,text=bi(z,e)) for k,z,e in [('A','小王很久以前写了活动名单。','Xiaowang wrote the activity roster in the distant past.'),('B','小王一定在十一月一日写了活动名单。','Xiaowang definitely wrote the activity roster on November first.'),('C','小王不久前写了活动名单。','Xiaowang wrote the activity roster a short time before now.')]],answer='C',explanation=bi('这里的“最近”表示这次写名单发生在不久前，不说明确切日期。“了”只说明完成。','In this completed-action report, the target places this roster-writing in the near past without an exact date. The completion particle marks completion, not recency. November first could be possible, but the wording does not guarantee that date.'),evidence_quote='秘书小王最近写了活动名单。',target_dependent=True)
  scenario=bi('行政记录','Administrative record')
  speak='我最近买了新锅。'
  S['speaking']=item(speak,I['speaking'],dict(scenario=bi('你在家里做饭。旧锅坏了。你给维修店店员说明：你不久前已经买了新锅。','You cook at home. The old pot is broken. Tell the repair-shop worker that you already bought a replacement pot a short time ago.'),goal=bi('用“最近”报告买锅。','Report the completed replacement purchase using explicit subject + target time expression + bought + new pot.'),opening=bi('旧锅坏了。说说你的购锅情况。','The old pot is broken. Tell me about your pot purchase.'),example_response={**bi(speak,'I recently bought a new pot.'),'pinyin':py(speak,eid)},reference_visibility='post_submission_only',common_mistakes=[dict(mistake='我最近了买新锅。',correction=speak)],correction_explanation_en='For the practiced completed purchase, the completive particle follows the buying verb, not the time expression.',feedback_visibility='post_submission_only',completion_protocol='rehearsal_only'),g+['g-location-zai'])
  ref='我最近写了一封信。我写信请求帮助，因为社区需要毛毯。'
  S['writing']=item(ref,I['writing'],dict(task=bi('你是社区志愿者。给协调员写消息。用“最近”报告你不久前写了一封信。再说明你写信请求帮助，并用“因为”解释写信请求帮助的理由：社区需要毛毯。','You are a community volunteer updating a coordinator. Use explicit subject + target time expression + wrote + a letter to report completed letter-writing in the near past. Then state that you wrote to request help and use because to explain why you wrote requesting help: the community needs blankets.'),target_construction='我最近写了一封信。',expectations=bi('用“最近”报告写信。说明写信请求帮助，并用“因为社区需要毛毯”解释写信请求帮助的理由。','Report the completed letter-writing with the target expression. State the assistance-request purpose and explain writing to request help with because the community needs blankets.'),content_guidance={'0':'Off task or required reason for writing to request help missing.','1':'Relevant letter update with a stated but thin reason, or incomplete assistance-request purpose.','2':'Reports near-past completed letter-writing, states its assistance-request purpose and concretely explains writing to request help by the community need for blankets.'},usage_guidance={'0':'Target absent or wrong meaning in the reported completed action.','1':'Near-past target meaning recognizable but subject-target-verb-completive-object construction materially flawed.','2':'Correct explicit subject + target + wrote + completive particle + explicit letter object, referring to completed near-past writing. Judge independently of reason presence, quality and because-clause form.'},reference_response=ref,reference_details={**bi(ref,'I recently wrote a letter. I wrote to request assistance because the community needs blankets.'),'pinyin':py(ref,eid)},reference_explanation='The first sentence reports completed letter-writing in an unspecified near past. The second sentence gives requesting assistance as the purpose of writing; community need for blankets is the reason for writing to request that help. It does not explain the calendar timing.',acceptable_variation=['Another explicit volunteer subject with the same target-verb-completive-letter frame, and a concrete reason that justifies writing to request help.'],common_failures=['No reason: content 0 even if the independent target usage earns 2.','A thin reason earns content 1; assess target usage separately.','Explaining why blankets are needed without explaining writing to request assistance misses the required causal scope.'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'),g+['g-shi','g-reason-yinwei'])
 for kind in ['listening','reading']:
  pay=dict(scenario=scenario,questions=[copy.deepcopy(q)],pinyin=py(passage,eid),translation_en=('This fieldwork document discusses Qinghe Town. Researcher Xiaolin works in Haian City. In the document he records: “I interview residents of that discussed place.” The document also contains questions and answers, and an administrator organizes the material.' if eid=='e000642' else 'The club’s work record reads: “Secretary Xiaowang recently wrote the activity roster.” This roster includes names and group assignments. An administrator keeps the records, and organizing staff arrange seats according to the roster.'),metadata={'exposure_policy':exposure,'support_scope':'All non-target glosses are explicit contextual scaffolds. Residents has no residence-place gloss. Completive particle has no recency gloss. Target gloss is hidden until submission.'})
  if kind=='listening':pay.update(speakers=[dict(id='narrator',role='Neutral file narrator')],turns=[dict(speaker='narrator',text=passage)],delivery_notes=['Neutral reading; no extra deictic or timing cues.'],pronunciation_notes=['Use the exact target citation reading; natural phrase prosody.'],rate_han_per_minute=180,estimated_seconds=0,audio_status='not_produced')
  S[kind]=item(passage,p['receptive_directions'][kind],pay,g+(['g-location-zai','g-possessive-de','g-question-word','g-negation-bu','g-shi'] if eid=='e000642' else ['g-possessive-de','g-location-zai','g-question-word','g-negation-bu']))
 for kind,a in S.items():
  a['segments']=seg(a['text'],eid)
  a['field_segments']=[dict(path=path,segments=seg(z,eid)) for path,z in field_coverage.discover_fields(a)]
 allsem[eid]=S
 starter.save(OUT/(eid+'-semantic-r2.json'),S)
 bundle=starter.assemble(json.loads((ROOT/row['objective_path']).read_text()),row['job'],json.loads((OUT/(eid+'-semantic-r2.json')).read_text()))
 starter.save(OUT/(eid+'-dry-bundle-r2.json'),bundle)
 print(eid,'OK',[(a['type'],a['difficulty']['han_characters']) for a in bundle['assets']])
starter.save(OUT/'manual-contextual-map-r2.json',{z:{'pinyin':py,'gloss':en} for z,(py,en) in M.items()})
