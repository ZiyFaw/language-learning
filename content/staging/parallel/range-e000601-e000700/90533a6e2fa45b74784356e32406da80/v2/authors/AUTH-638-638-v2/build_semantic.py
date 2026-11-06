import json,sys,copy,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[9]
# Resolve the pinned repository without relying on invocation cwd.
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'content/production/starter/starter.py').exists())
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter
from field_coverage import discover_fields
OWN=Path(__file__).parent
PACKET=OWN.parents[1]/'packets/AUTH-638-638-v2.json'
p=json.loads(PACKET.read_text()); binding=p['items'][0]; obj=json.loads((ROOT/binding['objective_path']).read_text()); job=binding['job']
def bi(zh,en):return {'zh':zh,'en':en}
intro='小班的学生全部读这本书。'
passage='这是河边工坊的工作记录。木工组的成员全部戴防护眼镜。他们平时在这里做木桌，记录员小林每天写工作笔记，今天的笔记放在门口。'
speak='我们家的成员全部吃素食。'
write='志愿队的成员全部学手语，因为他们服务聋人。'
q={'id':'q1','prompt':bi('木工组的成员戴防护眼镜的情况是什么？','Which coverage does the report give for the craft group members wearing protective glasses?'),'options':[{'id':'A','text':bi('只有部分成员戴防护眼镜。','Only some, but not all, members wear protective glasses.')},{'id':'B','text':bi('每位成员都戴防护眼镜。','Every member wears protective glasses.')},{'id':'C','text':bi('没有成员戴防护眼镜。','No members wear protective glasses.')}],'answer':'B','explanation':bi('这里的全部表示木工组中每个成员都做戴防护眼镜这个动作。','Here the target means every member of the identified craft group performs the stated action of wearing protective glasses, with no member excepted.'),'evidence_quote':'木工组的成员全部戴防护眼镜。','target_dependent':True}
receptive={'scenario':bi('河边工坊的工作记录。','A work note from the Riverside Workshop.'),'questions':[q],'pinyin':'zhe4 shi4 he2 bian1 gong1 fang2 de5 gong1 zuo4 ji4 lu4. mu4 gong1 zu3 de5 cheng2 yuan2 quan2 bu4 dai4 fang2 hu4 yan3 jing4. ta1 men5 ping2 shi2 zai4 zhe4 li3 zuo4 mu4 zhuo1, ji4 lu4 yuan2 xiao3 lin2 mei3 tian1 xie3 gong1 zuo4 bi3 ji4, jin1 tian1 de5 bi3 ji4 fang4 zai4 men2 kou3.','translation_en':'This is the work record from the Riverside Workshop. All the craft group members wear protective glasses. They usually make wooden tables here. The recorder, Xiaolin, writes work notes every day; today’s notes are placed at the entrance.','support_visibility':{'translation_en':'post_submission_only','target_gloss':'post_submission_only','answer_explanation':'post_submission_only','target_annotation_gloss':'post_submission_only','answer_key_and_evidence':'post_submission_only'},'required_comprehension_policy':'For required comprehension, withhold passage translation, target gloss in every annotation, key, explanation, and answer evidence until submission. Neutral support glosses for the group and wearing protective glasses may be shown. These are authored visibility requirements; no renderer behavior is claimed.'}
semantic={
'introduction':{'text':intro,'instructions':bi('看例句，学习全部的用法。','Read the example and learn this use of the target.'),'payload':{'explanation_en':'In an identified group of people, every member performs the stated action, with no exception. Place the target after the group subject and before the action verb. Here the small-class students are the group; reading this designated book is the action. This does not assert finishing the book or acting simultaneously.','meaning_zh':'已明确的一组人中，每个成员都做所说的动作。','example':{'zh':intro,'en':'All the students in the small class read this book.','pinyin':'xiao3 ban1 de5 xue2 sheng5 quan2 bu4 du2 zhe4 ben3 shu1.'},'usage_notes':['Practice only the affirmative identified person-group subject + target + action frame. Subject-member coverage does not mean all objects, completion, or simultaneous action. The small class and this book are supplied referents; no classifier knowledge is assumed.'],'pronunciation_notes':'Use the frozen reading quan2 bu4.'},'grammar_prerequisites':['g-svo','g-possessive-de']},
'listening':{'text':passage,'instructions':p['receptive_directions']['listening'],'payload':{**copy.deepcopy(receptive),'speakers':[{'id':'narrator','role':'neutral reader of the workshop note'}],'turns':[{'speaker':'narrator','text':passage}],'delivery_notes':'Read neutrally; no emphatic cue on the target. Script only; no recording produced.','pronunciation_notes':'Target citation reading quan2 bu4.','audio_status':'not_produced'},'grammar_prerequisites':['g-svo','g-possessive-de']},
'reading':{'text':passage,'instructions':p['receptive_directions']['reading'],'payload':copy.deepcopy(receptive),'grammar_prerequisites':['g-svo','g-possessive-de']},
'speaking':{'text':speak,'instructions':bi('用全部告诉主人你家的饮食习惯。','Use the target to tell the host your household’s dietary practice.'),'payload':{'scenario':bi('你向主人介绍你家。你家的每个成员都吃素食。','You are telling a host about your household. Every household member eats vegetarian food.'),'goal':bi('用我们家的成员作主语，用全部说明吃素食的范围。','Use “the members of our household” as the subject and the target before “eat vegetarian food” to state that the practice covers every member.'),'opening':bi('请告诉我，你家的成员吃什么？','Please tell me what the members of your household eat.'),'example_response':{'zh':speak,'en':'All the members of our household eat vegetarian food.','pinyin':'wo3 men5 jia1 de5 cheng2 yuan2 quan2 bu4 chi1 su4 shi2.'},'reference_visibility':'post_submission_only','common_mistakes':[{'mistake':'我们家的成员吃全部素食。','correction':speak,'explanation_en':'The misplaced target attaches to food, which does not express the required member coverage. Put it after the household-member subject and before the verb. This correction practices the selected frame; it does not declare all other target constructions ungrammatical.'}],'completion_protocol':'rehearsal_only','feedback_visibility':'post_submission_only'},'grammar_prerequisites':['g-svo','g-possessive-de']},
'writing':{'text':write,'instructions':bi('用全部写志愿队的学习情况，并说明原因。','Use the target to write about the volunteer team’s learning practice and give a reason.'),'payload':{'task':bi('你是志愿队协调员，给服务伙伴写话。志愿队的每个成员都学手语，原因是他们服务聋人。用志愿队的成员作主语，用全部写学手语的情况，并用因为写这个学习行为的原因。','As the volunteer coordinator, write to a service partner. Every volunteer team member studies sign language because they serve deaf people. Use “the members of the volunteer team” as subject, use the target before “study sign language” to report their practice, and use “because” to give this supplied reason for studying sign language.'),'target_construction':'Identified volunteer-team member subject + 全部 + 学手语; a separate 因为 clause explains that learning practice.','expectations':bi('写明成员范围、学手语的行为和服务聋人的原因。','State coverage of the members, the action of studying sign language, and serving deaf people as the reason for that learning.'),'content_guidance':{'0':'No required reason, off task, or uninterpretable response. Missing reason scores content 0 even when the target clause is correct.','1':'Partially addresses the supplied situation; a reason is present but thin or unclear.','2':'Reports that the identified volunteer team members study sign language and coherently explains that this is because they serve deaf people.'},'usage_guidance':{'0':'Target absent or used with the wrong meaning, including a scope that does not cover the identified team members.','1':'Intended universal member coverage is recoverable, but placement or the target construction needs correction.','2':'Natural affirmative person-group subject + target + action predicate with correct every-member scope. Score usage independently of a missing reason or unrelated reason-clause grammar; unrelated errors affect content only if they obscure the reason.'},'reference_response':write,'reference_translation_en':'All the volunteer team members study sign language because they serve deaf people.','reference_pinyin':'zhi4 yuan4 dui4 de5 cheng2 yuan2 quan2 bu4 xue2 shou3 yu3, yin1 wei4 ta1 men5 fu2 wu4 long2 ren2.','reference_explanation':'The target quantifies the identified team members: each performs the stated learning action. The because clause gives serving deaf people as the reason for studying sign language. It does not justify a separate recommendation.','acceptable_variation':['The supplied service reason may be expressed in a separate short sentence beginning with because, provided it clearly explains studying sign language. Keep the explicit volunteer-member subject and the selected affirmative target placement.'],'common_failures':['Giving no reason: content 0; still assess the target clause independently.','Moving the target to the object fails the selected subject-member scope.'],'reference_visibility':'post_submission_only','reason_required':True,'missing_reason_content_score':0,'thin_reason_content_score':1,'feedback_visibility':'post_submission_only'},'grammar_prerequisites':['g-svo','g-possessive-de','g-reason-yinwei']}}
# Each phrase below was manually selected with a contextual reading and gloss.
TABLE='''全部|quan2 bu4|all members of the identified subject group performing the stated action
小班|xiao3 ban1|small class
的|de5|modifier marker
学生|xue2 sheng5|students
读|du2|read
这本书|zhe4 ben3 shu1|this designated book
看|kan4|look at
例句|li4 ju4|example sentence
学习|xue2 xi2|learn
用法|yong4 fa3|usage
已明确的|yi3 ming2 que4 de5|already identified
一组人|yi4 zu3 ren2|a group of people
中|zhong1|within
每个成员|mei3 ge4 cheng2 yuan2|every member
都|dou1|in every case
做|zuo4|perform or make
所说的|suo3 shuo1 de5|the stated
动作|dong4 zuo4|action
这是|zhe4 shi4|this is
河边工坊|he2 bian1 gong1 fang2|Riverside Workshop
工作记录|gong1 zuo4 ji4 lu4|work record
木工组|mu4 gong1 zu3|craft group
成员|cheng2 yuan2|members
戴|dai4|wear on the face
防护眼镜|fang2 hu4 yan3 jing4|protective glasses
他们|ta1 men5|they
平时|ping2 shi2|usually
在这里|zai4 zhe4 li3|at this location
木桌|mu4 zhuo1|wooden tables
记录员|ji4 lu4 yuan2|recorder
小林|xiao3 lin2|Xiaolin
每天|mei3 tian1|every day
写|xie3|write
工作笔记|gong1 zuo4 bi3 ji4|work notes
今天|jin1 tian1|today
笔记|bi3 ji4|notes
放在|fang4 zai4|are placed at
门口|men2 kou3|entrance
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
这个问题|zhe4 ge4 wen4 ti2|this question
短文|duan3 wen2|passage
情况|qing2 kuang4|situation
是什么|shi4 shen2 me5|is what
只有|zhi3 you3|only
部分|bu4 fen5|some but not all
每位成员|mei3 wei4 cheng2 yuan2|every member
没有成员|mei2 you3 cheng2 yuan2|no members
这里的|zhe4 li3 de5|as used here
表示|biao3 shi4|means
这个动作|zhe4 ge4 dong4 zuo4|this action
我们家|wo3 men5 jia1|our household
吃|chi1|eat
素食|su4 shi2|vegetarian food
用|yong4|use
告诉|gao4 su5|tell
主人|zhu3 ren2|host
你家|ni3 jia1|your household
饮食习惯|yin3 shi2 xi2 guan4|dietary practice
你|ni3|you
向|xiang4|to
介绍|jie4 shao4|introduce
作主语|zuo4 zhu3 yu3|as the subject
说明|shuo1 ming2|state
范围|fan4 wei2|coverage
请|qing3|please
我|wo3|me
什么|shen2 me5|what
志愿队|zhi4 yuan4 dui4|volunteer team
学|xue2|study
手语|shou3 yu3|sign language
因为|yin1 wei4|because
服务|fu2 wu4|serve
聋人|long2 ren2|deaf people
并|bing4|and
原因|yuan2 yin1|reason
是|shi4|are or is
协调员|xie2 tiao2 yuan2|coordinator
给|gei3|to
伙伴|huo3 ban4|partner
写话|xie3 hua4|write a message
原因是|yuan2 yin1 shi4|the reason is
这个|zhe4 ge4|this
行为|xing2 wei2|action
写明|xie3 ming2|state in writing
和|he2|and
学习行为|xue2 xi2 xing2 wei2|learning action'''
lookup={s:(py,g) for s,py,g in (line.split('|') for line in TABLE.splitlines())}
keys=sorted(lookup,key=len,reverse=True)
def segments(text):
 out=[];at=0
 while at<len(text):
  c=text[at]
  if c.isspace():at+=1;continue
  if c in '。，、？：；！':out.append({'surface':c,'entry_id':None,'pinyin':None,'gloss':None});at+=1;continue
  hit=next((s for s in keys if text.startswith(s,at)),None)
  if not hit:raise ValueError(f'Unannotated authored text: {text[at:]} in {text}')
  py,g=lookup[hit];out.append({'surface':hit,'entry_id':'e000638' if hit=='全部' else None,'pinyin':py,'gloss':g});at+=len(hit)
 return out
for item in semantic.values():
 item['segments']=segments(item['text'])
 item['field_segments']=[{'path':path,'segments':segments(text)} for path,text in discover_fields(item)]
out=OWN/'e000638-semantic.json'
assert not out.exists()
out.write_text(json.dumps(semantic,ensure_ascii=False,indent=2)+'\n')
# Reload saved bytes: this is the semantic input used in the dry assembly.
saved=json.loads(out.read_bytes()); bundle=starter.assemble(obj,job,saved)
errors=starter.validate_bundle(bundle); assert not errors,errors
(OWN/'e000638-dry-assembled.json').write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'semantic':str(out.relative_to(ROOT)),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'han':sum('\u3400'<=c<='\u9fff' for c in passage),'validation_errors':errors}))
