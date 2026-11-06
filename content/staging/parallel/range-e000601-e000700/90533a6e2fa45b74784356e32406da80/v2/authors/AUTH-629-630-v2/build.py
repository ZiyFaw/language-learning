from pathlib import Path
import json, sys, re, hashlib, datetime, copy
ROOT=Path.cwd(); BASE=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'
OWN=BASE/'authors/AUTH-629-630-v2'
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter
import field_coverage
packet=starter.read(BASE/'packets/AUTH-629-630-v2.json')
# Entire support inventory below is manually authored for these contexts, not dictionary selection.
TABLE='''
简单|jian3 dan1|uncomplicated
结构|jie2 gou4|arrangement and connections of parts
这个|zhe4 ge5|this
游戏|you2 xi4|game
的|de5|linking modifier to its referent
规则|gui1 ze2|rules
很|hen3|affirmative adjective-predicate linker here
不复杂|bu4 fu4 za2|not complicated
活动|huo2 dong4|activity
过程|guo4 cheng2|procedure
或|huo4|or
部件|bu4 jian4|component parts
排列|pai2 lie4|arrangement
和连接|he2 lian2 jie1|and connections
看|kan4|look at; examine
桥|qiao2|bridge
模型|mo2 xing2|model
请|qing3|please
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
问题|wen4 ti2|question
读|du2|read
短文|duan3 wen2|short passage
今天|jin1 tian1|today
我|wo3|I
在|zai4|at; in (location)
诊所|zhen3 suo3|clinic
预约|yu4 yue1|book an appointment
下周|xia4 zhou1|next week
医生|yi1 sheng1|doctor
门口|men2 kou3|entrance
有|you3|there is; have
一张|yi1 zhang1|one (flat-item classifier)
通知|tong1 zhi1|notice
上面|shang4 mian4|on it
写|xie3|write
地址|di4 zhi3|address
电话|dian4 hua4|telephone number
方式|fang1 shi4|method
对|dui4|to; concerning
朋友|peng2 you5|friend
说|shuo1|say
这里|zhe4 li3|here
流程|liu2 cheng2|procedure
周二|zhou1 er4|Tuesday
上午|shang4 wu3|morning
去|qu4|go
来访者|lai2 fang3 zhe3|visitor
报告|bao4 gao4|report
怎样|zen3 yang4|how
评价|ping2 jia4|assess
认为|ren4 wei2|consider
复杂|fu4 za2|complicated
没有|mei2 you3|has not; does not have
作出|zuo4 chu1|make (an assessment)
表示|biao3 shi4|expresses
用|yong4|use
说明|shuo1 ming2|explain
意思|yi4 si5|meaning
你|ni3|you
换|huan4|replace
遥控器|yao2 kong4 qi4|remote control
电池|dian4 chi2|battery
犹豫|you2 yu4|hesitate
电池盖|dian4 chi2 gai4|battery cover
背面|bei4 mian4|back side
主语|zhu3 yu3|subject of the clause
安慰|an1 wei4|reassure
不是|bu4 shi4|is not
这句|zhe4 ju4|this sentence
中|zhong1|in
删去|shan1 qu4|remove
是|shi4|be; identification marker
烹饪|peng1 ren4|cooking
小组|xiao3 zu3|group
第一次|di4 yi1 ci4|first time
聚会|ju4 hui4|meeting
做|zuo4|make
番茄汤|fan1 qie2 tang1|tomato soup
食材|shi2 cai2|ingredients
已经|yi3 jing1|already
齐全|qi2 quan2|all available
推荐|tui1 jian4|recommend
给|gei3|to; for
大家|da4 jia1|everyone
并|bing4|and
因为|yin1 wei4|because
理由|li3 you2|reason
写出|xie3 chu1|write out
明确|ming2 que4|explicit
这道|zhe4 dao4|this (dish classifier)
汤|tang1|soup
我们|wo3 men5|we
卖家|mai4 jia1|seller
二手|er4 shou3|secondhand
折叠桌|zhe2 die2 zhuo1|folding table
周六|zhou1 liu4|Saturday
下午|xia4 wu3|afternoon
家|jia1|home
买家|mai3 jia1|buyer
好|hao3|okay
这张|zhe4 zhang1|this (table classifier)
桌子|zhuo1 zi5|table
然后|ran2 hou4|then
决定|jue2 ding4|decide
买不买|mai3 bu4 mai3|whether to buy
可以|ke3 yi3|may; permitted
先|xian1|first; before another action
想|xiang3|want to
什么|shen2 me5|what
信息|xin4 xi1|information
材料|cai2 liao4|materials it is made of
售价|shou4 jia4|selling price
要求|yao1 qiu2|request
同伴|tong2 ban4|collaborator
纸|zhi3|paper
风筝|feng1 zheng5|kite
弯曲|wan1 qu1|bend
不均匀|bu4 jun1 yun2|uneven
哪里|na3 li3|where
开始|kai1 shi3|begin
检查|jian3 cha2|inspect
建议|jian4 yi4|suggest
修理|xiu1 li3|repair
之前|zhi1 qian2|before
一起|yi4 qi3|together
社区|she4 qu1|community
再用|zai4 yong4|reuse
纸板|zhi3 ban3|cardboard
包装|bao1 zhuang1|packaging
运输|yun4 shu1|transport
易碎|yi4 sui4|fragile
杯子|bei1 zi5|mug here
需要|xu1 yao4|need
支撑|zhi1 cheng1|support
提议|ti2 yi4|propose
时|shi2|when; during
'''
M={}
for line in TABLE.strip().splitlines():
 s,p,g=line.split('|'); M[s]=(p,g)
# Chunk additions are manually chosen where a contextual collocation needs its own reading or gloss.
M.update({'在运输时':('zai4 yun4 shu1 shi2','during transport'),'三点':('san1 dian3','three o’clock'),'来':('lai2','come'),'吧':('ba5','softens a suggestion'),'提出':('ti2 chu1','put forward'),'卖':('mai4','sell'),'谈':('tan2','discuss'),'例句':('li4 ju4','example sentence'),'作':('zuo4','serve as'),'从':('cong2','from'),'来看':('lai2 kan4','come to look at'),'和':('he2','and'),'后':('hou4','after'),'再':('zai4','then'),'这':('zhe4','this'),'要':('yao4','want to; need to'),'了解':('liao3 jie3','find out about'),'连接':('lian2 jie1','connections'),'事先':('shi4 xian1','beforehand'),'不知道':('bu4 zhi1 dao4','do not know'),'怎么':('zen3 me5','how'),'能':('neng2','can'),'让':('rang4','let'),'还':('hai2','also'),'呢':('ne5','question particle'),'吗':('ma5','yes/no question particle')})
def seg(text,eid):
 out=[]; at=0
 while at<len(text):
  c=text[at]
  if c.isspace(): at+=1; continue
  if not re.match(r'[\u3400-\u9fffA-Za-z0-9]',c):
   out.append(dict(surface=c,entry_id=None,pinyin=None,gloss=None)); at+=1; continue
  matches=[s for s in M if text.startswith(s,at)]
  if not matches: raise ValueError('Missing authored annotation: '+text[at:]+' IN '+text)
  s=max(matches,key=len); p,g=M[s]
  target={'e000629':'简单','e000630':'结构'}[eid]
  out.append(dict(surface=s,entry_id=eid if s==target else None,pinyin=p,gloss=g)); at+=len(s)
 return out
def pin(text,eid): return ' '.join(s['pinyin'] if s['pinyin'] else s['surface'] for s in seg(text,eid))
def bi(zh,en): return dict(zh=zh,en=en)
def ex(zh,en,eid): return dict(zh=zh,en=en,pinyin=pin(zh,eid))
def item(text,instructions,payload,grammar): return dict(text=text,instructions=instructions,payload=payload,grammar_prerequisites=grammar)
def finish(records,eid):
 for r in records.values():
  r['segments']=seg(r['text'],eid)
  r['field_segments']=[dict(path=p,segments=seg(s,eid)) for p,s in field_coverage.discover_fields(r)]
 return records

def make629():
 e='e000629'; R={}
 t='这个游戏的规则很简单。'
 R['introduction']=item(t,bi('看例句，了解意思。','Read the example and learn the meaning.'),dict(explanation_en='An instructor demonstrates a card game with a sample turn: play one card, then the next player plays. The rules are uncomplicated. This adjective evaluates the rules or procedure of an identified activity.',meaning_zh='活动的规则或过程不复杂。',example=ex(t,'The rules of this game are uncomplicated.',e),usage_notes=['Explicit subject + hen + target adjective. The predicate contains no copula. Here hen need not mean emphatic very. The whole activity subject is supplied as a scaffold. Uncomplicated does not guarantee speed, safety or success.'],pronunciation_notes='Citation reading jian3 dan1; no audio claim.'),['g-possessive-de'])
 t='今天我在诊所预约下周的医生。门口有一张通知，上面写地址和电话。我对朋友说，这里的预约流程很简单。我周二上午去诊所。'
 scenario=bi('来访者报告诊所预约。','A visitor reports on booking a clinic appointment.')
 q=dict(id='q1',prompt=bi('来访者怎样评价这里的预约流程？','How does the visitor assess this clinic’s booking procedure?'),options=[dict(id='A',text=bi('认为预约流程复杂。','Considers the booking procedure complicated.')),dict(id='B',text=bi('认为预约流程不复杂。','Considers the booking procedure uncomplicated.')),dict(id='C',text=bi('没有对预约流程作出评价。','Has made no assessment of the booking procedure.'))],answer='B',explanation=bi('很简单表示预约流程不复杂。','The target adjective says the booking procedure is uncomplicated.'),evidence_quote='这里的预约流程很简单',target_dependent=True)
 for k in ('listening','reading'):
  p=dict(scenario=scenario,questions=[copy.deepcopy(q)],pinyin=pin(t,e),translation_en='Today I book an appointment at the clinic to see a doctor next week. There is a notice at the entrance with the address and phone number on it. I tell my friend that the booking procedure here is uncomplicated. I go to the clinic on Tuesday morning.')
  if k=='listening': p.update(speakers=[dict(id='visitor',role='Visitor reporting to a friend')],turns=[dict(speaker='visitor',text=t)],delivery_notes='One neutral monologue; no special stress pointing to the key.',pronunciation_notes='Citation target reading jian3 dan1; ordinary connected speech requires later audio review.')
  R[k]=item(t,packet['receptive_directions'][k],p,['g-svo','g-time-before-verb','g-location-zai','g-you','g-possessive-de','g-question-word','g-negation-mei'])
 t='换遥控器电池很简单。'
 R['speaking']=item(t,bi('对朋友说，安慰朋友。','Speak to reassure your friend.'),dict(scenario=bi('朋友换遥控器电池之前犹豫。电池盖在背面。','Your friend hesitates before replacing the remote’s batteries. Its battery cover is on the back. You consider the replacement procedure uncomplicated.'),goal=bi('用“换遥控器电池”作主语，用“很简单”评价这个过程。','Use the supplied activity subject “replacing the remote’s batteries” followed by hen and the target adjective to assess the procedure as uncomplicated.'),opening=bi('我不知道怎么开始。你怎样评价换遥控器电池？','I don’t know how to begin. How do you assess replacing the remote’s batteries?'),example_response=ex(t,'Replacing the remote’s batteries is uncomplicated.',e),reference_visibility='post_submission_only',completion_protocol='rehearsal_only',common_mistakes=[dict(mistake='换遥控器电池是很简单。',correction='换遥控器电池很简单。')],correction_note_en='In the selected neutral adjective-predicate practice, omit the copula; copular emphatic constructions are outside this task, not a claim that every copular adjective sequence is impossible.',construction_scaffold_en='The supplied activity phrase names the procedure. Attach hen + adjective directly to that explicit subject. Battery-cover location is supporting context, not a promise of safety.'),['g-svo','g-location-zai','g-question-word'])
 t='我推荐番茄汤。做番茄汤很简单，因为食材已经齐全。'
 p=dict(task=bi('烹饪小组第一次聚会。食材已经齐全。给大家推荐番茄汤，用“做番茄汤很简单”评价过程，并用“因为”写出食材齐全这个理由。','For a cooking club’s first meeting, recommend tomato soup. All ingredients are already available. Assess its procedure using “making tomato soup + hen + target adjective”, and use because to give ingredient availability as the reason for the recommendation.'),target_construction='Explicit activity subject + hen + target adjective; separate because clause supports the recommendation.',expectations=bi('写出推荐、明确主语、很简单和食材齐全这个理由。','Include the recommendation, an explicit activity subject, hen plus the target adjective, and the supplied ingredient-availability reason.'),content_guidance={'0':'No relevant recommendation, or missing reason.','1':'Relevant recommendation with a stated but thin or unclear reason.','2':'Recommend tomato soup, assess its procedure, and clearly justify choosing it with available ingredients.'},usage_guidance={'0':'Target absent or does not express uncomplicated procedure.','1':'Meaning recoverable but selected explicit-subject adjective predicate has an error.','2':'Accurate explicit activity subject + hen + target adjective.'},reference_response=t,reference_response_bilingual=ex(t,'I recommend tomato soup. Making tomato soup is uncomplicated, because all the ingredients are already available.',e),reference_explanation='Ingredient availability supports choosing this dish; it does not define uncomplicated or follow inevitably from it.',acceptable_variation=['The recommendation and assessment may be separate sentences; retain the explicit activity subject and a clear supplied reason.'],common_failures=['Omitting the reason scores content 0.','A bare object without an activity subject does not meet the selected frame.'],reference_visibility='post_submission_only',feedback_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1)
 R['writing']=item(t,bi('写推荐和理由。','Write a recommendation and reason.'),p,['g-svo','g-reason-yinwei'])
 return finish(R,e)

def make630():
 e='e000630'; R={}; t='请看桥模型的结构。'
 R['introduction']=item(t,bi('看例句，了解意思。','Read the example and learn the meaning.'),dict(explanation_en='At a science museum a guide shows a cutaway bridge model. Its deck rests on supports. The noun refers to the arrangement and connections of parts of this concrete object, rather than the object as a whole or its constituent materials.',meaning_zh='部件的排列和连接。',example=ex(t,'Please look at the structure of the bridge model.',e),usage_notes=['Use the supplied viewing verb + explicit concrete object + associative linker + target noun. The viewing request does not establish strength or suitability.'],pronunciation_notes='Citation reading jie2 gou4; classifier uses and abstract referents remain outside this practice.'),['g-svo','g-possessive-de'])
 turns=[('seller','我卖这张二手折叠桌。周六下午我在家，你可以来看。'),('buyer','好，我先看这张桌子的结构，然后决定买不买。'),('seller','可以，周六下午三点来我家吧。')]
 t='\n'.join(s for _,s in turns)
 q=dict(id='q1',prompt=bi('买家想看桌子的什么信息？','What information about the table does the buyer want to examine?'),options=[dict(id='A',text=bi('桌子部件的排列和连接。','The arrangement and connections of the table’s parts.')),dict(id='B',text=bi('桌子的材料。','The materials the table is made of.')),dict(id='C',text=bi('桌子的售价。','The table’s selling price.'))],answer='A',explanation=bi('结构表示部件的排列和连接。','The target noun refers to the arrangement and connections of the parts.'),evidence_quote='我先看这张桌子的结构',target_dependent=True)
 for k in ('listening','reading'):
  p=dict(scenario=bi('买家和卖家谈二手折叠桌。','A buyer and seller discuss a secondhand folding table.'),questions=[copy.deepcopy(q)],pinyin=pin(t,e),translation_en='Seller: I’m selling this secondhand folding table. I’ll be at home on Saturday afternoon; you can come to look. Buyer: Okay, I’ll first examine the structure of this table, then decide whether to buy it. Seller: Certainly, come to my home at three on Saturday afternoon.')
  if k=='listening':p.update(speakers=[dict(id='seller',role='Seller of folding table'),dict(id='buyer',role='Potential buyer')],turns=[dict(speaker=s,text=x) for s,x in turns],delivery_notes='Conversational delivery; distinct voices and neutral emphasis.',pronunciation_notes='Target citation reading jie2 gou4; no recording produced.')
  R[k]=item(t,packet['receptive_directions'][k],p,['g-svo','g-possessive-de','g-time-before-verb','g-location-zai','g-question-word'])
 t='我们先看纸风筝的结构。'
 R['speaking']=item(t,bi('对同伴提出检查建议。','Propose an inspection to your collaborator.'),dict(scenario=bi('你和同伴做纸风筝。纸风筝弯曲不均匀。','You and your collaborator made a paper kite. It bends unevenly. You have not chosen a repair.'),goal=bi('修理之前，用“看纸风筝的结构”建议一起检查。','Before suggesting a repair, use the viewing verb + paper kite + associative linker + target noun to propose examining its part arrangement together.'),opening=bi('我们从哪里开始检查？','Where should we begin the inspection?'),example_response=ex(t,'Let’s first look at the structure of the paper kite.',e),reference_visibility='post_submission_only',completion_protocol='rehearsal_only',common_mistakes=[dict(mistake='我们先看纸风筝结构。',correction='我们先看纸风筝的结构。')],correction_note_en='Practice the explicit associative-linker form required here. Compact noun compounds may occur in other contexts; this feedback concerns the selected practice form rather than declaring every linker omission ungrammatical.',construction_scaffold_en='The viewing verb means look at; the supplied concrete object is paper kite. The associative linker connects that object to the arrangement of its parts. The inspection has no predetermined repair result.'),['g-svo','g-possessive-de','g-question-word'])
 t='我们先看纸板包装的结构，因为杯子在运输时需要支撑。'
 p=dict(task=bi('社区小组想再用纸板包装运输易碎杯子。用“看纸板包装的结构”提出检查建议，并用“因为”写出杯子在运输时需要支撑这个理由。','A community group wants to reuse cardboard packaging to transport a fragile mug. Use the viewing verb + cardboard packaging + associative linker + target noun to propose examining its part arrangement, and use because to state that the mug needs support during transport.'),target_construction='Viewing verb + explicit cardboard packaging object + associative linker + target noun; because + supplied transport-support reason.',expectations=bi('写出看纸板包装的结构这个建议和杯子需要支撑这个理由。','Include the proposal to examine the cardboard packaging’s structure and the reason that the mug needs support during transport.'),content_guidance={'0':'No relevant inspection proposal, or missing reason.','1':'Relevant proposal with a stated but thin or unclear reason.','2':'Proposes examining the packaging and clearly connects this to the mug’s need for support during transport.'},usage_guidance={'0':'Target absent or used for materials rather than arrangement.','1':'Target meaning recoverable but viewing construction or explicit linker has an error.','2':'Accurate viewing verb + explicit packaging object + associative linker + target noun.'},reference_response=t,reference_response_bilingual=ex(t,'Let’s first look at the structure of the cardboard packaging, because the mug needs support during transport.',e),reference_explanation='The supplied need for support motivates inspection before choosing a reuse plan. Inspection alone does not establish that the packaging will protect the mug.',acceptable_variation=['The proposal and reason may be separate sentences with an explicit reason connection.'],common_failures=['Missing reason scores content 0.','An inspection request alone does not explain the transport need.'],reference_visibility='post_submission_only',feedback_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1)
 R['writing']=item(t,bi('写检查建议和理由。','Write an inspection proposal and reason.'),p,['g-svo','g-possessive-de','g-reason-yinwei','g-location-zai'])
 return finish(R,e)

if __name__=='__main__':
 for e,maker in [('e000629',make629),('e000630',make630)]:
  if e=='e000629': continue
  if (OWN/(e+'-semantic-v3.json')).exists(): continue
  data=maker()
  starter.save(OWN/(e+'-semantic-v3.json'),data)
  print(e,'saved',sum('\u3400'<=c<='\u9fff' for c in data['reading']['text']))
