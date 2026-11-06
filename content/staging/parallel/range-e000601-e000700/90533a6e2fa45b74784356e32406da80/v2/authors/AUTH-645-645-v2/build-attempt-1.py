import json,sys,copy,hashlib,datetime
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41')
OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter
from field_coverage import discover_fields
B=lambda zh,en:dict(zh=zh,en=en)
passage='你好，刚才忘了说一件事，现在写给你。这个社区有游泳池。你先看看这条消息，有问题可以再问我。其他事情我们明天再说，今天就先说这些。'
py='ni3 hao3, gang1 cai2 wang4 le5 shuo1 yi1 jian4 shi4, xian4 zai4 xie3 gei3 ni3. zhe4 ge5 she4 qu1 you3 you2 yong3 chi2. ni3 xian1 kan4 kan5 zhe4 tiao2 xiao1 xi5, you3 wen4 ti2 ke3 yi3 zai4 wen4 wo3. qi2 ta1 shi4 qing5 wo3 men5 ming2 tian1 zai4 shuo1, jin1 tian1 jiu4 xian1 shuo1 zhe4 xie1.'
q={'id':'q1','prompt':B('这条消息说的是什么？','What does this message say?'),'options':[{'id':'A','text':B('这个校园有游泳池。','This school campus has a swimming pool.')},{'id':'B','text':B('这个住宅区有游泳池。','This residential neighborhood has a swimming pool.')},{'id':'C','text':B('这个城市有游泳池。','This city has a swimming pool.')}],'answer':'B','explanation':B('这里的社区指当地的住宅区。','In this selected use, 社区 refers to a local residential neighborhood. The pool presence is the same in every option; the setting category distinguishes the answer. No access or ownership claim follows.'),'evidence_quote':'这个社区有游泳池。','target_dependent':True}
rec={'scenario':B('你收到一条消息。','You receive a message.'),'questions':[q],'pinyin':py,'translation_en':'Hello, I forgot to mention one thing just now, so I am writing it to you now. This residential neighborhood has a swimming pool. Read this message first; if you have questions, you can ask me again. We will talk about other matters tomorrow; that is all for today.','translation_visibility':'post_submission_only','target_gloss_visibility':'post_submission_only','explanation_visibility':'post_submission_only','annotation_visibility':{'non_target_contextual_scaffolds':'available_before_submission','target_gloss':'post_submission_only','answer_equivalent_translation':'post_submission_only'},'exposure_metadata':{'required_attempt':'unassisted_target_comprehension','withhold_until_submission':['translation_en','questions.answer','questions.explanation','target_token_gloss','answer_evidence'],'optional_assisted_view':'Any view revealing target meaning or full translation is assisted; exclude it from unassisted comprehension.','limitation':'Authored exposure requirements only. No renderer or application enforcement has been inspected.'}}
semantic={}
semantic['introduction']={'text':'这个社区有花园。','instructions':B('学习词义和例句。','Study the meaning and example.'),'payload':{'meaning_zh':'这里的社区指当地人居住的区域。','explanation_en':'A welcome volunteer teaches a newcomer this fixed phrase using a shared garden as the example. In this lesson 社区 means a local residential community or neighborhood. It identifies the residential setting, rather than one home or the whole city in these contexts. This is a contextual distinction, not a universal legal boundary or size rule.','example':{'zh':'这个社区有花园。','pinyin':'zhe4 ge5 she4 qu1 you3 hua1 yuan2.','en':'This residential neighborhood has a garden.'},'usage_notes':['Learn 这个社区 as the fixed phrase this residential community/neighborhood, followed by 有 and one bare facility noun. Here 花园 means garden.','有 reports a facility being present in that setting. It does not establish ownership, permission, free admission, opening hours or current working condition.','This narrow use does not teach administrative offices, residents as a collective, online communities or new location/modifier constructions. The introductory garden fact does not appear in the practice note.'],'pronunciation_notes':'she4 qu1: fourth tone then first tone.'},'grammar_prerequisites':['g-you']}
for kind in ('listening','reading'):
 semantic[kind]={'text':passage,'instructions':B('听录音，回答这个问题。','Listen to the recording and answer the question.') if kind=='listening' else B('读短文，回答这个问题。','Read the passage and answer the question.'),'payload':copy.deepcopy(rec),'grammar_prerequisites':['g-svo','g-you','g-time-before-verb','g-aspect-le','g-question-word','g-possessive-de']}
semantic['listening']['payload'].update({'speakers':[{'id':'sender','role':'An unspecified sender reading their message; no residential or institutional role is supplied.'}],'turns':[{'speaker':'sender','text':passage}],'delivery_notes':'One neutral voice reads the unlabeled message. No location sounds, institutional title or role cue.','pronunciation_notes':'Target she4 qu1. 了 in 忘了 marks the completed forgetting; message is now being written.'})
semantic['speaking']={'text':'我推荐甲，因为这个社区有图书馆。','instructions':B('用目标词作答。','Respond using the target word.'),'payload':{'scenario':B('同事比较甲和乙的租房选择，想就近借书。甲有图书馆，乙没有图书馆。','A colleague compares rental options Jia and Yi and wants to borrow books nearby. Jia has a library; Yi has no library.'),'goal':B('推荐甲，用这个社区有图书馆说明理由。','Recommend Jia, using 这个社区有图书馆 to give the reason.'),'opening':B('你先向同事推荐。','Start by giving your colleague a recommendation.'),'example_response':{'zh':'我推荐甲，因为这个社区有图书馆。','pinyin':'wo3 tui1 jian4 jia3, yin1 wei4 zhe4 ge5 she4 qu1 you3 tu2 shu1 guan3.','en':'I recommend Jia because this residential neighborhood has a library.'},'common_mistakes':[{'mistake':'我推荐甲，因为这个社区是图书馆。','correction':'我推荐甲，因为这个社区有图书馆。'}],'correction_explanation_en':'是 would identify the neighborhood as a library. Use 有 to state that a library is present in the neighborhood. 图书馆 means library; 甲 is the first rental option.','reference_visibility':'post_submission_only','completion_protocol':'rehearsal_only'},'grammar_prerequisites':['g-svo','g-you','g-reason-yinwei','g-negation-mei','g-shi']}
semantic['writing']={'text':'请把无障碍厕所写进来访计划，因为这个社区有无障碍厕所。','instructions':B('写一两句话，并说明理由。','Write one or two sentences and give a reason.'),'payload':{'task':B('你是无障碍联络员，已检查选定的社区，确认有无障碍厕所。给外部活动组织者写一两句话：请对方把无障碍厕所写进来访计划，用因为和这个社区有无障碍厕所说明理由。','You are the accessibility liaison. You have inspected the preselected residential community and confirmed that an accessible toilet is present. Write one or two sentences to the external event organizer: ask them to record the accessible toilet in the visit plan, and give its verified presence as the reason, using 因为 and 这个社区有无障碍厕所.'),'target_construction':'这个社区有 + 无障碍厕所','expectations':B('请对方把无障碍厕所写进计划，用确认的设施事实说明理由。','Ask the organizer to record the accessible toilet in the plan and use the confirmed facility fact as the reason.'),'content_guidance':{'0':'No relevant planning note, or no reason for recording the toilet in the visit plan. Missing required reason scores content 0.','1':'The request or inspection fact is incomplete, or the stated reason is thin. A thin reason scores 1.','2':'Asks the external organizer to record the accessible toilet in the visit plan, justified by its confirmed presence in the preselected community; makes no unsupported promise of access or working condition.'},'usage_guidance':{'0':'社区 is absent or the target frame does not express facility presence in the residential neighborhood.','1':'The intended selected meaning is recoverable but the target frame has an error.','2':'Uses 这个社区有无障碍厕所 correctly in the selected residential-setting sense. Score target usage independently: a correct frame can earn 2 even with no reason, an unrelated reason, or errors outside this frame.'},'reference_response':'请把无障碍厕所写进来访计划，因为这个社区有无障碍厕所。','reference_translation_en':'Please record the accessible toilet in the visit plan, because this residential neighborhood has an accessible toilet.','reference_explanation':'The because-clause supplies the inspected presence fact as the reason for recording the facility in the visit plan. It does not explain why the toilet exists, recommend a different site, or promise access or current operation. 无障碍厕所 means accessible toilet; 把…写进… means record … in … .','acceptable_variation':['The request and presence reason may be separate sentences if their causal connection is clear.','Polite equivalent requests to record the facility may vary; retain the practiced affirmative target frame.'],'common_failures':['Missing the reason gives content 0 without automatically lowering target usage.','A vague reason may receive content 1, with target usage assessed separately.','A correct presence fact does not establish permission, availability at the visit time or working condition.'],'reference_visibility':'post_submission_only','feedback_visibility':'post_submission_only','reason_required':True,'missing_reason_content_score':0,'thin_reason_content_score':1},'grammar_prerequisites':['g-svo','g-you','g-reason-yinwei','g-shi','g-possessive-de']}
# Explicit contextual phrase/word map; longest-first expansion repeats only authored choices.
rows='''
社区|she4 qu1|local residential community or neighborhood (selected use)
这个|zhe4 ge5|this (fixed demonstrative phrase)
有|you3|has; is present
游泳池|you2 yong3 chi2|swimming pool
花园|hua1 yuan2|garden
你好|ni3 hao3|hello
刚才|gang1 cai2|just now
忘了|wang4 le5|forgot (completed occurrence)
说|shuo1|say; mention
一件事|yi1 jian4 shi4|one matter
现在|xian4 zai4|now
写给|xie3 gei3|write to
你|ni3|you
先|xian1|first
看看|kan4 kan5|take a look at; read
这条|zhe4 tiao2|this (message)
消息|xiao1 xi5|message
问题|wen4 ti2|question
可以|ke3 yi3|can; may
再|zai4|again; subsequently
问|wen4|ask
我|wo3|I; me
其他|qi2 ta1|other
事情|shi4 qing5|matters
我们|wo3 men5|we
明天|ming2 tian1|tomorrow
今天|jin1 tian1|today
就|jiu4|just (limiting this message)
这些|zhe4 xie1|these things
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
读|du2|read
短文|duan3 wen2|short passage
收到|shou1 dao4|receive
一条|yi1 tiao2|one (message)
的|de5|modifier linker
是什么|shi4 shen2 me5|is what
校园|xiao4 yuan2|school campus
住宅区|zhu4 zhai2 qu1|residential neighborhood
城市|cheng2 shi4|city
这里|zhe4 li3|here
指|zhi3|refers to
当地|dang1 di4|local
学习|xue2 xi2|study
词义|ci2 yi4|word meaning
和|he2|and
例句|li4 ju4|example sentence
当地人|dang1 di4 ren2|local people
居住|ju1 zhu4|live; reside
区域|qu1 yu4|area
用|yong4|use
目标词|mu4 biao1 ci2|target word
作答|zuo4 da2|respond
同事|tong2 shi4|colleague
比较|bi3 jiao4|compare
甲|jia3|Jia (first rental option)
乙|yi3|Yi (second rental option)
租房|zu1 fang2|renting a home
选择|xuan3 ze2|option
想|xiang3|wants to
就近|jiu4 jin4|nearby
借书|jie4 shu1|borrow books
图书馆|tu2 shu1 guan3|library
没有|mei2 you3|does not have
推荐|tui1 jian4|recommend
因为|yin1 wei4|because
说明|shuo1 ming2|explain
理由|li3 you2|reason for the requested action
向|xiang4|to (recipient of recommendation)
是|shi4|is (identification)
写|xie3|write
一两句话|yi1 liang3 ju4 hua4|one or two sentences
并|bing4|and
无障碍|wu2 zhang4 ai4|accessible; without accessibility barriers
联络员|lian2 luo4 yuan2|liaison
已|yi3|already
检查|jian3 cha2|inspect
选定|xuan3 ding4|preselect
确认|que4 ren4|confirm
无障碍厕所|wu2 zhang4 ai4 ce4 suo3|accessible toilet
给|gei3|to (written recipient)
外部|wai4 bu4|external
活动|huo2 dong4|event
组织者|zu3 zhi1 zhe3|organizer
请|qing3|please (polite request)
对方|dui4 fang1|the other person (organizer)
把|ba3|marks the object to be recorded
写进|xie3 jin4|record in
来访计划|lai2 fang3 ji4 hua4|visit plan
计划|ji4 hua4|plan
设施|she4 shi1|facility
事实|shi4 shi2|fact
'''
M={}
for row in rows.strip().splitlines():
 s,p,g=row.split('|');M[s]=(p,g)
keys=sorted(M,key=len,reverse=True)
def segments(text):
 out=[];at=0
 while at<len(text):
  if text[at].isspace():at+=1;continue
  hit=next((k for k in keys if text.startswith(k,at)),None)
  if hit:
   p,g=M[hit];out.append(dict(surface=hit,entry_id='e000645' if hit=='社区' else None,pinyin=p,gloss=g));at+=len(hit)
  elif not text[at].isalnum():out.append(dict(surface=text[at],entry_id=None,pinyin=None,gloss=None));at+=1
  else:raise ValueError('Unmapped: '+text[at:])
 return out
for kind,item in semantic.items():
 item['segments']=segments(item['text'])
 item['field_segments']=[dict(path=path,segments=segments(text)) for path,text in discover_fields(item)]
starter.save(OUT/'e000645-semantic-attempt-1.json',semantic)
packet=starter.read(OUT.parent.parent/'packets/AUTH-645-645-v2.json')
obj=starter.read(ROOT/packet['items'][0]['objective_path']);job=packet['items'][0]['job']
bundle=starter.assemble(obj,job,semantic)
starter.save(OUT/'e000645-dry-bundle-attempt-1.json',bundle)
print('Mechanical assembly passed; Han:',sum('\u3400'<=c<='\u9fff' for c in passage))
