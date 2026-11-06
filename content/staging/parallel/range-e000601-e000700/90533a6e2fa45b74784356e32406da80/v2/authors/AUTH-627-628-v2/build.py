import json,sys,copy
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41');sys.path.insert(0,str(ROOT/'content/production/starter'));import starter
B=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2';P=json.loads((B/'packets/AUTH-627-628-v2.json').read_text());OWN=ROOT/P['owned_path']
def bi(zh,en):return {'zh':zh,'en':en}
def item(text,inst,payload,g):return dict(text=text,instructions=inst,payload=payload,grammar_prerequisites=g)
I=bi('学习词义和例句。','Study the meaning and example.')
SPEAK=bi('根据情境说话。','Speak in response to the situation.')
WRITE=bi('写便条，并说明理由。','Write a note and give a reason.')
S={}
x='王明是小安的父亲。'
S['introduction']=item(x,I,{'meaning_zh':'一个人双亲中的男性一方。','explanation_en':'A father is a person’s male parent. An adult points to a simple family-tree diagram for the child Xiao An: Wang Ming occupies the father position above Xiao An. The example identifies Wang Ming as Xiao An’s father; Xiao An is the child. The noun alone says nothing about occupation, precise age, or biological versus adoptive status.','example':dict(zh=x,en='Wang Ming is Xiao An’s father.',pinyin='Wang2 Ming2 shi4 Xiao3 An1 de5 fu4 qin1.'),'usage_notes':['Diagram context belongs only to this introduction. Explicit scaffold: identified person + 是 (is) + possessor + 的 (relation marker) + target noun. The subject is the father; the possessor is the child.','Keep 的 in the selected practice form. Kinship expressions omitting it can be valid but are outside this form. This is reference to him, not direct address. Names and pronouns are supplied support.'],'pronunciation_notes':['Use the frozen head reading fu4 qin1. The source also lists fu4 qin5, deferred for contextual adjudication; no audio realization is certified.']},['g-shi','g-possessive-de'])
turns=[('receptionist','您好，请问这位先生是谁？今天你们来找哪位？'),('woman','他是我的父亲。我们来找林经理，下午三点见面。'),('receptionist','好的，请先在这里登记，然后到门口等。')]
passage='\n'.join(t for _,t in turns)
q={'id':'q1','prompt':bi('这位先生与这位女士是什么关系？','What is this man’s relationship to this woman?'),'options':[{'id':'A','text':bi('他是她同辈的男性手足。','He is her male sibling.')},{'id':'B','text':bi('他是她下一辈的男性子女。','He is her male child.')},{'id':'C','text':bi('他是她双亲中的男性一方。','He is her male parent.')}],'answer':'C','evidence_quote':'他是我的父亲','explanation':bi('女士说他是她的父亲，即她双亲中的男性一方。','The woman identifies him as her father, her male parent. The direction is man as parent of woman, not man as her child or sibling.'),'target_dependent':True}
r={'scenario':bi('办公室前台：女士和一位先生来访。','At an office reception desk, a woman visits with a man.'),'questions':[q],'pinyin':'Nin2 hao3, qing3 wen4 zhe4 wei4 xian1 sheng5 shi4 shei2? Jin1 tian1 ni3 men5 lai2 zhao3 na3 wei4?\nTa1 shi4 wo3 de5 fu4 qin1. Wo3 men5 lai2 zhao3 Lin2 jing1 li3, xia4 wu3 san1 dian3 jian4 mian4.\nHao3 de5, qing3 xian1 zai4 zhe4 li3 deng1 ji4, ran2 hou4 dao4 men2 kou3 deng3.','translation_en':'Hello, may I ask who this gentleman is? Whom are you here to see today?\nHe is my father. We are here to see Manager Lin and are meeting at three in the afternoon.\nAll right, please register here first, then wait by the entrance.','translation_visibility':'post_submission_only','target_gloss_visibility':'post_submission_only','support_notes':'Provide each non-target annotation as explicit support. Options provide their own bilingual kinship paraphrases. Before response hide the target gloss, full translation, explanation and evidence; otherwise label assisted. No diagram, ages, occupations, names implying kinship, parental duties, or family caption is shown.','construction_support':['是 identifies a person; 我的 marks the woman as possessor in her own turn; 他 refers to the accompanying man. Option 她 refers to the same woman.','请问 politely introduces a question; 这位/哪位 refer politely to people; 今天 and 下午三点 precede their predicates; 来找 is come to see; 在这里 marks location; 然后到门口等 is then go to the entrance and wait.']}
S['listening']=item(passage,P['receptive_directions']['listening'],dict(copy.deepcopy(r),speakers=[{'id':'receptionist','role':'office receptionist asking the visitors'},{'id':'woman','role':'woman answering about the accompanying man'}],turns=[{'speaker':a,'text':t} for a,t in turns],delivery_notes='Two clearly distinct voices. Pause between turns; do not emphasize the target as an answer cue. Script only.',pronunciation_notes='Target citation reading fu4 qin1. Lin is a surname; no age or relationship is implied.'),['g-shi','g-possessive-de','g-question-word','g-time-before-verb','g-svo','g-location-zai'])
S['reading']=item(passage,P['receptive_directions']['reading'],copy.deepcopy(r),S['listening']['grammar_prerequisites'])
x='他是我的父亲。请联系他。'
S['speaking']=item(x,SPEAK,{'scenario':bi('医院登记：你选张平为紧急联系人。他是你的父亲，电话是六八二三。','During routine medical intake, you nominate Zhang Ping as your emergency contact. He is your father, and his phone number is 6823.'),'goal':bi('用“是”和“的父亲”说明你与张平的关系，再请工作人员联系他。','Use 是 and 的父亲 to state your relationship to Zhang Ping, then ask the staff member to contact him.'),'opening':bi('工作人员问：“张平与你是什么关系？”请回答。','The staff member asks, “What is Zhang Ping’s relationship to you?” Respond.'),'example_response':dict(zh=x,en='He is my father. Please contact him.',pinyin='Ta1 shi4 wo3 de5 fu4 qin1. Qing3 lian2 xi4 ta1.'),'common_mistakes':[{'mistake':'我是他的父亲。','correction':'他是我的父亲。','explanation_en':'The mistaken response reverses the supplied relation: it says you are his father. The identified man must be the subject and you the possessor.'}],'reference_visibility':'post_submission_only','completion_protocol':'rehearsal_only','construction_support':['他 = Zhang Ping; 我 = learner; 是 = is; 我的 = my; 请联系他 = please contact him. The contact choice and phone digits are supplied facts. No memory from introduction or reception is required.']},['g-shi','g-possessive-de','g-question-word','g-svo'])
x='陈刚是我的父亲。我推荐他，因为他有修车经验。'
S['writing']=item(x,WRITE,{'task':bi('社区需要自行车维修示范志愿者。陈刚是你的父亲，他有修车经验。写便条推荐他：用“是我的父亲”说明关系，并用“因为”说明推荐理由。','Your neighbourhood needs a volunteer to demonstrate bicycle repair. Chen Gang is your father and has repair experience. Write a note recommending him: use 是我的父亲 to state the relationship and 因为 to give your reason for recommending him.'),'target_construction':'[identified person] 是 我的父亲.','expectations':bi('写清关系和推荐理由。','State the relationship clearly and give the reason for the recommendation.'),'content_guidance':{'0':'No required reason, or response does not address the recommendation.','1':'A recommendation with a stated but thin or vague reason, or incomplete supplied information.','2':'Recommends Chen Gang and explains his suitability using his repair experience.'},'usage_guidance':{'0':'Target absent or relation reversed.','1':'Intended father relation discernible, with an error or departure from the selected explicit 的 frame.','2':'Identified person + 是 + 我的父亲 accurately states the supplied relation, retaining 的.'},'reference_response':x,'reference_explanation':'Chen Gang is identified as the writer’s father. Repair experience separately justifies the volunteer recommendation; fatherhood does not entail repair skill.','acceptable_variation':['Use 他 as subject after explicitly identifying Chen Gang; keep the reference clear. A different accurately supported repair-experience reason is acceptable.','Valid close-kinship omission of 的 is outside this selected practice form; this scoring does not claim it is ungrammatical.'],'common_failures':['Missing reason gives content 0; a thin stated reason gives content 1.','Do not infer expertise from fatherhood or reverse the parent-child relation.'],'reference_visibility':'post_submission_only','feedback_visibility':'post_submission_only','reason_required':True,'missing_reason_content_score':0,'thin_reason_content_score':1,'construction_support':['我推荐他 = I recommend him; 因为 = because, introducing the recommendation reason; 他有修车经验 = he has repair experience. Names, volunteer role and experience are supplied facts. 是 identifies the relationship, 的 marks the possessor.']},['g-shi','g-possessive-de','g-svo','g-you','g-reason-yinwei'])
SEM={'e000627':S}
S={};x='这是一个理论。'
S['introduction']=item(x,I,{'meaning_zh':'用于解释事物运行原因或方式的一套观点。','explanation_en':'A theory is a set of ideas offered as a general explanation of how or why something works. During a school spinning-top demonstration, the teacher supplies an account of how rapid rotation helps a top remain upright and points to that account while saying the example. Labeling it a theory alone does not decide whether it is correct or well supported.','example':dict(zh=x,en='This is a theory.',pinyin='Zhe4 shi4 yi1 ge4 li3 lun4.'),'usage_notes':['这 refers to the supplied general account of the top’s behaviour, not to the top itself. 是 identifies its category. Explicit scaffold: 一 is one, 个 is the selected classifier; 一个 + noun counts one account. This classifier frame requires separate support beyond 是.','The top and its physical demonstration belong only here. Do not infer scientific endorsement, certainty, or falsity from the noun. Verbal uses and disciplinary/mass uses are outside this objective.'],'pronunciation_notes':['Use li3 lun4. Numbered pinyin here retains citation tones, including yi1 ge4; no measured audio or surface tone-realization claim.']},['g-shi'])
turns=[('editor','今天收三号材料。请介绍一下，下午两点开会用。'),('contributor','这是一个理论。材料在桌上，名字和日期在第一页。'),('editor','好的，我先登记，开会以后再归档。')]
passage='\n'.join(t for _,t in turns)
q={'id':'q1','prompt':bi('三号材料的主要内容属于哪一类？','Which category describes the main content of submission number three?'),'options':[{'id':'A','text':bi('解释事物运行原因或方式的一套观点。','A set of ideas explaining how or why something works.')},{'id':'B','text':bi('记录某一次事情经过的一份报告。','A report recording what happened on one occasion.')},{'id':'C','text':bi('说明完成一项任务步骤的一份指南。','A guide giving steps for carrying out a task.')}],'answer':'A','evidence_quote':'这是一个理论','explanation':bi('“理论”在这里指解释事物的一套观点，不表示内容一定正确。','Here the target labels explanatory ideas. It does not itself claim truth, proof, or scientific status. A report of one event and a procedure have different main content categories.'),'target_dependent':True}
r={'scenario':bi('编辑收稿会：供稿人介绍三号材料，编辑准备归档。','At an editorial intake meeting, a contributor introduces submission number three before an editor files it.'),'questions':[q],'pinyin':'Jin1 tian1 shou1 san1 hao4 cai2 liao4. Qing3 jie4 shao4 yi1 xia4, xia4 wu3 liang3 dian3 kai1 hui4 yong4.\nZhe4 shi4 yi1 ge4 li3 lun4. Cai2 liao4 zai4 zhuo1 shang4, ming2 zi5 he2 ri4 qi1 zai4 di4 yi1 ye4.\nHao3 de5, wo3 xian1 deng1 ji4, kai1 hui4 yi3 hou4 zai4 gui1 dang4.','translation_en':'Today we are receiving submission number three. Please briefly introduce it; it is for the meeting at two this afternoon.\nThis is a theory. The material is on the table; the name and date are on the first page.\nAll right, I will register it first, then file it after the meeting.','translation_visibility':'post_submission_only','target_gloss_visibility':'post_submission_only','support_notes':'Only non-target contextual scaffolds before response. Withhold target gloss, full translation, answer, explanation and evidence. Neutral numbering, table location, name, date and filing do not identify the content category. No scientific domain, title, formula, mechanism, explanatory paraphrase, or procedure is visible outside options.','construction_support':['这 refers to submission number three, not the table or page; 是 identifies category. 一 + 个 counts one item but supplies no category by itself; all three offered contribution types can be counted with generic 个 in appropriate speech.','请 introduces a polite request; 介绍一下 is briefly introduce; 下午两点 precedes the meeting predicate; 在 marks location; 和 joins name and date; 第一页 is first page; 先/以后再 orders registration and filing. These administrative actions do not reveal content.']}
S['listening']=item(passage,P['receptive_directions']['listening'],dict(copy.deepcopy(r),speakers=[{'id':'editor','role':'editor receiving the submission'},{'id':'contributor','role':'contributor introducing the submission'}],turns=[{'speaker':a,'text':t} for a,t in turns],delivery_notes='Two distinct voices, neutral intonation with pauses between turns. Script only.',pronunciation_notes='Use li3 lun4. Citation pinyin yi1 ge4 does not claim a surface realization.'),['g-shi','g-svo','g-time-before-verb','g-location-zai'])
S['reading']=item(passage,P['receptive_directions']['reading'],copy.deepcopy(r),S['listening']['grammar_prerequisites'])
x='这是一个理论。'
S['speaking']=item(x,SPEAK,{'scenario':bi('社区观鸟小组准备外出观察。桌上有一套解释鸟类选择觅食地点的观点。你指着这些观点，与同伴讨论。','Your community birdwatching group is preparing an observation outing. On the table is a set of ideas explaining how birds choose feeding locations. Point to these ideas while discussing them with a peer.'),'goal':bi('用“这是一个理论”说明这些观点的类别。','Use 这是一个理论 to identify the category of these ideas.'),'opening':bi('同伴问：“这些观点属于什么类别？”请指着它们回答。','A peer asks, “What category do these ideas belong to?” Point to them and answer.'),'example_response':dict(zh=x,en='This is a theory.',pinyin='Zhe4 shi4 yi1 ge4 li3 lun4.'),'common_mistakes':[{'mistake':'这是一个证明。','correction':'这是一个理论。','explanation_en':'证明 claims a proof in this count-noun response. The supplied situation gives an explanatory account for discussion, not proof; use the selected noun. The mistaken sentence is grammatical but mislabels the supplied referent.'}],'reference_visibility':'post_submission_only','completion_protocol':'rehearsal_only','construction_support':['这 refers to the account on the table, not the outing or birds. 是 = is; 一个 = one item, with explicitly supplied classifier 个. The noun labels the general explanatory account without asserting that it is true. All bird and observation vocabulary is supplied context, not an extra assessed construction.']},['g-shi'])
x='这是一个理论。我推荐这篇短文，因为这些观点能帮助我们安排表演。'
S['writing']=item(x,WRITE,{'task':bi('业余剧团选阅读材料。这里有一篇短文，内容是一套解释故事吸引观众的观点。这些观点能帮助剧团安排表演。写便条：用“这是一个理论”指出内容类别，并用“因为”说明推荐这篇短文的理由。','An amateur theatre group is choosing reading material. A short text here presents a set of ideas explaining how stories hold an audience’s attention. These ideas can help the group plan its performance. Write a note: use 这是一个理论 to identify the content category and 因为 to give your reason for recommending this text.'),'target_construction':'这是一个理论。','expectations':bi('写清内容类别和推荐理由。','Identify the content category and give the recommendation reason.'),'content_guidance':{'0':'No required reason, or no relevant text recommendation.','1':'A recommendation with a stated but thin or vague reason, or an incomplete connection to performance planning.','2':'Recommends the text and explains that its ideas can help the group plan its performance.'},'usage_guidance':{'0':'Target absent or used as a verb or for an unrelated referent.','1':'Explanatory-noun meaning discernible, with an error in the selected identification frame.','2':'Uses 这是一个理论 to identify the clearly supplied explanatory account, without unsupported certainty or proof claims.'},'reference_response':x,'reference_explanation':'The first clause labels the supplied explanatory account. The separate reason links the text’s ideas to performance planning; usefulness is supplied context, not entailed by the noun.','acceptable_variation':['那是一个理论 is acceptable when the text is explicitly indicated as farther away. Keep its explanatory-account reference clear.','A different relevant phrasing of the supplied performance-planning benefit is acceptable.'],'common_failures':['Missing reason gives content 0; a thin stated reason gives content 1.','Do not equate the explanatory label with proof or truth, or identify the physical sheet itself as the theory.'],'reference_visibility':'post_submission_only','feedback_visibility':'post_submission_only','reason_required':True,'missing_reason_content_score':0,'thin_reason_content_score':1,'construction_support':['这 = this supplied explanatory account; 是 = is; 一 + 个 supplies the selected count expression. 我推荐这篇短文 = I recommend this short text. 因为 introduces the recommendation reason. 这些观点能帮助我们安排表演 = these ideas can help us plan our performance. 篇 counts a written text; 能 expresses supplied potential usefulness. Domain terms and reason phrase are explicit chunks.']},['g-shi','g-svo','g-reason-yinwei'])
SEM['e000628']=S
# Manually authored contextual word/phrase table. Longest exact match only; no dictionary lookup or fallback.
RAW='''父亲|fu4 qin1|father: the stated possessor's male parent
理论|li3 lun4|a theory: a general explanatory set of ideas
学习|xue2 xi2|study
词义|ci2 yi4|word meaning
和|he2|and
例句|li4 ju4|example sentence
一个人|yi1 ge4 ren2|a person
的|de5|possessive or modifier marker
双亲|shuang1 qin1|parents
中|zhong1|among; in
男性|nan2 xing4|male
一方|yi1 fang1|one party
同辈|tong2 bei4|of the same generation
手足|shou3 zu2|sibling
下一辈|xia4 yi1 bei4|of the next generation
子女|zi3 nv3|child; offspring
王明|Wang2 Ming2|Wang Ming (name)
小安|Xiao3 An1|Xiao An (name)
是|shi4|is; identifies the relation or category
您|nin2|you (polite)
好|hao3|good; greeting element
您好|nin2 hao3|hello (polite)
请问|qing3 wen4|may I ask
这位|zhe4 wei4|this person (polite reference)
先生|xian1 sheng5|gentleman
谁|shei2|who
今天|jin1 tian1|today
你们|ni3 men5|you (plural)
来找|lai2 zhao3|come to see
哪位|na3 wei4|which person (polite)
他|ta1|he; him (identified man)
我|wo3|I; me (current speaker)
我们|wo3 men5|we; us
林经理|Lin2 jing1 li3|Manager Lin
下午|xia4 wu3|afternoon
三点|san1 dian3|three o'clock
见面|jian4 mian4|meet
好的|hao3 de5|all right
请|qing3|please
先|xian1|first
在|zai4|at; located in
这里|zhe4 li3|here
登记|deng1 ji4|register
然后|ran2 hou4|then
到|dao4|go to
门口|men2 kou3|entrance
等|deng3|wait
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
这个|zhe4 ge5|this
问题|wen4 ti2|question
读|du2|read
短文|duan3 wen2|short text
办公室|ban4 gong1 shi4|office
前台|qian2 tai2|reception desk
女士|nv3 shi4|woman; lady
一位|yi1 wei4|one person (polite count)
来访|lai2 fang3|visit
与|yu3|with; in relation to
什么|shen2 me5|what
关系|guan1 xi5|relationship
她|ta1|she; her (the woman)
兄弟|xiong1 di4|brother; male sibling
儿子|er2 zi5|son
说|shuo1|say
即|ji2|that is
根据|gen1 ju4|according to
情境|qing2 jing4|situation
说话|shuo1 hua4|speak
医院|yi1 yuan4|hospital
你|ni3|you (learner)
选|xuan3|select
张平|Zhang1 Ping2|Zhang Ping (name)
为|wei2|as (nominated role)
紧急联系人|jin3 ji2 lian2 xi4 ren2|emergency contact
电话|dian4 hua4|telephone number
六八二三|liu4 ba1 er4 san1|digits six eight two three
用|yong4|use
说明|shuo1 ming2|state; explain
再|zai4|then
工作人员|gong1 zuo4 ren2 yuan2|staff member
联系|lian2 xi4|contact
问|wen4|ask
写|xie3|write
便条|bian4 tiao2|note
并|bing4|and
理由|li3 you2|reason
社区|she4 qu1|community; neighbourhood
需要|xu1 yao4|need
自行车|zi4 xing2 che1|bicycle
维修|wei2 xiu1|repair
示范|shi4 fan4|demonstration
志愿者|zhi4 yuan4 zhe3|volunteer
陈刚|Chen2 Gang1|Chen Gang (name)
有|you3|have
修车|xiu1 che1|repair bicycles (in this context)
经验|jing1 yan4|experience
推荐|tui1 jian4|recommend
因为|yin1 wei4|because
写清|xie3 qing1|write clearly
用于|yong4 yu2|used for
解释|jie3 shi4|explain
事物|shi4 wu4|things; phenomena
运行|yun4 xing2|operate; work
原因|yuan2 yin1|reason; cause
或|huo4|or
方式|fang1 shi4|manner; way
一套|yi1 tao4|a set of
观点|guan1 dian3|ideas; views
这|zhe4|this (identified explanatory account)
一个|yi1 ge4|one item (number plus classifier)
收|shou1|receive
三号|san1 hao4|number three
材料|cai2 liao4|material; submission
介绍|jie4 shao4|introduce
一下|yi1 xia4|briefly (action softener)
两点|liang3 dian3|two o'clock
开会|kai1 hui4|hold a meeting
桌上|zhuo1 shang4|on the table
名字|ming2 zi5|name
日期|ri4 qi1|date
第一页|di4 yi1 ye4|first page
以后|yi3 hou4|after
归档|gui1 dang4|file; archive
编辑|bian1 ji2|editor
收稿会|shou1 gao3 hui4|submission intake meeting
供稿人|gong1 gao3 ren2|contributor
准备|zhun3 bei4|prepare to
主要|zhu3 yao4|main; primary
内容|nei4 rong2|content
属于|shu3 yu2|belong to
哪一类|na3 yi1 lei4|which category
记录|ji4 lu4|record
某一次|mou3 yi1 ci4|one particular occasion
事情|shi4 qing5|event; occurrence
经过|jing1 guo4|course of events
一份|yi1 fen4|one copy or item (document classifier)
报告|bao4 gao4|report
完成|wan2 cheng2|complete; carry out
一项|yi1 xiang4|one (task classifier phrase)
任务|ren4 wu5|task
步骤|bu4 zhou4|steps; procedure
指南|zhi3 nan2|guide
指|zhi3|refer to; point to
不表示|bu4 biao3 shi4|does not signify
一定|yi1 ding4|necessarily
正确|zheng4 que4|correct
观鸟|guan1 niao3|birdwatching
小组|xiao3 zu3|group
外出|wai4 chu1|go out
观察|guan1 cha2|observe
鸟类|niao3 lei4|birds
选择|xuan3 ze2|choose
觅食|mi4 shi2|forage; feed
地点|di4 dian3|location
指着|zhi3 zhe5|pointing at
这些|zhe4 xie1|these
同伴|tong2 ban4|peer; companion
讨论|tao3 lun4|discuss
类别|lei4 bie2|category
它们|ta1 men5|them (the ideas)
证明|zheng4 ming2|proof (noun in this response)
业余|ye4 yu2|amateur
剧团|ju4 tuan2|theatre group
阅读|yue4 du2|reading
一篇|yi1 pian1|one written text (classifier phrase)
故事|gu4 shi5|story
吸引|xi1 yin3|attract; hold attention
观众|guan1 zhong4|audience
能|neng2|can; have potential to
帮助|bang1 zhu4|help
安排|an1 pai2|plan; arrange
表演|biao3 yan3|performance
指出|zhi3 chu1|identify; point out
这篇|zhe4 pian1|this written text
那|na4|that
'''
M={}
for l in RAW.strip().splitlines():
 a,p,g=l.split('|');M[a]=(p,g)
PUNCT='。，：；？！“”、（）'
def seg(t,e):
 out=[];at=0
 while at<len(t):
  if t[at].isspace():at+=1;continue
  if t[at] in PUNCT:out.append(dict(surface=t[at],entry_id=None,gloss=None,pinyin=None));at+=1;continue
  found=[w for w in M if t.startswith(w,at)]
  if not found:raise ValueError((e,t,at,t[at:]))
  w=max(found,key=len);p,g=M[w];out.append(dict(surface=w,entry_id=e if w==('父亲' if e=='e000627' else '理论') else None,gloss=g,pinyin=p));at+=len(w)
 return out
for row in P['items']:
 e=row['entry_id'];semantic=SEM[e]
 for kind,it in semantic.items():
  it['segments']=seg(it['text'],e)
  it['field_segments']=[dict(path=path,segments=seg(value,e)) for path,value in starter.field_coverage.discover_fields(it)]
 path=ROOT/row['semantic_output'];path.write_text(json.dumps(semantic,ensure_ascii=False,indent=2)+'\n')
 # Exact saved source, not the builder object, is the assembly input.
 saved=json.loads(path.read_text());obj=json.loads((ROOT/row['objective_path']).read_text());bundle=starter.assemble(obj,row['job'],saved)
 (OWN/(e+'-dry-bundle.json')).write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+'\n')
 print(e,len(bundle['assets']),bundle['assets'][1]['difficulty']['han_characters'],starter.validate_bundle(bundle))
