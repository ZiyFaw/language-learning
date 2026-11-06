from pathlib import Path
import sys,json,copy
R=Path('/workspace/mandarin-starter-v2-d9ee1b41');sys.path.insert(0,str(R/'content/production/starter'));import starter,field_coverage
B=R/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2';O=B/'authors/AUTH-640-641-v2';P=json.loads((B/'packets/AUTH-640-641-v2.json').read_bytes())
def bi(zh,en):return {'zh':zh,'en':en}
def item(text,instructions,payload,grammar):return {'text':text,'instructions':instructions,'payload':payload,'grammar_prerequisites':grammar}
S={}
for eid in ['e000640','e000641']:
 a=eid=='e000640'
 target='发表' if a else '宣布'
 intro='记者定期发表旅行文章。' if a else '经理定期宣布人员安排决定。'
 ie='The journalist regularly publishes travel articles.' if a else 'The manager regularly announces staffing decisions.'
 meaning='出版书面文章，供读者阅读。' if a else '使有关人员知道机构的决定。'
 explanation=('Here fa biao means publishing a written article: making the text available to readers as a publication. A community journalist describes this regular practice; writing a draft alone does not assert publication.' if a else 'Here xuan bu means announcing an organizational decision: making it known to an audience. An employee delegate describes the manager’s regular staffing communication at coordination sessions. Announcing does not itself mean reaching or implementing the decision.')
 passage=('研究协会的工作记录分为三栏：主题、工作、备注。主题是安全文章。协会定期发表这篇文章。记录员整理材料，也检查每一栏的文字。' if a else '基金会的工作记录分为三栏：主题、工作、备注。主题是资助分配决定。委员会定期宣布这项决定。记录员整理材料，也检查每一栏的文字。')
 trans=('The research association’s work record has three columns: topic, work and notes. The topic is a safety article. The association regularly publishes this article. The records clerk organizes materials and also checks the wording in each column.' if a else 'The foundation’s work record has three columns: topic, work and notes. The topic is a grant-allocation decision. The committee regularly announces this decision. The records clerk organizes materials and also checks the wording in each column.')
 pinyin=('yan2 jiu1 xie2 hui4 de5 gong1 zuo4 ji4 lu4 fen1 wei2 san1 lan2: zhu3 ti2, gong1 zuo4, bei4 zhu4. zhu3 ti2 shi4 an1 quan2 wen2 zhang1. xie2 hui4 ding4 qi1 fa1 biao3 zhe4 pian1 wen2 zhang1. ji4 lu4 yuan2 zheng3 li3 cai2 liao4, ye3 jian3 cha2 mei3 yi1 lan2 de5 wen2 zi4.' if a else 'ji1 jin1 hui4 de5 gong1 zuo4 ji4 lu4 fen1 wei2 san1 lan2: zhu3 ti2, gong1 zuo4, bei4 zhu4. zhu3 ti2 shi4 zi1 zhu4 fen1 pei4 jue2 ding4. wei3 yuan2 hui4 ding4 qi1 xuan1 bu4 zhe4 xiang4 jue2 ding4. ji4 lu4 yuan2 zheng3 li3 cai2 liao4, ye3 jian3 cha2 mei3 yi1 lan2 de5 wen2 zi4.')
 opts=([bi('协会定期进行这篇安全文章的起草工作。','The association regularly drafts this safety article.'),bi('协会定期进行这篇安全文章的出版工作。','The association regularly publishes this safety article.'),bi('协会定期进行这篇安全文章的修改工作。','The association regularly revises this safety article.')] if a else [bi('委员会定期讨论这项资助分配决定。','The committee regularly discusses this grant-allocation decision.'),bi('委员会定期作出这项资助分配决定。','The committee regularly reaches this grant-allocation decision.'),bi('委员会定期传达这项资助分配决定。','The committee regularly communicates this grant-allocation decision to an audience.')])
 exp=bi('发表在这里指文章的出版，不只是起草或修改。','Here fa biao reports publication of the article for readers, rather than merely drafting or revising it. This does not deny that drafting or revision may also occur.') if a else bi('宣布在这里指使有关人员知道决定，不只是讨论或作出决定。','Here xuan bu reports making the organizational decision known to an audience, rather than merely discussing or reaching it. Those other actions may also occur.')
 quote='协会定期发表这篇文章。' if a else '委员会定期宣布这项决定。'
 q={'id':'q1','prompt':bi('记录说明协会定期做什么？','Which action does the record report as the association’s regular practice?') if a else bi('记录说明委员会定期做什么？','Which action does the record report as the committee’s regular practice?'),'options':[{'id':k,'text':v} for k,v in zip('ABC',opts)],'answer':'B' if a else 'C','explanation':exp,'evidence_quote':quote,'evidence_span':{'start':0,'end':1},'target_dependent':True}
 scenario=bi('研究协会的工作记录','A research association work record') if a else bi('基金会的工作记录','A foundation work record')
 receptive={'scenario':scenario,'questions':[q],'pinyin':pinyin,'translation_en':trans,'exposure_policy':{'required_attempt':'unassisted','translation_en_visibility':'post_submission_only','target_gloss_visibility':'post_submission_only','question_explanation_visibility':'post_submission_only','answer_and_evidence_visibility':'post_submission_only','listening_transcript_visibility':'post_submission_only','optional_assisted_view':'Any early reveal of translation, target gloss or explanation is assisted exposure and cannot satisfy the required unassisted attempt.','renderer_enforcement':'Not inspected; written draft metadata only.','support_policy':'Non-target contextual scaffolds may be available equally; target gloss and any chunk spanning its meaning are withheld.'}}
 speak='杂志定期发表技巧文章。' if a else '委员会定期宣布电梯维修决定。'
 sp_en='The magazine regularly publishes technique articles.' if a else 'The committee regularly announces lift-repair decisions.'
 sp_scene=bi('你是杂志编辑。作者询问杂志的惯例：杂志定期出版技巧文章。','You are a magazine editor. A prospective contributor asks about the magazine’s regular practice: it regularly publishes technique articles.') if a else bi('你是居民代表。租客询问委员会的职责：委员会定期传达电梯维修决定。','You represent residents. A tenant asks about the committee’s role: it regularly communicates lift-repair decisions to the relevant people.')
 goal=bi('用杂志、定期、发表、技巧文章说明惯例。','Explain the regular practice using magazine + regularly + fa biao + technique articles.') if a else bi('用委员会、定期、宣布、电梯维修决定说明职责。','Explain the role using committee + regularly + xuan bu + lift-repair decisions.')
 opening=bi('我是作者。杂志定期做什么？','I am a contributor. What does the magazine regularly do?') if a else bi('我是租客。委员会定期做什么？','I am a tenant. What does the committee regularly do?')
 ref='小组定期发表健康文章，因为这些文章帮助家庭了解症状。' if a else '理事会定期宣布经费使用决定，因为这些信息帮助会员安排志愿活动。'
 ref_en='The group regularly publishes health articles because these articles help families understand symptoms.' if a else 'The board regularly announces spending decisions because this information helps members plan volunteer activities.'
 task=bi('你是患者倡导小组的组织者。写给志愿者，用小组、定期、发表、健康文章说明惯例，并用因为解释理由：这些文章帮助家庭了解症状。','You organize a patient-advocacy group. Write to volunteers using group + regularly + fa biao + health articles to state the practice, and use because to explain why: these articles help families understand symptoms.') if a else bi('你是非营利组织的理事会秘书。写给会员，用理事会、定期、宣布、经费使用决定说明惯例，并用因为解释理由：这些信息帮助会员安排志愿活动。','You are a nonprofit board secretary. Write to members using board + regularly + xuan bu + spending decisions to state the practice, and use because to explain why: this information helps members plan volunteer activities.')
 expect=bi('用发表说明小组的惯例，用文章帮助家庭了解症状这一点解释理由。','Use fa biao to state the group’s practice and explain it with the articles’ benefit of helping families understand symptoms.') if a else bi('用宣布说明理事会的惯例，用信息帮助会员安排志愿活动这一点解释理由。','Use xuan bu to state the board’s practice and explain it with the information’s benefit for members’ volunteer planning.')
 S[eid]={
 'introduction':item(intro,bi('看例句，学习词义。','Read the example and learn the selected meaning.'),{'explanation_en':explanation,'meaning_zh':meaning,'example':{'zh':intro,'en':ie,'pinyin':'ji4 zhe3 ding4 qi1 fa1 biao3 lv3 xing2 wen2 zhang1' if a else 'jing1 li3 ding4 qi1 xuan1 bu4 ren2 yuan2 an1 pai2 jue2 ding4'},'usage_notes':['Selected practice: explicit subject + main verb + written-article noun object; regular affirmative practice only.' if a else 'Selected practice: explicit organization or representative subject + main verb + identified decision noun object; regular affirmative practice only.','Other objects, aspect, modal, negative and extended frames are outside this frozen practice.'],'pronunciation_notes':'Use the source citation reading fa1 biao3.' if a else 'Use the source citation reading xuan1 bu4.'},['g-svo']),
 'listening':item(passage,P['receptive_directions']['listening'],{**copy.deepcopy(receptive),'speakers':[{'id':'clerk','role':'Records clerk reading a neutral workflow note'}],'delivery_notes':'One neutral narrator; no expressive cue to the answer.','turns':[{'speaker':'clerk','text':passage}],'pronunciation_notes':'Citation target reading '+('fa1 biao3' if a else 'xuan1 bu4')+'.','rate_han_per_minute':180,'estimated_seconds':0,'audio_status':'not_produced'},['g-svo','g-possessive-de','g-shi']),
 'reading':item(passage,P['receptive_directions']['reading'],copy.deepcopy(receptive),['g-svo','g-possessive-de','g-shi']),
 'speaking':item(speak,bi('按情境回答。','Respond according to the situation.'),{'scenario':sp_scene,'goal':goal,'opening':opening,'example_response':{'zh':speak,'en':sp_en,'pinyin':'za2 zhi4 ding4 qi1 fa1 biao3 ji4 qiao3 wen2 zhang1' if a else 'wei3 yuan2 hui4 ding4 qi1 xuan1 bu4 dian4 ti1 wei2 xiu1 jue2 ding4'},'reference_visibility':'post_submission_only','common_mistakes':[{'mistake':'杂志定期发表作者。' if a else '委员会定期宣布电梯。','correction':speak}],'mistake_explanation_en':'The selected object is the written article, not its author.' if a else 'The selected object is the repair decision, not the lift itself.','common_mistakes_visibility':'post_submission_only','completion_protocol':'rehearsal_only'},['g-svo','g-shi','g-possessive-de']),
 'writing':item(ref,bi('完成写作练习。','Complete the writing task.'),{'task':task,'target_construction':'explicit group subject + fa biao + health-article noun object' if a else 'explicit board subject + xuan bu + spending-decision noun object','expectations':expect,'content_guidance':{'0':'No required reason, irrelevant or uninterpretable response.','1':'Relevant response with a stated but thin or unclear reason, or incomplete supplied facts.','2':'States the regular organizational practice and coherently explains it with the supplied benefit for families.' if a else 'States the regular board practice and coherently explains it with the supplied benefit for member planning.'},'usage_guidance':{'0':'Target absent or wrong meaning.','1':'The selected sense is recoverable but the explicit subject, transitive relation or noun object needs correction.','2':'Natural explicit group + fa biao + health-article object in the selected publication sense. Reason presence or because-clause grammar does not control this score.' if a else 'Natural explicit board + xuan bu + spending-decision noun object in the selected announcement sense. Reason presence or because-clause grammar does not control this score.'},'reference_response':ref,'reference_translation_en':ref_en,'reference_explanation':'The because clause justifies the group’s publication practice with the benefit of helping families understand symptoms; it does not explain why symptoms occur.' if a else 'The because clause justifies the board’s announcement practice with the benefit for members’ volunteer planning; it does not explain why the spending decision was made.','acceptable_variation':['A separate sentence may give the same coherent reason. Preserve the explicit subject, selected target sense and noun object.'],'common_failures':['Missing reason gives content 0; a stated thin reason gives content 1. Score target usage independently, including usage 2 when an otherwise correct target clause lacks the required reason.'],'reference_visibility':'post_submission_only','feedback_visibility':'post_submission_only','reason_required':True,'missing_reason_content_score':0,'thin_reason_content_score':1},['g-svo','g-reason-yinwei'])}
# Author-chosen contextual phrase map. No dictionary lookup or candidate selection.
M={}
def add(surface,pinyin,gloss):M[surface]=(pinyin,gloss)
DATA='''研究协会|yan2 jiu1 xie2 hui4|research association
协会|xie2 hui4|association
基金会|ji1 jin1 hui4|foundation
委员会|wei3 yuan2 hui4|committee
理事会|li3 shi4 hui4|board
的|de5|modifier marker
工作记录|gong1 zuo4 ji4 lu4|work record
记录员|ji4 lu4 yuan2|records clerk
记录|ji4 lu4|record
分为|fen1 wei2|is divided into
三栏|san1 lan2|three columns
每一栏|mei3 yi1 lan2|each column
主题|zhu3 ti2|topic
工作|gong1 zuo4|work
备注|bei4 zhu4|notes
是|shi4|is
安全文章|an1 quan2 wen2 zhang1|safety article
资助分配决定|zi1 zhu4 fen1 pei4 jue2 ding4|grant-allocation decision
定期|ding4 qi1|regularly
这篇|zhe4 pian1|this (article classifier)
这项|zhe4 xiang4|this (decision classifier)
文章|wen2 zhang1|article
决定|jue2 ding4|decision (noun)
整理|zheng3 li3|organizes
材料|cai2 liao4|materials
也|ye3|also
检查|jian3 cha2|checks
文字|wen2 zi4|wording
记者|ji4 zhe3|journalist
旅行文章|lv3 xing2 wen2 zhang1|travel articles
经理|jing1 li3|manager
人员安排决定|ren2 yuan2 an1 pai2 jue2 ding4|staffing decisions
出版|chu1 ban3|publication (making written text available as a publication)
书面文章|shu1 mian4 wen2 zhang1|written articles
供|gong1|for the use of
读者|du2 zhe3|readers
阅读|yue4 du2|to read
使|shi3|cause to
有关人员|you3 guan1 ren2 yuan2|relevant people
知道|zhi1 dao4|know
机构|ji1 gou4|organization
看|kan4|read or look at
例句|li4 ju4|example sentence
学习|xue2 xi2|learn
词义|ci2 yi4|word meaning
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
这个问题|zhe4 ge5 wen4 ti2|this question
读|du2|read
短文|duan3 wen2|short passage
说明|shuo1 ming2|explain or indicate
做什么|zuo4 shen2 me5|do what
进行|jin4 xing2|carry out
起草|qi3 cao3|drafting
修改|xiu1 gai3|revision of wording
讨论|tao3 lun4|discuss
作出|zuo4 chu1|reach or make (a decision)
传达|chuan2 da2|communicate to relevant people
在这里|zai4 zhe4 li3|in this context
指|zhi3|means
不只是|bu4 zhi3 shi4|not merely
或|huo4|or
按|an4|according to
情境|qing2 jing4|situation
你|ni3|you
我|wo3|I
杂志|za2 zhi4|magazine
编辑|bian1 ji2|editor
作者|zuo4 zhe3|author or contributor
询问|xun2 wen4|asks about
惯例|guan4 li4|regular practice
技巧文章|ji4 qiao3 wen2 zhang1|technique articles
居民代表|ju1 min2 dai4 biao3|residents’ representative
租客|zu1 ke4|tenant
职责|zhi2 ze2|role or duties
电梯维修决定|dian4 ti1 wei2 xiu1 jue2 ding4|lift-repair decisions
电梯|dian4 ti1|lift
用|yong4|use
小组|xiao3 zu3|group
健康文章|jian4 kang1 wen2 zhang1|health articles
因为|yin1 wei4|because
这些文章|zhe4 xie1 wen2 zhang1|these articles
这些信息|zhe4 xie1 xin4 xi1|this information
帮助|bang1 zhu4|help
家庭|jia1 ting2|families
了解|liao3 jie3|understand
症状|zheng4 zhuang4|symptoms
经费使用决定|jing1 fei4 shi3 yong4 jue2 ding4|spending decisions
会员|hui4 yuan2|members
安排|an1 pai2|plan
志愿活动|zhi4 yuan4 huo2 dong4|volunteer activities
完成|wan2 cheng2|complete
写作练习|xie3 zuo4 lian4 xi2|writing exercise
患者倡导小组|huan4 zhe3 chang4 dao3 xiao3 zu3|patient-advocacy group
组织者|zu3 zhi1 zhe3|organizer
写给|xie3 gei3|write to
志愿者|zhi4 yuan4 zhe3|volunteers
并|bing4|and
解释|jie3 shi4|explain
理由|li3 you2|reason
非营利组织|fei1 ying2 li4 zu3 zhi1|nonprofit organization
秘书|mi4 shu1|secretary
这一点|zhe4 yi1 dian3|this point
信息|xin4 xi1|information'''
for row in DATA.splitlines():add(*row.split('|'))
def segments(text,eid):
 obj=next(i['objective'] for i in P['items'] if i['entry_id']==eid);target='发表' if eid=='e000640' else '宣布'; keys=sorted([*M,target],key=len,reverse=True);out=[];at=0
 while at<len(text):
  if text[at].isspace():at+=1;continue
  if not text[at].isalnum():out.append({'surface':text[at],'entry_id':None,'gloss':None,'pinyin':None});at+=1;continue
  k=next((k for k in keys if text.startswith(k,at)),None)
  if not k:raise ValueError((eid,text,at,text[at:]))
  py,gloss=(obj['pronunciation']['pinyin_numbered'],obj['meaning_en']) if k==target else M[k]
  out.append({'surface':k,'entry_id':eid if k==target else None,'pinyin':py,'gloss':gloss});at+=len(k)
 return out
for eid,s in S.items():
 for kind,it in s.items():
  it['segments']=segments(it['text'],eid);it['field_segments']=[{'path':path,'segments':segments(t,eid)} for path,t in field_coverage.discover_fields(it)]
 starter.save(O/(eid+'-semantic-001.json'),s)
print('saved semantic sources')
