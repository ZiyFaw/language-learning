import json, sys, copy
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41')
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter
from field_coverage import discover_fields
OUT=Path(__file__).parent
B=lambda zh,en:{'zh':zh,'en':en}
passage='问题编号是甲。社区小组的记录有三个部分。第一页写日期，第二页写人员，第三页写活动。周二下午，小林和小王讨论这个问题。记录的最后一行写活动时间。'
py='wen4 ti2 bian1 hao4 shi4 jia3. she4 qu1 xiao3 zu3 de5 ji4 lu4 you3 san1 ge4 bu4 fen5. di4 yi1 ye4 xie3 ri4 qi1, di4 er4 ye4 xie3 ren2 yuan2, di4 san1 ye4 xie3 huo2 dong4. zhou1 er4 xia4 wu3, Xiao3 Lin2 he2 Xiao3 Wang2 tao3 lun4 zhe4 ge5 wen4 ti2. ji4 lu4 de5 zui4 hou4 yi1 hang2 xie3 huo2 dong4 shi2 jian1.'
question={'id':'q1','prompt':B('小林和小王对这个问题做什么？','What do Xiaolin and Xiaowang do about this issue?'),'options':[{'id':'A','text':B('他们各自思考这个问题。','They each think about this issue privately.')},{'id':'B','text':B('他们互相交流对这个问题的看法。','They exchange views with each other about this issue.')},{'id':'C','text':B('他们单向传达对这个问题的决定。','They communicate a decision about this issue in one direction.')}],'answer':'B','explanation':B('讨论表示互相交流看法。','讨论 describes exchanging views with each other; it does not itself entail a decision.'),'evidence_quote':'小林和小王讨论这个问题。','target_dependent':True}
rec={'scenario':B('社区活动记录。','A community activity record.'),'questions':[question],'pinyin':py,'translation_en':'The issue is labeled Jia. The community group’s record has three sections. The first page gives the date, the second page gives the personnel, and the third page gives the activities. On Tuesday afternoon, Xiaolin and Xiaowang discuss this issue. The record’s last line gives the activity time.','translation_visibility':'post_submission_only','target_gloss_visibility':'post_submission_only'}
semantic={}
semantic['introduction']={'text':'我们讨论这个问题。','instructions':B('看例句和说明。','Read the example and explanation.'),'payload':{'meaning_zh':'几个人就一个问题互相交流看法。','explanation_en':'讨论 means to discuss a specified issue with other people: exchange views about it. Two diners are considering how many dishes to order for their shared meal. One says the example below. The sentence reports joint consideration; it does not say that they have selected a final order.','example':{'zh':'我们讨论这个问题。','pinyin':'wo3 men5 tao3 lun4 zhe4 ge5 wen4 ti2.','en':'We discuss this issue.'},'usage_notes':['Use a shared human subject followed by 讨论这个问题. 这个问题 means this issue and refers here to how many dishes to order.','Place the issue directly after the verb. This starter frame practices joint discussion, not telling a person, deciding, agreeing or solving. Other constructions remain outside this bounded objective.'],'pronunciation_notes':'tao3 lun4: third tone followed by fourth tone.'},'grammar_prerequisites':['g-svo']}
for kind in ('listening','reading'):
 semantic[kind]={'text':passage,'instructions':B('听录音，回答这个问题。','Listen to the recording and answer the question.') if kind=='listening' else B('读短文，回答这个问题。','Read the passage and answer the question.'),'payload':copy.deepcopy(rec),'grammar_prerequisites':['g-svo','g-time-before-verb','g-possessive-de','g-you','g-question-word','g-shi']}
semantic['listening']['payload'].update({'speakers':[{'id':'narrator','role':'Narrator reading a neutral activity record'}],'turns':[{'speaker':'narrator','text':passage}],'delivery_notes':'One narrator, neutral delivery. Do not perform an exchange between the named participants.','pronunciation_notes':'Target: tao3 lun4; 行 in 最后一行 is hang2.'})
semantic['speaking']={'text':'我们今晚讨论这个问题。','instructions':B('用讨论说一句话。','Say one sentence using 讨论.'),'payload':{'scenario':B('室友想定安静时间。你晚上看书，室友晚上练琴。','Your housemate wants to set quiet hours. You read at night; your housemate practices an instrument at night.'),'goal':B('用我们和讨论这个问题提出今晚的共同活动。','Use 我们 and 讨论这个问题 to propose joint discussion of the issue tonight.'),'opening':B('你先说话，提出今晚讨论。','Speak first and propose discussion tonight.'),'example_response':{'zh':'我们今晚讨论这个问题。','pinyin':'wo3 men5 jin1 wan3 tao3 lun4 zhe4 ge5 wen4 ti2.','en':'We will discuss this issue tonight.'},'common_mistakes':[{'mistake':'我们今晚讨论你。','correction':'我们今晚讨论这个问题。'}],'correction_explanation_en':'讨论你 means discussing you as the topic; it does not mean talking to you about the rule. Name the issue as the direct object for this task.','reference_visibility':'post_submission_only','completion_protocol':'rehearsal_only'},'grammar_prerequisites':['g-svo','g-time-before-verb']}
semantic['writing']={'text':'我们今天讨论这个问题，因为故事里的原因不清楚。','instructions':B('写一两句话。','Write one or two sentences.'),'payload':{'task':B('故事里，小雨离开学校，原因不清楚。给没来的同学写学习小组的更新。用我们和讨论这个问题报告今天的共同活动，用因为说明你们讨论的原因。','In the story, Xiaoyu leaves school, and the reason is unclear. Write a study-group update to an absent classmate. Use 我们 and 讨论这个问题 to report today’s joint activity, and use 因为 to explain why your group is discussing it.'),'target_construction':'我们 + 今天 + 讨论这个问题','expectations':B('报告共同活动，说明讨论的原因。不要说已经找到答案。','Report the joint activity and explain the reason for discussing it. Do not claim to have found the answer.'),'content_guidance':{'0':'No relevant update, or no reason for the group’s discussion. A missing required reason scores content 0.','1':'The update is understandable but incomplete, or the stated reason is thin (for example, merely saying the issue matters). A thin reason may score 1.','2':'Reports today’s joint discussion of the story issue to the absent classmate and gives a clear relevant reason for that discussion, such as the unclear cause of the character’s departure; does not claim a resolved explanation.'},'usage_guidance':{'0':'讨论 is absent or its meaning/construction does not express the required joint discussion of this issue.','1':'The intended joint discussion is recoverable, with a target-frame error.','2':'Uses an explicit joint subject followed by 讨论这个问题, with 今天 before the predicate if included, naturally in the selected sense.'},'reference_response':'我们今天讨论这个问题，因为故事里的原因不清楚。','reference_translation_en':'We are discussing this issue today because the reason in the story is unclear.','reference_explanation':'The because-clause justifies the group’s discussion: the cause of the departure is unclear. It does not assert why Xiaoyu left or claim that the group has found that explanation. 我们 names the joint participants; 这个问题 refers to why the character leaves.','acceptable_variation':['The unclear reason may be stated in a separate 因为 sentence if the connection to the group’s discussion remains clear.','A different clear reason for the group’s inquiry may receive full content credit; do not require a solved literary interpretation.'],'common_failures':['Omitting the required reason gives content 0, even if the target frame is correct.','Explaining only the character’s departure without saying why the group is discussing the issue fails the requested causal scope.','Using a person as the direct object changes the discussion topic.'],'reference_visibility':'post_submission_only','feedback_visibility':'post_submission_only','reason_required':True,'missing_reason_content_score':0,'thin_reason_content_score':1},'grammar_prerequisites':['g-svo','g-time-before-verb','g-reason-yinwei','g-negation-bu','g-possessive-de']}
# Authored contextual phrase map. Longest-first expansion only repeats these reviewed choices.
rows='''
讨论|tao3 lun4|discuss (assessed target; meaning withheld before receptive answer)
我们|wo3 men5|we (speaker and other participants)
这个问题|zhe4 ge5 wen4 ti2|this issue
看|kan4|read; look at
例句|li4 ju4|example sentence
和|he2|and
说明|shuo1 ming2|explanation
几个|ji3 ge5|several
人|ren2|people
就|jiu4|concerning
一个|yi1 ge5|one
问题|wen4 ti2|issue
编号|bian1 hao4|identifying label
是|shi4|is
甲|jia3|Jia (nonrevealing issue label)
互相|hu4 xiang1|with each other
交流|jiao1 liu2|exchange
看法|kan4 fa3|views
社区|she4 qu1|community
小组|xiao3 zu3|group
的|de5|modifier linking what follows to what precedes
记录|ji4 lu4|record
有|you3|has
三个|san1 ge4|three
部分|bu4 fen5|sections
第一页|di4 yi1 ye4|first page
第二页|di4 er4 ye4|second page
第三页|di4 san1 ye4|third page
写|xie3|write; give in writing
日期|ri4 qi1|date
人员|ren2 yuan2|personnel
活动时间|huo2 dong4 shi2 jian1|activity time
活动|huo2 dong4|activity
周二|zhou1 er4|Tuesday
下午|xia4 wu3|afternoon
小林|Xiao3 Lin2|Xiaolin (person's name)
小王|Xiao3 Wang2|Xiaowang (person's name)
最后一行|zui4 hou4 yi1 hang2|last line
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
读|du2|read
短文|duan3 wen2|short passage
对|dui4|about; concerning
做什么|zuo4 shen2 me5|do what
他们|ta1 men5|they
各自|ge4 zi4|each separately
思考|si1 kao3|think about
单向|dan1 xiang4|in one direction
传达|chuan2 da2|communicate
决定|jue2 ding4|decision
表示|biao3 shi4|expresses
今晚|jin1 wan3|tonight
用|yong4|use
说|shuo1|say
一句话|yi1 ju4 hua4|one sentence
室友|shi4 you3|housemate
想|xiang3|wants to
定|ding4|set
安静时间|an1 jing4 shi2 jian1|quiet hours
你|ni3|you
晚上|wan3 shang5|at night
看书|kan4 shu1|read books
练琴|lian4 qin2|practice a musical instrument
提出|ti2 chu1|propose
共同活动|gong4 tong2 huo2 dong4|joint activity
先|xian1|first
说话|shuo1 hua4|speak
写一两句话|xie3 yi1 liang3 ju4 hua4|write one or two sentences
故事里|gu4 shi4 li3|in the story
小雨|Xiao3 Yu3|Xiaoyu (character's name)
离开|li2 kai1|leave
学校|xue2 xiao4|school
原因|yuan2 yin1|reason; cause
不清楚|bu4 qing1 chu5|is unclear
给|gei3|to (recipient of the written update)
没来的|mei2 lai2 de5|who did not attend
同学|tong2 xue2|classmate
学习小组|xue2 xi2 xiao3 zu3|study group
更新|geng1 xin1|update
报告|bao4 gao4|report
今天|jin1 tian1|today
因为|yin1 wei4|because
你们|ni3 men5|you and your group
不要|bu2 yao4|do not
已经|yi3 jing1|already
找到|zhao3 dao4|find
答案|da2 an4|answer
'''
M={}
for row in rows.strip().splitlines():
 s,p,g=row.split('|');M[s]=(p,g)
keys=sorted(M,key=len,reverse=True)
def segments(text,kind):
 out=[];at=0
 while at<len(text):
  if text[at].isspace():at+=1;continue
  hit=next((k for k in keys if text.startswith(k,at)),None)
  if hit:
   p,g=M[hit]
   if hit=='讨论' and kind not in ('listening','reading'):g='discuss; exchange views about an issue'
   out.append({'surface':hit,'entry_id':'e000633' if hit=='讨论' else None,'pinyin':p,'gloss':g});at+=len(hit)
  elif not text[at].isalnum():
   out.append({'surface':text[at],'entry_id':None,'pinyin':None,'gloss':None});at+=1
  else: raise ValueError(f'unmapped {kind}: {text[at:]}')
 return out
for kind,item in semantic.items():
 item['segments']=segments(item['text'],kind)
 item['field_segments']=[{'path':path,'segments':segments(text,kind)} for path,text in discover_fields(item)]
path=OUT/'e000633-semantic.json'
path.write_text(json.dumps(semantic,ensure_ascii=False,indent=2)+'\n')
print(path)
