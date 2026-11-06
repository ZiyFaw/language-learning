import json,sys,re,hashlib,copy
from pathlib import Path
ROOT=Path.cwd();sys.path.insert(0,str(ROOT/'content/production/starter'));import starter
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'
P=json.loads((BASE/'packets/AUTH-601-605-v2.json').read_text());OUT=ROOT/P['owned_path']
D={}
def words(s):
 for line in s.strip().split('\n'):
  a,b,c=line.split('|');D[a]=(b,c)
words('''我|wo3|I
你|ni3|you
他|ta1|he
她|ta1|she
我们|wo3 men5|we
是|shi4|am/is/are
不|bu4|not
没有|mei2 you3|do not have
有|you3|have
的|de5|modifier linking particle
在|zai4|at
里|li3|in
了|le5|completed action marker
要|yao4|need to
想|xiang3|want to
会|hui4|can (learned ability)
请|qing3|please
先|xian1|first
再|zai4|then
也|ye3|also
很|hen3|very
因为|yin1 wei4|because
所以|suo3 yi3|so
而且|er2 qie3|but also
不仅|bu4 jin3|not only
联系|lian2 xi4|contact a person
警察|jing3 cha2|police officer
记录|ji4 lu4|write information down
人物|ren2 wu4|character in a novel
今天|jin1 tian1|today
明天|ming2 tian1|tomorrow
下午|xia4 wu3|afternoon
上午|shang4 wu3|morning
晚上|wan3 shang5|evening
现在|xian4 zai4|now
星期六|xing1 qi1 liu4|Saturday
老师|lao3 shi1|teacher
医生|yi1 sheng1|doctor
学生|xue2 sheng5|student
朋友|peng2 you5|friend
爸爸|ba4 ba5|dad
哥哥|ge1 ge5|older brother
姐姐|jie3 jie5|older sister
妈妈|ma1 ma5|mom
同学|tong2 xue2|classmate
小林|Xiao3 Lin2|Xiaolin (name)
小王|Xiao3 Wang2|Xiaowang (name)
小李|Xiao3 Li3|Xiaoli (name)
小陈|Xiao3 Chen2|Xiaochen (name)
王老师|Wang2 lao3 shi1|Teacher Wang
李老师|Li3 lao3 shi1|Teacher Li
张老师|Zhang1 lao3 shi1|Teacher Zhang
学校|xue2 xiao4|school
医院|yi1 yuan4|hospital
书店|shu1 dian4|bookshop
家|jia1|home
工作|gong1 zuo4|work
上班|shang4 ban1|go to work
见面|jian4 mian4|meet
时间|shi2 jian1|time
地点|di4 dian3|place
地址|di4 zhi3|address
电话|dian4 hua4|phone number
号码|hao4 ma3|number
手机|shou3 ji1|mobile phone
给|gei3|give
看|kan4|look at/read
读|du2|read
听|ting1|listen to
写|xie3|write
说|shuo1|say
告诉|gao4 su5|tell
回答|hui2 da2|answer
问|wen4|ask
这个|zhe4 ge5|this
问题|wen4 ti2|question
短文|duan3 wen2|short passage
录音|lu4 yin1|recording
用|yong4|use
笔|bi3|pen
纸|zhi3|paper
纸上|zhi3 shang4|on paper
本子|ben3 zi5|notebook
本子上|ben3 zi5 shang4|in the notebook
写字|xie3 zi4|write characters
名字|ming2 zi5|name
原因|yuan2 yin1|reason
为什么|wei4 shen2 me5|why
什么|shen2 me5|what
谁|shei2|who
哪|na3|which
做什么|zuo4 shen2 me5|do what
怎么|zen3 me5|how
两|liang3|two
句|ju4|sentence (counter)
话|hua4|words
一句话|yi1 ju4 hua4|one sentence
两句话|liang3 ju4 hua4|two sentences
一个|yi1 ge5|one (general counter)
好|hao3|good
忙|mang2|busy
方便|fang1 bian4|convenient
容易|rong2 yi4|easy
忘|wang4|forget
忘记|wang4 ji4|forget
帮助|bang1 zhu4|help
找|zhao3|find
喜欢|xi3 huan5|like
小说|xiao3 shuo1|novel
故事|gu4 shi5|story
书|shu1|book
书里|shu1 li3|in the book
小说里|xiao3 shuo1 li3|in the novel
谁是|shei2 shi4|who is
勇敢|yong3 gan3|brave
认真|ren4 zhen1|careful/conscientious
善良|shan4 liang2|kindhearted
有意思|you3 yi4 si5|interesting
唱歌|chang4 ge1|sing
跳舞|tiao4 wu3|dance
做饭|zuo4 fan4|cook
游泳|you2 yong3|swim
中文|Zhong1 wen2|Chinese language
英文|Ying1 wen2|English language
学|xue2|learn
教|jiao1|teach
能|neng2|be able to
一起|yi4 qi3|together
还|hai2|still
都|dou1|both/all
知道|zhi1 dao4|know
这|zhe4|this
那|na4|that
这本|zhe4 ben3|this (book counter)
一本|yi1 ben3|one (book counter)
新|xin1|new
一|yi1|one
二|er4|two
三|san1|three
点|dian3|o'clock
七点|qi1 dian3|seven o'clock
八点|ba1 dian3|eight o'clock
九点|jiu3 dian3|nine o'clock
十点|shi2 dian3|ten o'clock
到|dao4|to/arrive at
去|qu4|go
来|lai2|come
吃饭|chi1 fan4|eat a meal
休息|xiu1 xi5|rest
喝茶|he1 cha2|drink tea
但是|dan4 shi4|but
学习|xue2 xi2|study
练习|lian4 xi2|practice
意思|yi4 si5|meaning
例句|li4 ju4|example sentence
说说|shuo1 shuo5|talk about
介绍|jie4 shao4|introduce
职业|zhi2 ye4|occupation
事情|shi4 qing5|thing/matter
旅游|lv3 you2|travel for pleasure
计划|ji4 hua4|plan
见|jian4|see/meet
需要|xu1 yao4|need
下雨|xia4 yu3|rain
带|dai4|bring
伞|san3|umbrella
买|mai3|buy
走|zou3|walk
路|lu4|road
不懂|bu4 dong3|do not understand
不同|bu4 tong2|different
每|mei3|each
一天|yi1 tian1|day
和|he2|and
让|rang4|let/have someone do
等|deng3|wait for
开门|kai1 men2|open the door
打电话|da3 dian4 hua4|make a phone call
发消息|fa1 xiao1 xi5|send a message
消息|xiao1 xi5|message
作业|zuo4 ye4|homework
活动|huo2 dong4|activity
开始|kai1 shi3|start
迟到|chi2 dao4|be late
学会|xue2 hui4|learn to
大家|da4 jia1|everyone
这样|zhe4 yang4|this way
以后|yi3 hou4|later
今天的|jin1 tian1 de5|today's
女儿|nv3 er2|daughter
儿子|er2 zi5|son
不同的|bu4 tong2 de5|different
选|xuan3|choose
读读|du2 du5|read through
再说|zai4 shuo1|then say
说出|shuo1 chu1|say aloud
写出|xie3 chu1|write out
理由|li3 you2|reason
听听|ting1 ting5|listen
''')

def seg(text,eid):
 out=[];i=0;keys=sorted(D,key=len,reverse=True)
 target=P['items'][int(eid[-3:])-601]['objective']['pronunciation']['pinyin_numbered']
 while i<len(text):
  c=text[i]
  if c.isspace():i+=1;continue
  if not c.isalnum():out.append(dict(surface=c,entry_id=None,gloss=None,pinyin=None));i+=1;continue
  w=next((w for w in keys if text.startswith(w,i)),None)
  if w is None:raise ValueError('Missing authored annotation: '+text[i:]+' in '+text)
  pin,g=D[w];out.append(dict(surface=w,entry_id=eid if w==['联系','警察','记录','不仅','人物'][int(eid[-3:])-601] else None,gloss=g,pinyin=pin));i+=len(w)
 return out

def bi(zh,en):return dict(zh=zh,en=en)
def py(s,e):return ' '.join(t['pinyin'] if t['pinyin'] else t['surface'] for t in seg(s,e))
DATA=[
 dict(target='联系',passage='明天我们去学校见王老师。我不知道见面的时间，先联系王老师，再告诉小林。小林今天很忙，晚上才看手机。我现在在家等老师的消息。',trans="Tomorrow we are going to school to meet Teacher Wang. I don't know the meeting time, so I will first contact Teacher Wang and then tell Xiaolin. Xiaolin is busy today and will only look at the phone this evening. I am at home now waiting for the teacher's message.",q='我先做什么？',qe='What will I do first?',opts=[('联系王老师。','Contact Teacher Wang.'),('去学校。','Go to school.'),('告诉小林。','Tell Xiaolin.')],quote='先联系王老师',expl='我先联系王老师，再告诉小林。',exple='The speaker will first get in touch with Teacher Wang, then tell Xiaolin.',intro='我今天联系姐姐。',introen='I will contact my older sister today.',meaning='找一个人说话。',explain='联系 means to contact a person. Put the person directly after the verb; the communication medium is open.',note='This objective uses a person as the direct object. Noun meanings and other contact constructions are outside it.',sp_s='你不知道作业。小王知道。',sp_e='You do not know what the homework is. Xiaowang knows.',goal='说说你要联系谁。',goale='Say whom you will contact to find out the homework.',open='请先说你要做什么。',opene='Start by saying what you will do.',sp='我要联系小王，问今天的作业。',spen="I need to contact Xiaowang to ask about today's homework.",mist='我要小王联系。',corr='我要联系小王。',task='你要旅游，不知道地址。写出你要联系谁，也写出原因。',taske='You are planning a trip and do not know the address. Write whom you will contact and why.',ref='我要联系朋友，因为我不知道地址。',con='Subject + 联系 + person',reason='The reason explains the information needed from the person.'),
 dict(target='警察',passage='今天小林在学校介绍家人。她说，爸爸是警察，妈妈是医生，哥哥是老师。爸爸每天很早去上班，晚上回家和大家一起吃饭。小林很喜欢听爸爸说工作的事情。',trans="Today Xiaolin introduces her family at school. She says Dad is a police officer, Mom is a doctor, and her older brother is a teacher. Dad goes to work early every day and comes home in the evening to eat with everyone. Xiaolin really likes listening to Dad talk about work.",q='小林的爸爸做什么工作？',qe="What is Xiaolin's dad's occupation?",opts=[('老师。','Teacher.'),('医生。','Doctor.'),('警察。','Police officer.')],answer='C',quote='爸爸是警察',expl='她说爸爸是警察。',exple='She identifies Dad as a police officer.',intro='小陈是警察。',introen='Xiaochen is a police officer.',meaning='一个人的职业。',explain='警察 can refer to a police officer. Identify the occupation with person + 是 + 警察.',note='The bare occupation noun after 是 needs no Chinese equivalent of the English article a. Collective police references are outside this objective.',sp_s='你的姐姐是警察。朋友问她的工作。',sp_e='Your older sister is a police officer. A friend asks about her job.',goal='介绍姐姐的职业。',goale='Tell your friend your older sister’s occupation.',open='请先说姐姐的工作。',opene='Start by telling your friend what your sister does.',sp='我的姐姐是警察。',spen='My older sister is a police officer.',mist='我的姐姐警察。',corr='我的姐姐是警察。',task='小王是警察。你想听他说工作。写出他的职业，也写出你想听的原因。',taske='Xiaowang is a police officer. You want to hear about his work. State his occupation and give a specific reason you want to hear about it.',ref='小王是警察。我想听他说工作，因为我想知道他怎么帮助大家。',con='Person + 是 + 警察',reason='The reason identifies what the writer wants to learn about the job.'),
 dict(target='记录',passage='明天学校有活动。李老师告诉我们开始的时间和地点。我用笔在本子上记录时间，朋友写地点。这样我们明天就知道几点去，也知道去哪里，不会迟到。',trans='There is an activity at school tomorrow. Teacher Li tells us the starting time and place. I use a pen to record the time in a notebook, and my friend writes the place. This way tomorrow we will know what time to go and where to go, and will not be late.',q='我用笔做什么？',qe='What do I do with a pen?',opts=[('记录地点。','Write down the place.'),('记录时间。','Write down the time.'),('写朋友的名字。',"Write my friend's name.")],answer='B',quote='我用笔在本子上记录时间',expl='我记录时间，朋友写地点。',exple='I write down the time; my friend writes the place.',intro='我用笔记录电话号码。',introen='I use a pen to write down the phone number.',meaning='写出需要的信息。',explain='记录 means to record information. Here it is used for writing information down; put that information after the verb.',note='Writing is the chosen setting, not a requirement of every use of 记录. Noun and achievement-record uses are outside this objective.',sp_s='医生说你明天上午九点去医院。你有纸和笔。',sp_e='The doctor says to come to the hospital tomorrow at nine in the morning. You have paper and a pen.',goal='说说你要记录什么。',goale='Tell the doctor what information you will write down.',open='请先说你要做什么。',opene='Start by saying what you will do.',sp='我要用笔记录时间。',spen='I will use a pen to write down the time.',mist='我要时间记录。',corr='我要记录时间。',task='朋友告诉你新书店的地址。写出你要用笔记录什么，也写出原因。',taske='A friend tells you the address of a new bookshop. Say what you will write down with a pen and explain why.',ref='我要用笔记录地址，因为我容易忘记。',con='Subject + 记录 + information',reason='The reason explains why a written note is useful.'),
 dict(target='不仅',passage='星期六学校有活动。小李不仅会唱歌，而且会跳舞。老师请她下午来学校。我们都想和她一起练习，也想听她说说学习的事情。现在我们先在学校喝茶，等她来。',trans='There is an activity at school on Saturday. Xiaoli can not only sing but also dance. The teacher asks her to come to school in the afternoon. We all want to practice with her and hear her talk about learning. Now we are having tea at school first, waiting for her to come.',q='小李会做什么？',qe='What can Xiaoli do?',opts=[('会唱歌，不会跳舞。','She can sing but cannot dance.'),('会跳舞，不会唱歌。','She can dance but cannot sing.'),('会唱歌，也会跳舞。','She can sing and dance.')],answer='C',quote='小李不仅会唱歌，而且会跳舞',expl='小李会唱歌，也会跳舞。',exple='不仅…而且… affirms both abilities: singing and dancing.',intro='哥哥不仅会中文，而且会英文。',introen='My older brother knows not only Chinese but also English.',meaning='两件事情都说。',explain='With one shared subject, 不仅 + predicate A + 而且 + predicate B says both descriptions apply. B adds to A; A is affirmed.',note='Keep the shared subject before 不仅 and use parallel predicates. Alternative connectors and subject placements are outside this objective.',sp_s='你的妈妈会做饭，也会游泳。',sp_e='Your mom can cook and can swim.',goal='用不仅和而且介绍妈妈。',goale='Describe both of Mom’s abilities using the complete 不仅…而且… pattern.',open='请先说妈妈。',opene='Start with Mom as the shared subject.',sp='妈妈不仅会做饭，而且会游泳。',spen='Mom can not only cook but also swim.',mist='妈妈不仅会做饭，但是会游泳。',corr='妈妈不仅会做饭，而且会游泳。',task='你想和朋友一起学习。朋友会中文，也会英文。用不仅和而且介绍朋友，再写出想一起学习的原因。',taske='You want to study with a friend who knows Chinese and English. Use the complete 不仅…而且… construction to describe both abilities, then explain why you want to study together.',ref='朋友不仅会中文，而且会英文。我想和他一起学习，因为他能帮助我学中文。',con='One subject + 不仅 + predicate A + 而且 + predicate B',reason='The reason connects studying together to help with Chinese.'),
 dict(target='人物',passage='我今天读一本新小说。小说里的人物小陈是学生，他喜欢帮助同学。朋友问我喜欢谁，我说喜欢小陈，因为他很善良。晚上我想再读这本书，也想和朋友说说这个故事。',trans='Today I am reading a new novel. Xiaochen, a character in the novel, is a student who likes helping classmates. A friend asks whom I like. I say Xiaochen, because he is kindhearted. Tonight I want to read this book again and talk about the story with my friend.',q='小陈在这段话里是谁？',qe='Who is Xiaochen in this passage?',opts=[('写小说的老师。','A teacher who writes novels.'),('小说里的人物。','A character in the novel.'),('我的朋友。','My friend.')],answer='B',quote='小说里的人物小陈是学生',expl='小陈是小说里的人物。',exple='The passage explicitly identifies Xiaochen as a character in the novel.',intro='小王是小说里的人物。',introen='Xiaowang is a character in the novel.',meaning='小说里的人。',explain='人物 here means a character represented in a novel. Use 小说里的人物 to make the novel context explicit.',note='The noun itself does not mark singular or plural. This objective excludes real-world important figures, actors and written Chinese characters.',sp_s='你在读小说。小说里的小李很勇敢。朋友想知道小李是谁。',sp_e='You are reading a novel. Xiaoli in that novel is brave. Your friend wants to know who Xiaoli is.',goal='介绍小李和小说。',goale='Identify Xiaoli as a character in the novel and describe her.',open='请先说小李是谁。',opene='Start by telling your friend who Xiaoli is.',sp='小李是小说里的人物。她很勇敢。',spen='Xiaoli is a character in the novel. She is brave.',mist='小李是小说的人物里。',corr='小李是小说里的人物。',task='你读的小说里有小林。小林很认真，也喜欢帮助朋友。写出你喜欢的小说里的人物，也写出原因。',taske='Xiaolin is in the novel you are reading. Xiaolin is conscientious and likes helping friends. Identify a character you like in this novel and explain why.',ref='我喜欢小说里的人物小林，因为她喜欢帮助朋友。',con='小说里的人物',reason='The reason names a character trait or action that explains the preference.')]
words('''才|cai2|only then
每天|mei3 tian1|every day
很早|hen3 zao3|very early
回家|hui2 jia1|return home
就|jiu4|then
几点|ji3 dian3|what time
哪里|na3 li3|where
这段|zhe4 duan4|this (passage counter)
的信息|de5 xin4 xi1|information (modified by preceding phrase)
信息|xin4 xi1|information
再读|zai4 du2|read again
很|hen3|very
段|duan4|passage (counter)
听|ting1|listen to
''')
words('''人|ren2|person
说话|shuo1 hua4|speak
回|hui2|return
哪|na3|which
个|ge5|general counter
几|ji3|how many
件|jian4|matter counter
对|dui4|correct
才|cai2|only then
''')
results=[]
for row,d in zip(P['items'],DATA):
 eid=row['entry_id']; target=d['target']; text=d['passage']
 q=dict(id='q1',prompt=bi(d['q'],d['qe']),options=[dict(id=x,text=bi(*o)) for x,o in zip('ABC',d['opts'])],answer=d.get('answer','A'),explanation=bi(d['expl'],d['exple']),evidence_quote=d['quote'],target_dependent=True)
 # Evidence offsets and audio estimates are generated mechanically by assemble.
 receptive=dict(scenario=bi('学校和朋友的事情。' if eid!='e000605' else '读读小说的介绍。','A short account involving school and friends.' if eid!='e000605' else 'A reader introduces a novel.'),questions=[q],pinyin=py(text,eid),translation_en=d['trans'])
 common_grammar=['g-svo','g-shi','g-you','g-possessive-de','g-time-before-verb','g-negation-bu','g-negation-mei','g-question-word','g-reason-yinwei','g-modal-hui','g-location-zai']
 sem={}
 for k in ['listening','reading']:
  payload=copy.deepcopy(receptive)
  if k=='listening':payload.update(speakers=[dict(id='narrator',role='Narrator')],delivery_notes='One narrator; natural phrase pauses; no emphasis revealing the answer.',turns=[dict(speaker='narrator',text=text)],pronunciation_notes=['Standard Mandarin; preserve lexical tones with normal connected-speech sandhi.'])
  sem[k]=dict(text=text,instructions=P['receptive_directions'][k],payload=payload,grammar_prerequisites=common_grammar)
 sem['speaking']=dict(text=d['sp'],instructions=bi('先说，再看例句。','Speak first; view the example only after submitting.'),payload=dict(scenario=bi(d['sp_s'],d['sp_e']),goal=bi(d['goal'],d['goale']),opening=bi(d['open'],d['opene']),example_response=dict(zh=d['sp'],en=d['spen'],pinyin=py(d['sp'],eid)),reference_visibility='post_submission_only',common_mistakes=[dict(mistake=d['mist'],correction=d['corr'])],completion_protocol='rehearsal_only'),grammar_prerequisites=common_grammar)
 sem['writing']=dict(text=d['ref'],instructions=bi('写出你的回答，也写出原因。','Write your response and include a reason.'),payload=dict(task=bi(d['task'],d['taske']),target_construction=d['con'],expectations=bi('写出事情和原因。','Use the target construction and give a specific reason relevant to the situation.'),content_guidance={'0':'Missing reason, off task, or no relevant content.','1':'Relevant main statement with a thin or vague reason.','2':'Relevant main statement and a specific reason that explains it.'},usage_guidance={'0':'Target construction absent or meaning not recoverable.','1':'Target construction recognizable but has an order or form error.','2':'Target construction used accurately in the selected meaning and pattern.'},reference_response=d['ref'],reference_explanation=d['reason'],acceptable_variation=['Other specific reasons fitting the situation are acceptable; wording need not match the hidden reference.'],common_failures=['Omitting the reason earns content 0. A vague reason earns content 1.','Changing the target meaning or selected pattern reduces usage credit.'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'),grammar_prerequisites=common_grammar)
 sem['introduction']=dict(text=d['intro'],instructions=bi('读例句，学意思。','Read the example and learn the meaning.'),payload=dict(explanation_en=d['explain'],meaning_zh=d['meaning'],example=dict(zh=d['intro'],en=d['introen'],pinyin=py(d['intro'],eid)),usage_notes=[d['note']],pronunciation_notes=['Frozen lexical reading: '+row['objective']['pronunciation']['pinyin_numbered']+'. Use normal connected-speech tone changes when speaking.']),grammar_prerequisites=common_grammar)
 for item in sem.values():
  item['segments']=seg(item['text'],eid)
  item['field_segments']=[dict(path=path,segments=seg(value,eid)) for path,value in starter.field_coverage.discover_fields(item)]
 bundle=starter.assemble(row['objective'],row['job'],sem)
 errors=starter.validate_bundle(bundle)
 assert not errors,errors
 output=ROOT/row['semantic_output'];output.write_text(json.dumps(sem,ensure_ascii=False,indent=2)+'\n')
 results.append(dict(entry_id=eid,path=str(output.relative_to(ROOT)),sha256=hashlib.sha256(output.read_bytes()).hexdigest(),asset_count=len(bundle['assets']),mechanical_errors=errors,han_characters=sum('\u3400'<=c<='\u9fff' for c in text)))
 print(json.dumps(results[-1]),flush=True)
hand=dict(worker_identity=P['worker_identity'],release_commit=P['release_commit'],requested_model=P['requested_model'],actual_model=None,reasoning_effort='medium',semantic_sources=results,checks=dict(assemble='passed for all 5 objectives; 25 records',validate_bundle='zero errors for all five in-memory bundles',field_coverage='zero errors via validate_bundle',source_preservation='semantic files are original proposed semantic sources; no assembled bundles written'),initial_unpublished_errors=['First builder run stopped before semantic output because 人 and 说话 in the introduction meaning lacked authored annotations. Added explicit contextual readings/glosses and reran successfully.'],editorial_self_checks=['Removed later singing/dancing restatements from e000604 passage so the comprehension answer relies on the target construction.','Corrected writing instruction wording so Chinese and English both allow a response with a reason without a conflicting sentence count.'],flags=[dict(scope='all 25 records',severity='review_required',evidence='Author content and contextual scaffolds require independent review; audio not produced; model/human review pending.',next_action='Coordinator to assemble and independently audit before acceptance.')],annotation_uncertainties=[],limitations=['No independent self-approval.','No whole-entry inventory review.','No audio produced.'])
(BASE/'handoffs').mkdir(exist_ok=True);(ROOT/P['handoff_path']).write_text(json.dumps(hand,ensure_ascii=False,indent=2)+'\n')
