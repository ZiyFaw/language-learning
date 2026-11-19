from build import *
vocab('''提高|ti2 gao1|improve Chinese proficiency
水平|shui3 ping2|proficiency level
变|bian4|become
高|gao1|higher
听力|ting1 li4|listening comprehension
每天|mei3 tian1|every day
十|shi2|ten
分钟|fen1 zhong1|minute
日记|ri4 ji4|diary
上课|shang4 ke4|attend class
上个月|shang4 ge5 yue4|last month
从|cong2|from
买|mai3|buy
很多|hen3 duo1|many
本|ben3|volume (book measure)
还|hai2|still
没有|mei2 you3|have not; do not have
同样|tong2 yang4|same
读故事|du2 gu4 shi5|read stories
方法|fang1 fa3|method
口语|kou3 yu3|spoken language
保持|bao3 chi2|maintain
降低|jiang4 di1|lower
范围|fan4 wei2|scope of exam content
考试|kao3 shi4|exam
课|ke4|lesson
第一课|di4 yi1 ke4|Lesson One
第二课|di4 er4 ke4|Lesson Two
第三课|di4 san1 ke4|Lesson Three
第四课|di4 si4 ke4|Lesson Four
第五课|di4 wu3 ke4|Lesson Five
第六课|di4 liu4 ke4|Lesson Six
复习|fu4 xi2|review study material
日期|ri4 qi1|date
地点|di4 dian3|location
教室|jiao4 shi4|classroom
下午|xia4 wu3|afternoon
上午|shang4 wu3|morning
后天|hou4 tian1|day after tomorrow
容易|rong2 yi4|easy
难|nan2|difficult
选择|xuan3 ze2|choose
重点|zhong4 dian3|main focus
知道|zhi1 dao4|know
问|wen4|ask
笔记|bi3 ji4|notes
旧|jiu4|old
那|na4|that
车|che1|car
爸爸|ba4 ba5|father
妈妈|ma1 ma5|mother
姐姐|jie3 jie5|older sister
哥哥|ge1 ge5|older brother
门口|men2 kou3|entrance
门|men2|door
黑色|hei1 se4|black
白色|bai2 se4|white
四个|si4 ge5|four
座位|zuo4 wei4|seat
干净|gan1 jing4|clean
坏|huai4|broken
修|xiu1|repair
师傅|shi1 fu5|mechanic (respectful address here)
上班|shang4 ban1|go to work
下雨|xia4 yu3|rain
自行车|zi4 xing2 che1|bicycle
包|bao1|bag
旅游|lv3 you2|travel for leisure
出门|chu1 men2|go out
合用|he2 yong4|share the use of
例如|li4 ru2|for example (introducing a category instance)
水果|shui3 guo3|fruit
苹果|ping2 guo3|apple
香蕉|xiang1 jiao1|banana
蔬菜|shu1 cai4|vegetables
白菜|bai2 cai4|Chinese cabbage
饮料|yin3 liao4|drinks
茶|cha2|tea
食物|shi2 wu4|food
面包|mian4 bao1|bread
动物|dong4 wu4|animals
猫|mao1|cat
类别|lei4 bie2|category
具体|ju4 ti3|concrete
全部|quan2 bu4|all
一种|yi1 zhong3|one kind
这里|zhe4 li3|here
店|dian4|shop
卖|mai4|sell
早上|zao3 shang5|morning
晚上|wan3 shang5|evening
带|dai4|bring
便宜|pian2 yi5|inexpensive
贵|gui4|expensive
容易带|rong2 yi4 dai4|easy to carry
午饭|wu3 fan4|lunch
野餐|ye3 can1|picnic
运动|yun4 dong4|sports
游泳|you2 yong3|swimming
跑步|pao3 bu4|running
介绍|jie4 shao4|introduce
种类|zhong3 lei4|kind; category
其中|qi2 zhong1|among them
具体例子|ju4 ti3 li4 zi5|concrete example
包括|bao1 kuo4|include
点|dian3|o'clock
三点|san1 dian3|three o'clock
报告|bao4 gao4|report
选择的|xuan3 ze2 de5|chosen
为什么|wei4 shen2 me5|why
得|de5|complement marker
进步|jin4 bu4|make progress
变高|bian4 gao1|become higher
那本书|na4 ben3 shu1|that book
周五|zhou1 wu3|Friday
明白|ming2 bai5|understand
有关|you3 guan1|related
要求|yao1 qiu2|requirement
先|xian1|first
再|zai4|then
一|yi1|one
些|xie1|some
一些|yi1 xie1|some
散步|san4 bu4|take a walk
谈|tan2|discuss
谈话|tan2 hua4|conversation
录音练习|lu4 yin1 lian4 xi2|recorded-audio practice
保留|bao3 liu2|keep
''')
vocab('告诉|gao4 su5|tell')
vocab('''第一次|di4 yi1 ci4|for the first time
怎么样|zen3 me5 yang4|in what way
打电话|da3 dian4 hua4|make a phone call
供|gong1|for the use of
个人|ge4 ren2|individual
出行|chu1 xing2|travel; go out
汽车|qi4 che1|car
中|zhong1|within
家|jia1|classifier for a shop
店里|dian4 li3|inside the shop''')
DATA['e000656']=dict(intro='每天读故事提高我的汉语水平。',intro_en='Reading stories every day improves my Chinese proficiency.',intro_py='mei3 tian1 du2 gu4 shi5 ti2 gao1 wo3 de5 Han4 yu3 shui3 ping2.',definition='提高 here means to improve someone’s Chinese proficiency. Keep 汉语水平 as its explicit object, with a clear possessor.',meaning='让汉语水平变高。',notes=['A person or a learning activity can be the subject. This lesson does not cover repairing objects, numerical increases or other improvement domains.'],
 passage='小林的日记说：我想提高我的汉语水平。上个月我买很多书，现在每天上课十分钟。小陈也有同样的书，但是他很忙，今天没有上课。',pass_py='Xiao3 Lin2 de5 ri4 ji4 shuo1: wo3 xiang3 ti2 gao1 wo3 de5 Han4 yu3 shui3 ping2. shang4 ge5 yue4 wo3 mai3 hen3 duo1 shu1, xian4 zai4 mei3 tian1 shang4 ke4 shi2 fen1 zhong1. Xiao3 Chen2 ye3 you3 tong2 yang4 de5 shu1, dan4 shi4 ta1 hen3 mang2, jin1 tian1 mei2 you3 shang4 ke4.',pass_en='Xiao Lin’s diary says: I want to improve my Chinese proficiency. Last month I bought many books; now I attend class for ten minutes every day. Xiao Chen also has the same books, but he is busy and did not attend class today.',scene=('小林的学习日记。','Xiao Lin’s study diary.'),q=('小林想让汉语水平怎么样？','What does Xiao Lin want to happen to his Chinese proficiency?'),options=[('降低。','Become lower.'),('提高。','Improve.'),('保持同样的水平。','Stay at the same level.')],answer='B',explanation=('提高汉语水平表示让汉语水平变高。','提高汉语水平 means to bring Chinese proficiency to a better or higher level.'),evidence='我想提高我的汉语水平',
 sscene=('你第一次和中文老师谈话。','You are speaking with a Chinese tutor for the first time.'),sgoal=('用提高汉语水平说你的学习目标。','Use 提高汉语水平 to state your learning goal.'),opening=('对老师说你想做什么。','Tell the tutor what you want to do.'),sref='我想提高我的汉语水平。',sref_en='I want to improve my Chinese proficiency.',sref_py='wo3 xiang3 ti2 gao1 wo3 de5 Han4 yu3 shui3 ping2.',error='我想提高我汉语水平的。',correction='我想提高我的汉语水平。',error_note='Place possessive 的 between 我 and 汉语水平, not after the complete object.',
 task=('给朋友写建议，用提高汉语水平说明你为什么选录音练习，并写具体原因。','Write a recommendation to a friend. Use 提高汉语水平 to explain why you choose recorded-audio practice, and give a concrete reason.'),expect=('用提高汉语水平说录音练习的帮助，并说明你选这个方法的原因。','Use 提高汉语水平 to state the benefit of recorded-audio practice, and explain your reason for choosing this method.'),construction='[learning activity] + 提高 + [possessor] + 汉语水平',wref='我选录音练习，因为每天听中文可以提高我的汉语水平。',wref_en='I choose recorded-audio practice because listening to Chinese every day can improve my Chinese proficiency.',wref_py='wo3 xuan3 lu4 yin1 lian4 xi2, yin1 wei4 mei3 tian1 ting1 Zhong1 wen2 ke3 yi3 ti2 gao1 wo3 de5 Han4 yu3 shui3 ping2.',wexplain='The because-clause justifies choosing recorded-audio practice: daily Chinese listening can improve the writer’s Chinese proficiency. 提高 takes 我的汉语水平 as its object.',variations=['A different concrete benefit of the audio practice may justify the same choice; retain the explicit proficiency object.'],failures=['Do not replace the proficiency object with an arbitrary object such as a broken device.','A missing reason is content 0 independently of target usage.'],situations={'introduction':'Daily story reading improves narrator’s proficiency.','receptive':'Xiao Lin’s diary records a proficiency goal and short classes, contrasted with a busy friend.','speaking':'First meeting with a tutor: learner states a goal.','writing':'Recommendation of recorded-audio practice based on daily listening benefit.'},comparison='Story reading, a diary about classes, first-meeting goal negotiation, and an audio-method recommendation are distinct contexts and communicative acts. Writing does not retell the diary’s book purchase/class schedule; speaking supplies no diary facts. Shared proficiency improvement is the target action only. Listening and reading intentionally share.',dependency='Tests desired improvement versus decline or maintenance of the same proficiency. Surrounding book/class facts do not define the direction of the desired change.')
DATA['e000658']=dict(intro='口语考试的范围是第一课。',intro_en='The speaking exam covers Lesson One.',intro_py='kou3 yu3 kao3 shi4 de5 fan4 wei2 shi4 di4 yi1 ke4.',definition='范围 here names the study material an exam covers, rather than its date, location, score or difficulty.',meaning='考试包括的课的内容。',notes=['Use an explicit exam referent followed by 的范围是 and the specified lesson content. Other kinds of range and interval constructions are outside this objective.'],
 passage='老师今天说：汉语考试的范围是第三课。小李在教室写笔记，小王问考试的时间。老师说明天下午考试，今天大家可以在家里准备。',pass_py='lao3 shi1 jin1 tian1 shuo1: Han4 yu3 kao3 shi4 de5 fan4 wei2 shi4 di4 san1 ke4. Xiao3 Li3 zai4 jiao4 shi4 xie3 bi3 ji4, Xiao3 Wang2 wen4 kao3 shi4 de5 shi2 jian1. lao3 shi1 shuo1 ming2 tian1 xia4 wu3 kao3 shi4, jin1 tian1 da4 jia1 ke3 yi3 zai4 jia1 li3 zhun3 bei4.',pass_en='The teacher says today: the Chinese exam covers Lesson Three. Xiao Li takes notes in the classroom, and Xiao Wang asks about the exam time. The teacher says the exam is tomorrow afternoon; everyone can prepare at home today.',scene=('老师的考试通知。','A teacher’s exam announcement.'),q=('第三课说明考试的什么？','What does Lesson Three specify about the exam?'),options=[('日期。','Its date.'),('地点。','Its location.'),('内容。','Its covered content.')],answer='C',explanation=('范围是考试包括的内容。','范围 here is the content covered by the exam.'),evidence='汉语考试的范围是第三课',
 sscene=('你给没有上课的同学打电话，说明听力考试包括第五课。','You call a classmate who missed class to say that the listening exam covers Lesson Five.'),sgoal=('用范围说明听力考试包括第五课。','Use 范围 to state that the listening exam covers Lesson Five.'),opening=('先说听力考试的内容。','Begin by stating the material covered by the listening exam.'),sref='听力考试的范围是第五课。',sref_en='The listening exam covers Lesson Five.',sref_py='ting1 li4 kao3 shi4 de5 fan4 wei2 shi4 di4 wu3 ke4.',error='听力考试范围的是第五课。',correction='听力考试的范围是第五课。',error_note='Put 的 between the exam referent and 范围, not after 范围.',
 task=('给同学写复习建议，用范围说明中文考试包括第六课，并说明为什么先复习第六课。','Write a review suggestion to a classmate. Use 范围 to state that the Chinese exam covers Lesson Six, and explain why to review Lesson Six first.'),expect=('用考试的范围是第六课，并写先复习第六课的原因。','Use 考试的范围是第六课 and give a reason for reviewing Lesson Six first.'),construction='[exam] + 的 + 范围 + 是 + [lesson content]',wref='中文考试的范围是第六课。我建议先复习第六课，因为这课很难。',wref_en='The Chinese exam covers Lesson Six. I suggest reviewing Lesson Six first because this lesson is difficult.',wref_py='Zhong1 wen2 kao3 shi4 de5 fan4 wei2 shi4 di4 liu4 ke4. wo3 jian4 yi4 xian1 fu4 xi2 di4 liu4 ke4, yin1 wei4 zhe4 ke4 hen3 nan2.',wexplain='The exam’s content scope is Lesson Six. Difficulty is the reason for the recommendation to review that lesson first, not a claim about why the exam has that scope.',variations=['Other concrete reasons for reviewing Lesson Six first are acceptable.'],failures=['A date or venue after 范围是 fails the selected content-scope meaning.','Missing the reason for review earns content 0; correct scope usage can still earn usage 2.'],situations={'introduction':'Speaking exam covers Lesson One.','receptive':'Teacher announcement of Chinese exam covering Lesson Three and tomorrow’s time.','speaking':'Caller relays listening exam coverage to an absent classmate.','writing':'Review priority advice for difficult Lesson Six.'},comparison='The introduction illustrates scope; receptive material reports a classroom announcement and time question; speaking is an absent-classmate phone briefing; writing is study-priority advice justified by difficulty. Writing’s recommendation and reason are independent of receptive scheduling facts. Lesson numbers alone do not distinguish these: the distinct purposes and interactions do. Only listening and reading reuse a story.',dependency='Tests what 第三课 specifies: content coverage versus scheduling or venue. The noun 范围 provides that relationship; no second clause paraphrases coverage.')
DATA['e000659']=dict(intro='姐姐的车很干净。',intro_en='My older sister’s car is clean.',intro_py='jie3 jie5 de5 che1 hen3 gan1 jing4.',definition='车 with reading che1 here refers to an ordinary road car for personal passenger transport. Use an owner’s 的车 with a simple predicate.',meaning='供个人出行用的汽车。',notes=['The context establishes a personal passenger car. This objective does not teach every vehicle, the surname reading, the chess reading, classifiers or driving constructions.'],
 passage='爸爸的车在门口，是黑色的，有四个座位。今天爸爸在家里准备午饭，妈妈在公园散步。我和姐姐在房间看书，下午我们都想出门。',pass_py='ba4 ba5 de5 che1 zai4 men2 kou3, shi4 hei1 se4 de5, you3 si4 ge5 zuo4 wei4. jin1 tian1 ba4 ba5 zai4 jia1 li3 zhun3 bei4 wu3 fan4, ma1 ma5 zai4 gong1 yuan2 san4 bu4. wo3 he2 jie3 jie5 zai4 fang2 jian1 kan4 shu1, xia4 wu3 wo3 men5 dou1 xiang3 chu1 men2.',pass_en='Dad’s car is at the entrance. It is black and has four seats. Today Dad is at home preparing lunch, and Mom is taking a walk in the park. My sister and I are reading in the room, and we all want to go out this afternoon.',scene=('家里的一个下午。','An afternoon at home.'),q=('爸爸的什么在门口？','Which of Dad’s things is at the entrance?'),options=[('车。','His car.'),('自行车。','His bicycle.'),('包。','His bag.')],answer='A',explanation=('爸爸的车在门口。这里的车是有座位的车。','Dad’s car is at the entrance. Here 车 refers to his passenger car.'),evidence='爸爸的车在门口',
 sscene=('你在修车的地方。你的车的门坏了。','You are at a car repair shop. Your car’s door is broken.'),sgoal=('用我的车告诉师傅门坏了。','Use 我的车 to tell the mechanic that the door is broken.'),opening=('主动对师傅说明问题。','Proactively explain the problem to the mechanic.'),sref='师傅，我的车的门坏了。',sref_en='My car’s door is broken.',sref_py='shi1 fu5, wo3 de5 che1 de5 men2 huai4 le5.',error='师傅，我的车的坏门了。',correction='师傅，我的车的门坏了。',error_note='Keep 门 as the subject of the condition predicate 坏了. Placing 坏 before 门 leaves 了 without the intended predicate.',
 task=('给妈妈写建议，用妈妈的车说明明天上班合用车的选择，并说明原因。','Write a suggestion to your mother. Use 妈妈的车 to state your choice to share her car for work tomorrow, and explain the reason.'),expect=('用妈妈的车写合用车的建议和原因。','Use 妈妈的车 to give a suggestion to share her car and a reason.'),construction='[owner] + 的 + 车 + [simple predicate]',wref='妈妈的车明天可以合用。我建议明天上班合用，因为明天下雨。',wref_en='Mom’s car can be shared tomorrow. I suggest sharing it to go to work tomorrow because it will rain tomorrow.',wref_py='ma1 ma5 de5 che1 ming2 tian1 ke3 yi3 he2 yong4. wo3 jian4 yi4 ming2 tian1 shang4 ban1 he2 yong4, yin1 wei4 ming2 tian1 xia4 yu3.',wexplain='妈妈的车 identifies the personal car and states its availability for shared use. Rain tomorrow is the reason for the recommendation to share the car for work.',variations=['A different concrete reason for sharing Mom’s car for work is acceptable.'],failures=['Do not refer to a bike or a surname instead of a personal passenger car.','Missing the reason earns content 0; a correct owner-car predicate can still earn usage 2.'],situations={'introduction':'Sister’s car is clean.','receptive':'Family at home; Dad’s black four-seat car is at entrance.','speaking':'Customer explains a broken car door to mechanic.','writing':'Suggest sharing Mom’s available car for work because rain is expected.'},comparison='A cleanliness observation, family location scene, repair-shop condition report, and commuting arrangement have different purposes and car owners/conditions. Writing does not reuse the family’s leisure outing or entrance location; speaking concerns repair, not shared commuting. The shared personal-car referent class is the lexical objective. Listening/reading alone share.',dependency='Tests the object named 车 against bicycle or bag. Location belongs to the same owner in every option; the meaning of the target noun is needed, while seats establish the selected passenger-car referent.')
DATA['e000660']=dict(intro='我喜欢运动，例如游泳。',intro_en='I like sports, for example swimming.',intro_py='wo3 xi3 huan5 yun4 dong4, li4 ru2 you2 yong3.',definition='例如 introduces a concrete example of the category just named in the same sentence. The example need not exhaust the category.',meaning='说明类别中的一个具体例子。',notes=['Use a general statement naming a category, then ，例如 and a noun-phrase instance of that category. Full-clause examples and other positions are outside this objective.'],
 passage='这家店卖水果，例如苹果。早上小王来买水果，下午小李也来。店里的水果很便宜，大家都喜欢。明天我想和朋友来看看，今天没有时间。',pass_py='zhe4 jia1 dian4 mai4 shui3 guo3, li4 ru2 ping2 guo3. zao3 shang5 Xiao3 Wang2 lai2 mai3 shui3 guo3, xia4 wu3 Xiao3 Li3 ye3 lai2. dian4 li3 de5 shui3 guo3 hen3 pian2 yi5, da4 jia1 dou1 xi3 huan5. ming2 tian1 wo3 xiang3 he2 peng2 you5 lai2 kan4 kan5, jin1 tian1 mei2 you3 shi2 jian1.',pass_en='This shop sells fruit, for example apples. Xiao Wang comes to buy fruit in the morning, and Xiao Li comes in the afternoon too. The fruit in the shop is inexpensive and everyone likes it. Tomorrow I want to come and have a look with a friend; today I have no time.',scene=('朋友介绍水果店。','A friend introduces a fruit shop.'),q=('苹果在这里是什么？','What role do apples have here?'),options=[('全部的水果。','All the fruit sold.'),('水果的一个例子。','One example of fruit sold.'),('不是水果。','Something outside the fruit category.')],answer='B',explanation=('例如介绍水果的一个例子，不是全部的水果。','例如 introduces one example of the fruit category; it does not make that example an exhaustive list.'),evidence='这家店卖水果，例如苹果',
 sscene=('你和新朋友谈喜欢的动物。','You are talking with a new friend about animals you like.'),sgoal=('用例如介绍动物的一个例子：猫。','Use 例如 to introduce cats as an example of animals.'),opening=('先说你喜欢动物，再给例子。','Start by saying you like animals, then give the example.'),sref='我喜欢动物，例如猫。',sref_en='I like animals, for example cats.',sref_py='wo3 xi3 huan5 dong4 wu4, li4 ru2 mao1.',error='我喜欢猫，例如动物。',correction='我喜欢动物，例如猫。',error_note='The category must precede its instance. Animals is broader than cats, so it cannot be the noun-phrase instance of cats in this pattern.',
 task=('给朋友写野餐建议，用例如介绍食物的一个具体例子，并说明选这个食物的原因。','Write a picnic suggestion to a friend. Use 例如 to introduce one concrete example of food, and explain why you choose that food.'),expect=('先写食物这个类别，用例如给例子，再说明选择这个例子的原因。','Name food as the category, use 例如 for an instance, then explain your reason for choosing that instance.'),construction='[general statement naming category]，例如 + [noun-phrase instance]',wref='野餐可以带食物，例如面包。我选面包，因为面包容易带。',wref_en='We can bring food to the picnic, for example bread. I choose bread because bread is easy to carry.',wref_py='ye3 can1 ke3 yi3 dai4 shi2 wu4, li4 ru2 mian4 bao1. wo3 xuan3 mian4 bao1, yin1 wei4 mian4 bao1 rong2 yi4 dai4.',wexplain='Food is the category and bread is one instance. Ease of carrying bread is the reason for choosing bread, not a reason why bread belongs to food.',variations=['Other concrete food examples with a relevant reason for choosing that food are acceptable.'],failures=['Reversing category and instance breaks the selected example relationship.','Missing a reason earns content 0; correct category-to-example use can independently earn usage 2.'],situations={'introduction':'Swimming illustrates liked sports.','receptive':'Fruit shop sells apples as one example of fruit.','speaking':'New friends discuss cats as an example of liked animals.','writing':'Picnic food suggestion: bread chosen for easy carrying.'},comparison='Sports preference, shop inventory, animal conversation and picnic packing advice use different categories, participants and practical purposes. Writing recommends portable food, unlike the receptive description of a shop’s sales and visitors. Introduction and speaking use different categories and conversational purposes; only the target category-example relationship is shared. Listening/reading alone repeat the same material.',dependency='Tests whether 苹果 is an illustrative instance, the entire category/list, or outside the category. Category membership alone cannot settle illustrative versus exhaustive status; 例如 supplies that discourse distinction.')
if __name__=='__main__':
 results=[]
 for eid in sys.argv[1:] or ['e000656','e000658','e000659','e000660']:results.append(make(eid,DATA[eid]))
