import json,sys,hashlib,re,copy
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41')
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter,field_coverage
R=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'
P=R/'packets/AUTH-646-646-v2.json'; packet=json.loads(P.read_text()); owned=ROOT/packet['owned_path']
objpath=ROOT/packet['items'][0]['objective_path']; obj=json.loads(objpath.read_text()); job=packet['items'][0]['job']
def bi(zh,en): return {'zh':zh,'en':en}
def record(text,instructions,payload,grammar): return dict(text=text,instructions=instructions,payload=payload,grammar_prerequisites=grammar)
intro='安娜的笑容很自然。'
s={}
s['introduction']=record(intro,bi('学习词义和例句。','Study the meaning and example.'),dict(
 meaning_zh='形容人的笑容或表情看起来不僵硬、不做作。',
 explanation_en='Here 自然 describes a human smile or facial expression as natural and unforced in appearance. In a portrait lesson, a photography tutor uses Anna’s fixed example to teach a novice. This concerns appearance: it does not assert beauty, happiness, sincerity, or lack of preparation.',
 example={**bi(intro,'Anna’s smile looks natural and unforced.'),'pinyin':'an1 na4 de5 xiao4 rong2 hen3 zi4 ran2 。'},
 usage_notes=['Use [person 的] 笑容/表情 + 很 + 自然. 笑容 means smile, 表情 means facial expression, and 的 identifies whose expression it is. The expression is the subject; 很 precedes the adjective and is not a copula. In this neutral descriptive frame it need not mean emphatic very.','This fixed portrait demonstration teaches language openly. A practiced or deliberately posed expression may still look unforced. Noun nature, adverb naturally and other construction types remain outside this lesson.'],
 pronunciation_notes='自然: source-exact zi4 ran2; fourth tone then second tone, with no neutral-tone replacement.'),['g-possessive-de'])
passage='档案助理查看口述历史访谈的记录。记录先写访谈日期和编号，再写评价员的一句话：林女士的表情很自然。最后是文件的保存位置。'
question=dict(id='q-646-1',prompt=bi('评价员说林女士的表情有什么特点？','What quality does the evaluator attribute to Ms Lin’s expression?'),options=[
 {'id':'A','text':bi('她的表情看起来好看。','Her expression looks attractive.')},
 {'id':'B','text':bi('她的表情看起来不做作。','Her expression looks unforced.')},
 {'id':'C','text':bi('她的表情看起来开心。','Her expression looks cheerful.')}],answer='B',explanation=bi('这里，自然说的是表情看起来不做作，不是说表情好看或开心。','Here 自然 attributes an unforced appearance to the facial expression. It does not itself assert attractiveness or cheerful emotion; those qualities could coexist but are not the quality named.'),evidence_quote='林女士的表情很自然。',target_dependent=True)
exposure=dict(implementation_status='Written exposure controls only; no renderer or runtime enforcement inspected.',required_attempt={k:'post_submission_only' for k in ['answer','evidence_quote','explanation','passage_translation_en','pinyin','target_gloss','target_bearing_annotations']},optional_assisted_view='Any early target gloss, passage translation or explanation is an explicitly assisted view and cannot count as the required attempt.',support_policy='Before submission show only non-target word/chunk scaffolds and equal option support. Withhold the target token gloss, all full-clause translations containing it, and answer metadata. Target pinyin is also withheld in this written policy. Scenario and archive facts do not paraphrase its meaning.')
rec=dict(scenario=bi('档案助理查看口述历史访谈的记录。','An archive assistant examines an oral-history interview record.'),questions=[question],pinyin='dang4 an4 zhu4 li3 cha2 kan4 kou3 shu4 li4 shi3 fang3 tan2 de5 ji4 lu4 。 ji4 lu4 xian1 xie3 fang3 tan2 ri4 qi1 he2 bian1 hao4 ， zai4 xie3 ping2 jia4 yuan2 de5 yi1 ju4 hua4 ： lin2 nv3 shi4 de5 biao3 qing2 hen3 zi4 ran2 。 zui4 hou4 shi4 wen2 jian4 de5 bao3 cun2 wei4 zhi4 。',translation_en='The archive assistant examines the oral-history interview record. The record first gives the interview date and number, then one sentence from the evaluator: Ms Lin’s expression looks natural and unforced. Finally it gives the file’s storage location.',exposure_metadata=exposure,scaffold_en='The annotated non-target chunks provide explicit contextual readings and meanings. 的 marks whose expression or which record; 很 precedes the descriptive adjective in subject + 很 + adjective. No adjective-predicate foundation mastery is assumed. Option support is parallel: 好看 = attractive; 不做作 = unforced; 开心 = cheerful. These are alternatives, with no pre-answer indication of which corresponds to the target.')
s['reading']=record(passage,packet['receptive_directions']['reading'],copy.deepcopy(rec),['g-possessive-de'])
lp=copy.deepcopy(rec); lp.update(speakers=[dict(id='narrator',role='Neutral narrator reading the archive record, including the evaluator’s sentence')],turns=[dict(speaker='narrator',text=passage)],delivery_notes='One neutral narrator; pause at punctuation. Do not give contrastive emphasis to the appraisal. No interview performance is dramatized.',pronunciation_notes='Use source-exact zi4 ran2 for 自然; all other readings are authored contextual support.')
s['listening']=record(passage,packet['receptive_directions']['listening'],lp,['g-possessive-de'])
sp='爸爸的笑容很自然。'
s['speaking']=record(sp,bi('用自然说明选择。','Use 自然 to explain the choice.'),dict(
 scenario=bi('你和姐姐选照片，给爷爷做生日礼物。你选爸爸的照片：你喜欢照片里不做作的笑容。','You and your older sister choose a portrait print as a birthday gift for Grandpa. You choose Dad’s photograph because you like the unforced smile in it.'),
 goal=bi('用“爸爸的笑容很自然”这个句式，向姐姐说明选择。','Use the Dad’s smile + 很 + 自然 frame to explain your choice to your older sister.'),
 opening=bi('请先开口，向姐姐说爸爸的笑容。','Speak first: tell your older sister about Dad’s smile.'),
 example_response={**bi(sp,'Dad’s smile looks natural and unforced.'),'pinyin':'ba4 ba5 de5 xiao4 rong2 hen3 zi4 ran2 。'},
 reference_visibility='post_submission_only',correction_visibility='post_submission_only',completion_protocol='rehearsal_only',common_mistakes=[dict(mistake='爸爸的笑容是很自然。',correction=sp)],
 correction_explanation_en='In this neutral affirmative description, place 很 directly before the adjective after the expression subject. Do not add 是 as an ordinary copula. Special emphatic 是 constructions exist but are not the supplied neutral task frame.',
 scaffold_en='爸爸 = Dad; 笑容 = smile; 姐姐 = older sister; 爷爷 = Grandpa; 照片 = photograph; 选 = choose; 生日礼物 = birthday gift. 的 marks whose smile. Practice expression subject + 很 + 自然, with no ordinary copular 是. The intended meaning is supplied for productive rehearsal. Example and correction are hidden until submission; this is not a mastery test.'),['g-possessive-de'])
wr='你的表情很自然，因为眉毛和嘴角不僵硬。'
s['writing']=record(wr,bi('用自然写评价，并说明理由。','Write an evaluation using 自然 and give a reason.'),dict(
 task=bi('你是导演。演员排练严肃的场景。给演员写私人反馈：用“你的表情很自然”这个句式评价表情，再用眉毛和嘴角不僵硬这个观察说明评价的理由。','You are the director of a serious theatre scene. Write private rehearsal feedback to the performer: evaluate the expression using the your expression + 很 + 自然 frame, then justify that evaluation with the observation that the eyebrows and corners of the mouth do not look stiff.'),
 expectations=bi('用自然评价演员的表情，并用眉毛和嘴角不僵硬这个观察支持评价。','Evaluate the performer’s expression with 自然 and support that evaluation with the observation that the eyebrows and mouth corners do not look stiff.'),
 target_construction='[person 的] 表情 很自然: a facial expression looks natural and unforced; here 你的表情很自然.',
 content_guidance={'0':'Missing the required reason, off task, or no meaningful appraisal; a correct target clause alone still receives content 0.','1':'Relevant evaluation with a thin or vague reason, such as because it looks good, without a concrete supporting observation.','2':'Evaluates the expression as unforced and gives the supplied lack of stiffness in eyebrows and mouth corners as concrete support for that evaluation.'},
 usage_guidance={'0':'No recognizable target construction or a different target meaning.','1':'Recognizable expression-subject + 很 + 自然 attempt with a target-frame or word-order problem.','2':'Correct affirmative expression-subject + 很 + 自然 meaning natural and unforced in appearance. Score independently of reason presence, quality or placement and unrelated because-clause grammar; a missing reason may still earn usage 2.'},
 reference_response=wr,reference_pinyin='ni3 de5 biao3 qing2 hen3 zi4 ran2 ， yin1 wei4 mei2 mao5 he2 zui3 jiao3 bu4 jiang1 ying4 。',reference_translation_en='Your expression looks natural and unforced because your eyebrows and the corners of your mouth do not look stiff.',reference_explanation='The because-clause supports exactly the requested appraisal of the performer’s expression. It neither explains why the rehearsal occurred nor recommends a gift or archive action. A serious, rehearsed expression can look unforced; cheerful emotion and absence of preparation are not asserted.',
 acceptable_variation=['A separate short reason sentence is acceptable if its supporting relationship to the evaluation is clear; the selected affirmative expression-subject + 很 + 自然 clause remains the target.'],common_failures=['No reason: content 0; correct target usage can still earn 2.','A vague reason: content 1; target usage is scored independently.','Equating the target with beauty, happiness, honesty or lack of preparation misses its selected meaning.'],
 reference_visibility='post_submission_only',reference_metadata_visibility='post_submission_only',feedback_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,
 scaffold_en='导演 = director; 演员 = performer; 排练 = rehearse; 严肃的场景 = serious scene; 私人反馈 = private feedback; 你的表情 = your facial expression. Use expression subject + 很 + 自然; 很 is not a copula. Reason support: 因为 = because; 眉毛 = eyebrows; 和 = and; 嘴角 = corners of the mouth; 不僵硬 = do not look stiff. The observation supports the evaluation of unforced appearance. References, translations, pinyin, rubrics and feedback are post-submission only.'),['g-possessive-de','g-reason-yinwei'])
# Manually authored contextual map. Repeated chunks expand deterministically;
# no dictionary lookup or automatic sense selection is used.
rows='''自然|zi4 ran2|natural and unforced in appearance (of a smile or facial expression)
安娜|an1 na4|Anna
的|de5|possessive or modifier marker
笑容|xiao4 rong2|smile
很|hen3|pre-adjective degree word in this neutral descriptive predicate
学习|xue2 xi2|study
词义|ci2 yi4|word meaning
和|he2|and
例句|li4 ju4|example sentence
形容|xing2 rong2|describe
人|ren2|person
或|huo4|or
表情|biao3 qing2|facial expression
看起来|kan4 qi3 lai2|look; appear
不僵硬|bu4 jiang1 ying4|do not look stiff
不做作|bu4 zuo4 zuo5|unforced; not affected
档案助理|dang4 an4 zhu4 li3|archive assistant
查看|cha2 kan4|examine
口述历史|kou3 shu4 li4 shi3|oral history
访谈|fang3 tan2|interview
记录|ji4 lu4|record
先|xian1|first
写|xie3|write; put in writing
日期|ri4 qi1|date
编号|bian1 hao4|identification number
再|zai4|then
评价员|ping2 jia4 yuan2|evaluator
一句话|yi1 ju4 hua4|one sentence
林女士|lin2 nv3 shi4|Ms Lin
最后|zui4 hou4|finally
是|shi4|is (identification; in marked mistake an inserted copula)
文件|wen2 jian4|file
保存位置|bao3 cun2 wei4 zhi4|storage location
说|shuo1|say
有什么特点|you3 shen2 me5 te4 dian3|has what quality
她|ta1|she; her
好看|hao3 kan4|attractive in appearance
开心|kai1 xin1|cheerful
这里|zhe4 li3|here in this usage
说的是|shuo1 de5 shi4|what is being described is
不是说|bu4 shi4 shuo1|does not mean that
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
这个|zhe4 ge4|this
问题|wen4 ti2|question
读|du2|read
短文|duan3 wen2|short passage
爸爸|ba4 ba5|Dad
用|yong4|use
说明|shuo1 ming2|explain
选择|xuan3 ze2|choice
你|ni3|you
姐姐|jie3 jie5|older sister
选|xuan3|choose
照片|zhao4 pian4|photograph
给|gei3|for; to
爷爷|ye2 ye5|Grandpa
做|zuo4|make as
生日礼物|sheng1 ri4 li3 wu4|birthday gift
喜欢|xi3 huan5|like
里|li3|in
这个句式|zhe4 ge4 ju4 shi4|this sentence frame
向|xiang4|to; addressing
请|qing3|please
开口|kai1 kou3|start speaking
评价|ping2 jia4|evaluate; evaluation
并|bing4|and
理由|li3 you2|reason
导演|dao3 yan3|director
演员|yan3 yuan2|performer
排练|pai2 lian4|rehearse
严肃|yan2 su4|serious
场景|chang3 jing3|scene
私人反馈|si1 ren2 fan3 kui4|private feedback
眉毛|mei2 mao5|eyebrows
嘴角|zui3 jiao3|corners of the mouth
观察|guan1 cha2|observation
支持|zhi1 chi2|support
因为|yin1 wei4|because'''
lookup={}
for row in rows.splitlines():
 surface,py,gloss=row.split('|');lookup[surface]={'surface':surface,'entry_id':'e000646' if surface=='自然' else None,'pinyin':py,'gloss':gloss}
def segments(text):
 out=[];at=0
 while at<len(text):
  if text[at].isspace():at+=1;continue
  hits=[x for x in lookup if text.startswith(x,at)]
  if hits:
   x=max(hits,key=len);out.append(copy.deepcopy(lookup[x]));at+=len(x)
  elif not text[at].isalnum():
   out.append(dict(surface=text[at],entry_id=None,gloss=None,pinyin=None));at+=1
  else:raise ValueError('Missing authored contextual chunk: '+text[at:])
 return out
for k,item in s.items():
 item['segments']=segments(item['text'])
 item['field_segments']=[dict(path=p,segments=segments(t)) for p,t in field_coverage.discover_fields(item)]
# Input preflight checks before any selected output is saved.
assert hashlib.sha256(objpath.read_bytes()).hexdigest()==packet['items'][0]['objective_file_sha256']
assert starter.objective_hash(obj)==job['objective_sha256']
for p,h in packet['input_hashes'].items():
 assert starter.file_hash(ROOT/p)==h,p
bundle=starter.assemble(obj,job,s)
assert not starter.validate_bundle(bundle)
for name,data in [('e000646-semantic.json',s),('e000646-author-bundle.json',bundle)]:starter.save(owned/name,data)
print(json.dumps({'han':sum('\u3400'<=c<='\u9fff' for c in passage),'semantic_sha256':starter.file_hash(owned/'e000646-semantic.json'),'assets':len(bundle['assets']),'errors':starter.validate_bundle(bundle)}))
