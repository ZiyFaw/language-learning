import json, sys, copy, hashlib, datetime
from pathlib import Path
ROOT=Path.cwd()
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'
P=json.loads((BASE/'packets/AUTH-606-610-v2.json').read_text())
OUT=ROOT/P['owned_path']
START='2026-11-06T07:27:17Z'
D={}
def words(s):
    for line in s.strip().splitlines():
        w,p,g=line.split('|');D[w]=(p,g)
words('''我|wo3|I
你|ni3|you
他|ta1|he
她|ta1|she
我们|wo3 men5|we
大家|da4 jia1|everyone
小林|Xiao3 Lin2|Xiaolin (name)
小王|Xiao3 Wang2|Xiaowang (name)
小李|Xiao3 Li3|Xiaoli (name)
老师|lao3 shi1|teacher
朋友|peng2 you5|friend
姐姐|jie3 jie5|older sister
同学|tong2 xue2|classmate
孩子|hai2 zi5|child
人|ren2|person
成年|cheng2 nian2|adult; of adult age
男士|nan2 shi4|man (polite descriptive noun)
女士|nu:3 shi4|lady; woman (polite noun)
女性|nu:3 xing4|woman (neutral descriptive noun)
别人|bie2 ren5|other people relative to the focal person or group
后来|hou4 lai2|afterwards in this past account
意见|yi4 jian4|opinion; view about the stated topic
共|gong4|in total across the relevant set
是|shi4|is; are
有|you3|there is; there are (existence)
没有|mei2 you3|does not have (the requested book)
不|bu4|not
的|de5|links a modifier or possessor to the following noun
在|zai4|at; in (location)
里|li3|inside
上|shang4|on
和|he2|and
也|ye3|also
很|hen3|very
都|dou1|all
只|zhi3|only
先|xian1|first
再|zai4|then (after the preceding step)
因为|yin1 wei4|because
所以|suo3 yi3|so; therefore
但是|dan4 shi4|but
想|xiang3|want to
要|yao4|want (the book one wants)
能|neng2|be able to (in the situation)
可以|ke3 yi3|may; can
用|yong4|use
说|shuo1|say; tell
说说|shuo1 shuo5|say a little about
写|xie3|write
写出|xie3 chu1|write down explicitly
读|du2|read
听|ting1|listen to
听听|ting1 ting5|hear or consider briefly (softened by repetition)
看|kan4|look at; view
看见|kan4 jian4|see
回答|hui2 da2|answer
这个|zhe4 ge5|this
这|zhe4|this
那个|na4 ge5|that
什么|shen2 me5|what
谁|shei2|who
哪|na3|which
几|ji3|how many
多少|duo1 shao5|how many; how much
一|yi1|one
两|liang3|two (before a classifier)
三|san1|three
四|si4|four
五|wu3|five
六|liu4|six
七|qi1|seven
十|shi2|ten
二十|er4 shi2|twenty
三十|san1 shi2|thirty
位|wei4|polite classifier for a person
个|ge5|general classifier
本|ben3|classifier for books
张|zhang1|classifier for flat objects
把|ba3|classifier for handled objects such as chairs
盒|he2|box (container measure)
瓶|ping2|bottle (container measure)
句|ju4|classifier for sentences
件|jian4|classifier for matters
今天|jin1 tian1|today
昨天|zuo2 tian1|yesterday
明天|ming2 tian1|tomorrow
上午|shang4 wu3|morning
下午|xia4 wu3|afternoon
晚上|wan3 shang5|evening
现在|xian4 zai4|now
星期六|xing1 qi1 liu4|Saturday
星期天|xing1 qi1 tian1|Sunday
时间|shi2 jian1|time
地点|di4 dian3|place
学校|xue2 xiao4|school
教室|jiao4 shi4|classroom
书店|shu1 dian4|bookshop
医院|yi1 yuan4|hospital
车站|che1 zhan4|station
公园|gong1 yuan2|park
饭店|fan4 dian4|restaurant
家|jia1|home
门口|men2 kou3|entrance
路|lu4|road; way
书|shu1|book
票|piao4|ticket
水|shui3|water
面包|mian4 bao1|bread
椅子|yi3 zi5|chair
桌子|zhuo1 zi5|table
照片|zhao4 pian4|photograph
手机|shou3 ji1|mobile phone
衣服|yi1 fu5|clothes
白色|bai2 se4|white
蓝色|lan2 se4|blue
穿|chuan1|wear (clothes)
拿|na2|hold; take
名字|ming2 zi5|name
年龄|nian2 ling2|age
工作|gong1 zuo4|work; job
医生|yi1 sheng1|doctor
护士|hu4 shi5|nurse
司机|si1 ji1|driver
学习|xue2 xi2|study
帮助|bang1 zhu4|help
照顾|zhao4 gu4|take care of
认识|ren4 shi5|know; be acquainted with
等|deng3|wait for
休息|xiu1 xi5|rest
吃饭|chi1 fan4|eat a meal
吃|chi1|eat
喝|he1|drink
去|qu4|go
找|zhao3|look for
回家|hui2 jia1|return home
住|zhu4|live; stay
近|jin4|near
远|yuan3|far
忙|mang2|busy
累|lei4|tired
重要|zhong4 yao4|important
清楚|qing1 chu5|clear
一起|yi4 qi3|together
各|ge4|each; individually
总数|zong3 shu4|combined total
加起来|jia1 qi3 lai2|added together
数量|shu4 liang4|quantity
表示|biao3 shi4|express; indicate
事情|shi4 qing5|matter; event
发生|fa1 sheng1|happen
过去|guo4 qu4|the past
以后|yi3 hou4|after (the preceding reference point)
对|dui4|toward; regarding
看法|kan4 fa3|view; opinion
原因|yuan2 yin1|reason
例句|li4 ju4|example sentence
意思|yi4 si5|meaning
录音|lu4 yin1|recording
问题|wen4 ti2|question
短文|duan3 wen2|short passage
提交|ti2 jiao1|submit
答案|da2 an4|answer
之后|zhi1 hou4|after
活动|huo2 dong4|activity
安排|an1 pai2|arrange; arrangement
讨论|tao3 lun4|discuss
旅游|lu:3 you2|travel for leisure
决定|jue2 ding4|decide
了解|liao3 jie3|understand; learn about
需要|xu1 yao4|need
买|mai3|buy
买了|mai3 le5|bought (completed purchase)
去了|qu4 le5|went to (completed event)
到了|dao4 le5|arrived at (completed event)
看了|kan4 le5|looked at (completed event)
找到了|zhao3 dao4 le5|found (completed result)
回来了|hui2 lai2 le5|came back (completed return)
没|mei2|did not (negation of occurrence)
下雨|xia4 yu3|rain
太|tai4|too; excessively
贵|gui4|expensive
便宜|pian2 yi5|inexpensive
每|mei3|each
一次|yi1 ci4|one time
已经|yi3 jing1|already
还|hai2|still
带|dai4|bring
借|jie4|borrow
还书|huan2 shu1|return books
回来|hui2 lai2|come back
介绍|jie4 shao4|introduce
描述|miao2 shu4|describe
比较|bi3 jiao4|compare
顺序|shun4 xu4|sequence
合计|he2 ji4|sum up; total
给|gei3|to; for (recipient)
其他|qi2 ta1|other
自己|zi4 ji3|oneself
之外|zhi1 wai4|outside; other than
而|er2|and (linking contrasted descriptions)
不是|bu4 shi4|is not
正在|zheng4 zai4|currently (action in progress)
儿子|er2 zi5|son
大人|da4 ren2|adult
学生|xue2 sheng5|student
计划|ji4 hua4|plan
理由|li3 you2|reason; justification
说明|shuo1 ming2|explain
完整|wan2 zheng3|complete
句子|ju4 zi5|sentence
正确|zheng4 que4|correct
使用|shi3 yong4|use
数字|shu4 zi4|number
放在|fang4 zai4|place in a specified position
前面|qian2 mian4|in front
动词|dong4 ci2|verb
后面|hou4 mian4|after; behind
主语|zhu3 yu3|subject
另一|ling4 yi1|another
名|ming2|classifier for people
成年人|cheng2 nian2 ren2|adult person
女性成年人|nu:3 xing4 cheng2 nian2 ren2|adult female person''')
def seg(s,eid):
    target=TARGETS[eid];out=[];i=0
    while i<len(s):
        if s[i].isspace():i+=1;continue
        if not ('\u3400'<=s[i]<='\u9fff'):
            out.append(dict(surface=s[i],entry_id=None,gloss=None,pinyin=None));i+=1;continue
        # Exact target is deliberately split from support chunks even inside a phrase.
        candidates=[w for w in D if s.startswith(w,i) and (target not in w or w==target)]
        if not candidates:raise ValueError(f'{eid}: missing authored scaffold at {s[i:]} in {s}')
        w=max(candidates,key=len);p,g=D[w]
        out.append(dict(surface=w,entry_id=eid if w==target else None,gloss=g,pinyin=p));i+=len(w)
    return out
def bi(z,e):return dict(zh=z,en=e)
def py(z,eid):return ' '.join(x['pinyin'] or x['surface'] for x in seg(z,eid))
TARGETS={row['entry_id']:t for row,t in zip(P['items'],['共','别人','后来','女性','意见'])}
DATA=[]
DATA.append(dict(
 passage='今天我们三位同学去书店。我们共买了六本书，放在教室的桌子上。老师下午来教室看书。我们先回家吃饭，再带老师去看，老师现在还不知道书在哪里。',
 trans='Today three of us classmates went to the bookshop. We bought six books in total and put them on the classroom table. The teacher is coming to the classroom to see the books this afternoon. We will first go home to eat, then take the teacher to see them. The teacher does not yet know where the books are.',
 scenario=('同学买书。','Classmates buy books.'),
 q=('六本书是指什么？','What does six books refer to?'),
 opts=[('每位同学买的数量。','The number each classmate bought.'),('三位同学买书的总数。','The combined number the three classmates bought.'),('老师买书的数量。','The number the teacher bought.')],answer='B',quote='我们共买了六本书',
 expl=('共表示三位同学买书的总数。','共 marks the combined total for the three classmates, rather than a quantity per person.'),
 intro=('两位老师共买了三张票。','Two teachers bought three tickets in total.'),meaning='表示加起来的总数。',
 explain='共 introduces a summed total. In this objective it comes before a quantity-taking verb, followed by a number, classifier and noun. The quantity is shared across the set established in context.',
 note='This is a concise, somewhat formal way to report a total. Keep 共 before the verb; this objective does not teach 一共 or the shared/common meanings.',
 ss=('你和姐姐买椅子。你买两把，姐姐买三把。','You and your older sister buy chairs. You buy two; she buys three.'),
 goal=('用共说出你和姐姐买椅子的总数。','Use 共 to report how many chairs you and your sister bought in total.'),
 opening=('先说你和姐姐，再说买椅子的总数。','Start with you and your sister, then report the combined chair purchase.'),
 sp=('我和姐姐共买了五把椅子。','My older sister and I bought five chairs in total.'),mist='我和姐姐买了共五把椅子。',corr='我和姐姐共买了五把椅子。',
 task=('你和朋友为学校活动买面包。你买两盒，朋友买两盒。用共写出买面包的总数，也写出买面包的原因。','You and a friend buy bread for a school activity: two boxes each. Use 共 before the verb to state the combined quantity, and explain why you bought bread.'),
 ref='我和朋友共买了四盒面包，因为同学需要吃饭。',con='Subject + total adverb + verb + number + classifier + noun',reason='The writer reports the combined bread purchase and explains that the classmates need food.'))
DATA.append(dict(
 passage='小林在医院工作。他每天照顾别人，不只照顾自己。他上午很忙，下午有时间休息。今天朋友来找他，想听他说说医院的工作，也想知道他每天做什么。',
 trans='Xiaolin works at a hospital. Every day he takes care of other people, not only himself. He is busy in the morning and has time to rest in the afternoon. Today a friend comes to see him, wanting to hear about his hospital work and find out what he does every day.',
 scenario=('小林的医院工作。',"Xiaolin's work at a hospital."),
 q=('小林每天照顾谁？','Whom does Xiaolin take care of every day?'),opts=[('自己之外的其他人。','Other people besides himself.'),('只照顾自己。','Only himself.'),('只照顾来找他的朋友。','Only the friend visiting him.')],answer='A',quote='他每天照顾别人',
 expl=('别人指小林自己之外的其他人。','别人 refers to other people relative to Xiaolin, the focal person.'),
 intro=('车站有很多人，我帮助别人找路。','There are many people at the station; I help other people find their way.'),meaning='自己之外的其他人。',
 explain='别人 refers to people other than the person or group made central by the context. Here it is the person object directly after an interpersonal verb, and the examples concern other people collectively.',
 note='The word does not itself mark singular or plural. This objective uses collective references and excludes subject and possessive constructions.',
 ss=('你在学校学习。很多同学需要帮助。你想帮助他们。','You study at school. Many classmates need help, and you want to help them.'),
 goal=('用别人说出你想帮助谁。','Use 别人 as the object to say whom you want to help.'),
 opening=('先说你想做什么。','Start by saying what you want to do.'),sp=('我想帮助别人。','I want to help other people.'),mist='我想别人帮助。',corr='我想帮助别人。',
 task=('你在公园看见很多人找路。用别人写出你想帮助谁，也写出你能帮助他们的原因。','In a park you see many people trying to find their way. Use 别人 as the object to say whom you want to help, and explain why you can help them.'),
 ref='我想帮助别人，因为我很了解这个公园。',con='Subject + interpersonal verb + other-people object',reason='Knowledge of the park explains why the writer can help the other people.'))
DATA.append(dict(
 passage='昨天我去书店找书，但是书店没有我要的书。后来我去了学校，找到了那本书。我下午在教室看书，晚上带书回家。今天朋友想借这本书，我说可以。',
 trans='Yesterday I went to the bookshop to look for a book, but it did not have the book I wanted. Afterwards I went to school and found that book. I read in the classroom in the afternoon and took the book home in the evening. Today a friend wants to borrow this book, and I say yes.',
 scenario=('昨天找书的事情。',"Yesterday's search for a book."),
 q=('我去书店以后去了哪里？','Where did I go after going to the bookshop?'),opts=[('医院。','The hospital.'),('公园。','The park.'),('学校。','School.')],answer='C',quote='后来我去了学校',expl=('后来引出我去学校这件事。','后来 advances the past account to the subsequent visit to school.'),
 intro=('昨天我先吃饭，后来我去公园。','Yesterday I ate first; afterwards I went to the park.'),meaning='过去一件事情发生以后。',
 explain='后来 moves a past narrative forward to an event that happened afterwards. Supply the earlier past event, then put 后来 before the subject of the later clause.',note='No particular elapsed duration is specified. This objective does not teach 后来 as an unrestricted future later or as a modifier meaning newly arrived.',
 ss=('昨天你去医院看朋友，再回家休息。','Yesterday you went to the hospital to visit a friend, then went home to rest.'),
 goal=('用后来介绍昨天两件事情的顺序。','Use 后来 before the later clause subject to describe the order of yesterday’s two events.'),
 opening=('先说去医院，再说回家。','Start with the hospital visit, then tell about going home.'),
 sp=('昨天我去医院看朋友，后来我回家休息。','Yesterday I went to the hospital to visit a friend; afterwards I went home to rest.'),
 mist='明天我去医院，后来我回家。',corr='昨天我去医院，后来我回家。',
 task=('昨天你先去饭店，但是饭店的面包太贵。你再去书店门口买面包。用后来写出这两件事情，也写出换地点的原因。','Yesterday you first went to a restaurant, but its bread was too expensive. You then went to buy bread at the bookshop entrance. Use 后来 before the later subject to recount both events and explain why you changed places.'),
 ref='昨天我先去饭店，后来我去书店门口买面包，因为饭店的面包太贵。',con='Earlier past event + afterwards + subject + later event',reason='The bread price at the first place explains the later change of location.'))
DATA.append(dict(
 passage='今天车站门口有一位女性，三十岁，穿白色衣服，拿一本书。旁边还有一位男士，拿三张票。我在门口等朋友，朋友还没有来。我先看手机，再去买水。',
 trans='Today at the station entrance there is a woman, thirty years old, wearing white clothes and holding a book. Beside her is also a man holding three tickets. I am at the entrance waiting for a friend, who has not arrived yet. I look at my phone first, then go to buy water.',
 scenario=('车站门口的人。','People at the station entrance.'),
 q=('拿书的人是谁？','Who is the person holding a book?'),opts=[('一位男士。','A man.'),('一位女性。','A woman.'),('一个孩子。','A child.')],answer='B',quote='有一位女性，三十岁，穿白色衣服，拿一本书',
 expl=('一位女性拿一本书。','The person described as 一位女性 is holding a book.'),
 intro=('照片里有一位女性，是医生。','There is a woman in the photograph; she is a doctor.'),meaning='成年女子。',
 explain='女性 here is a noun referring to a woman in a neutral, relatively formal description. 一位女性 is a noun phrase for one woman: 一 is one and 位 is a polite person classifier.',
 note='These examples are restricted to adult women; the broader word is not being defined as excluding girls. The phrase describes a person and is not a direct form of address.',
 ss=('学校门口有一个人，四十岁，穿蓝色衣服，是女士。朋友想知道那个人是谁。','At the school entrance is a forty-year-old woman wearing blue. Your friend wants to know who that person is.'),
 goal=('用一位女性描述学校门口的人。','Use 一位女性 to describe the person at the school entrance.'),
 opening=('先说学校门口有什么人，再说衣服。','Start by saying who is at the school entrance, then describe the clothing.'),
 sp=('学校门口有一位女性，穿蓝色衣服。','There is a woman at the school entrance wearing blue clothes.'),mist='学校门口有一女性。',corr='学校门口有一位女性。',
 task=('你在医院找护士。门口有一个人，二十岁，是女士。用一位女性描述那个人，也写出你想找护士的原因。','You are looking for a nurse at a hospital. At the entrance is a twenty-year-old woman. Use 一位女性 to describe that person, and explain why you want to find a nurse.'),
 ref='门口有一位女性。我想找护士，因为我不知道医生在哪里。',con='One + polite person classifier + woman noun',reason='The need to locate the doctor explains the search for a nurse; the described woman is not assumed to be a nurse.'))
DATA.append(dict(
 passage='我们明天想去饭店吃饭，还没有决定时间。小王住得近，也了解这家饭店。我们想听听小王的意见，再安排时间。今天他很忙，我们晚上去找他，带两瓶水。',
 trans='We want to eat at a restaurant tomorrow and have not decided the time yet. Xiaowang lives nearby and knows this restaurant. We want to hear Xiaowang’s opinion, then arrange a time. He is busy today; we will go to see him this evening and bring two bottles of water.',
 scenario=('安排去饭店的时间。','Arranging a time to go to a restaurant.'),
 q=('我们想听小王说什么？','What do we want to hear from Xiaowang?'),opts=[('他对吃饭时间的看法。','His view on the meal time.'),('他朋友的名字。',"His friend's name."),('他买水的数量。','How much water he bought.')],answer='A',quote='我们想听听小王的意见',expl=('意见是小王对吃饭时间的看法。','意见 is Xiaowang’s view on the meal time, the decision under discussion.'),
 intro=('学校要安排活动。我们先听听老师的意见。','The school needs to arrange an activity. We will first hear the teacher’s opinion.'),meaning='一个人对事情的看法。',
 explain='意见 here means a person’s view on a topic. 听听 + person + 的意见 suggests hearing or considering that person’s view. 的 links the person to the opinion; repeated 听听 softens the suggestion.',
 note='Make the decision topic clear. An opinion need not be a complaint. Dissatisfaction constructions and other source meanings are outside this objective.',
 ss=('你想买一张桌子放在家里。姐姐也住在这里。你想先知道姐姐的看法。','You want to buy a table for your home. Your older sister lives there too. You want to hear her view first.'),
 goal=('用听听和意见说出你想听谁的看法。','Use 听听 + person + 的意见 to say whose view you want to hear about the table purchase.'),
 opening=('先说你想买桌子，再说想听谁的看法。','Start by saying you want to buy a table, then say whose view you want to hear.'),
 sp=('我想买桌子，先听听姐姐的意见。','I want to buy a table; I will first hear my older sister’s opinion.'),mist='先听听姐姐意见。',corr='先听听姐姐的意见。',
 task=('你想决定星期六去哪里旅游。朋友了解很多地方。用听听和意见写出你想听谁的看法，也写出原因。','You want to decide where to travel on Saturday. Your friend knows many places. Use 听听 + person + 的意见 to say whose view you want to hear, and give a reason.'),
 ref='我想决定星期六去哪里旅游，先听听朋友的意见，因为朋友了解很多地方。',con='Hear-consider reduplicated verb + person + possessive linker + opinion noun',reason='The friend’s knowledge of places explains why that person’s view is useful for the travel decision.'))
words('''每天|mei3 tian1|every day
哪里|na3 li3|where
这里|zhe4 li3|here
来|lai2|come
旁边|pang2 bian1|beside; next to
住得近|zhu4 de5 jin4|live nearby (degree complement)
这家|zhe4 jia1|this establishment (business classifier)
很多|hen3 duo1|many
地方|di4 fang5|place
为|wei4|for (purpose or beneficiary)
换|huan4|change; switch
女子|nu:3 zi3|woman
他们|ta1 men5|they; them
指|zhi3|refer to
两件|liang3 jian4|two matters or events (counted with 件)
再说|zai4 shuo1|then say
找路|zhao3 lu4|find one's way
引出|yin3 chu1|introduce (a following event)
事|shi4|event; matter
做|zuo4|do
说出|shuo1 chu1|state explicitly
岁|sui4|years old
知道|zhi1 dao4|know (a fact)
那|na4|that
词|ci2|word
有时间|you3 shi2 jian1|have time available
没有来|mei2 you3 lai2|has not arrived
没有决定|mei2 you3 jue2 ding4|have not decided
要安排|yao4 an1 pai2|need to arrange''')
results=[]
for row,d in zip(P['items'],DATA):
    eid=row['entry_id'];text=d['passage']
    q=dict(id='q1',prompt=bi(*d['q']),options=[dict(id=c,text=bi(*o)) for c,o in zip('ABC',d['opts'])],answer=d['answer'],explanation=bi(*d['expl']),evidence_quote=d['quote'],target_dependent=True)
    receptive=dict(scenario=bi(*d['scenario']),questions=[q],pinyin=py(text,eid),translation_en=d['trans'])
    grammar=['g-svo','g-time-before-verb','g-negation-bu','g-negation-mei','g-shi','g-you','g-possessive-de','g-question-word','g-reason-yinwei','g-aspect-le','g-location-zai']
    sem={}
    for kind in ['listening','reading']:
        payload=copy.deepcopy(receptive)
        if kind=='listening':
            payload.update(speakers=[dict(id='narrator',role='Narrator')],delivery_notes='One narrator. Natural phrase pauses; no answer-revealing emphasis.',turns=[dict(speaker='narrator',text=text)],pronunciation_notes=['Standard Mandarin with natural connected-speech sandhi; lexical numbered readings are retained in the scaffolds.'])
        sem[kind]=dict(text=text,instructions=P['receptive_directions'][kind],payload=payload,grammar_prerequisites=grammar)
    sem['introduction']=dict(text=d['intro'][0],instructions=bi('读例句，了解意思。','Read the example and learn the meaning.'),payload=dict(explanation_en=d['explain'],meaning_zh=d['meaning'],example=dict(zh=d['intro'][0],en=d['intro'][1],pinyin=py(d['intro'][0],eid)),usage_notes=[d['note']],pronunciation_notes=['Frozen lexical reading: '+row['objective']['pronunciation']['pinyin_numbered']+'. Numbered pinyin records lexical tones; ordinary connected-speech sandhi applies.']),grammar_prerequisites=grammar)
    sem['speaking']=dict(text=d['sp'][0],instructions=bi('先说出答案，提交之后再看例句。','Speak first; view the example after submitting.'),payload=dict(scenario=bi(*d['ss']),goal=bi(*d['goal']),opening=bi(*d['opening']),example_response=dict(zh=d['sp'][0],en=d['sp'][1],pinyin=py(d['sp'][0],eid)),reference_visibility='post_submission_only',common_mistakes=[dict(mistake=d['mist'],correction=d['corr'])],completion_protocol='rehearsal_only'),grammar_prerequisites=grammar)
    sem['writing']=dict(text=d['ref'],instructions=bi('写出答案，也写出原因。','Write your response and include a reason.'),payload=dict(task=bi(*d['task']),target_construction=d['con'],expectations=bi('正确使用这个词，也写出清楚的原因。','Use the target word accurately and state a clear, relevant reason.'),content_guidance={'0':'Missing required reason, off task, or no relevant content.','1':'Relevant main statement with a stated but thin or vague reason.','2':'Relevant main statement with a specific reason that explains it.'},usage_guidance={'0':'Selected target construction absent or meaning unrecoverable.','1':'Target construction recognizable but with a word-order or form error.','2':'Target used accurately in the selected meaning and construction.'},reference_response=d['ref'],reference_explanation=d['reason'],acceptable_variation=['Other specific reasons fitting the prompt are acceptable; exact wording need not match the hidden reference.'],common_failures=['Omitting the required reason earns content 0; a thin reason earns content 1.','A different target meaning or construction reduces usage credit.'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'),grammar_prerequisites=grammar)
    for item in sem.values():
        item['segments']=seg(item['text'],eid)
        item['field_segments']=[dict(path=path,segments=seg(value,eid)) for path,value in starter.field_coverage.discover_fields(item)]
    bundle=starter.assemble(row['objective'],row['job'],sem)
    errors=starter.validate_bundle(bundle)
    assert not errors,errors
    output=ROOT/row['semantic_output']
    output.write_text(json.dumps(sem,ensure_ascii=False,indent=2)+'\n')
    result=dict(entry_id=eid,path=str(output.relative_to(ROOT)),sha256=hashlib.sha256(output.read_bytes()).hexdigest(),validated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),asset_count=len(bundle['assets']),mechanical_errors=errors,han_characters=sum('\u3400'<=c<='\u9fff' for c in text))
    results.append(result);print(json.dumps(result),flush=True)
handoff=dict(worker_identity=P['worker_identity'],release_commit=P['release_commit'],profile=P['profile'],template_id=P['template_id'],requested_model=P['requested_model'],actual_model=None,reasoning_effort='medium',first_recorded_work_at=START,timing_basis='First observed shell UTC timestamp while reading packet and interface; earlier startup duration was not measured.',completed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),semantic_sources=results,builder=dict(path=str(Path(__file__).relative_to(ROOT)),sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),checks=dict(assemble='passed all five objectives, 25 records',validate_bundle='zero errors all five bundles in memory',field_coverage='passed all discovered Chinese fields via released validator',objective_changes='none',writes='owned author directory and designated handoff only'),annotation_method='Explicit author-chosen word/chunk readings and contextual English glosses; deterministic expansion only. Exact frozen target receives entry mapping.',semantic_self_checks=['Independent introduction, speaking and writing situations; only listening and reading share source and family.','Meaning definitions identify the selected sense rather than a generic category.','Receptive canonical text, passage, question and options match across modalities.','No progressive 在, future 会, or request/invite 请 appears; 和 is used as and throughout.','Scenario and speaking-goal labels checked against actual tasks.'],flags=[],annotation_uncertainties=[],status='Draft authored sources; independent review pending, no self-approval.',limitations=['No recorded audio.','Whole-entry senses remain unresolved.','Mechanical validation does not establish linguistic or publication approval.'])
(ROOT/P['handoff_path']).write_text(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n')
