import json,sys,re,hashlib,copy
from pathlib import Path
ROOT=Path('/workspace/language-learning'); sys.path.insert(0,str(ROOT/'content/production/starter'));import starter
sys.path.insert(0,str(ROOT/'content/tools'));import field_coverage
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2';PACK=json.loads((BASE/'packets/AUTH-671-675-v2.json').read_text());OUT=ROOT/PACK['owned_path']
def bi(zh,en):return dict(zh=zh,en=en)
D={
'e000671':dict(target='正式',gloss='formal (event procedure)', intro='学校明天有正式的典礼，大家按程序参加。',meaning='形容会议或活动按一定的形式或程序进行。',explain='正式 here modifies a meeting or event conducted according to established forms or procedures. Practise 正式的 + event noun; retain 的. This adjective does not say the event has started or has government authorization.',intro_en='The school has a formal ceremony tomorrow; everyone takes part according to the procedure.',
passage='明天下午，公司有正式的会议。小王今天收到通知，请他两点到三楼参加。会议室在楼梯旁边，门口有一张桌子。小王打算坐公共汽车去公司。', passage_en='Tomorrow afternoon the company has a formal meeting. Today Xiao Wang received a notice asking him to attend on the third floor at two. The meeting room is beside the stairs, and there is a table at the entrance. Xiao Wang plans to take the bus to the company.', scenario=bi('公司会议通知。','A company meeting notice.'),question=bi('通知中的会议是什么样的？','How is the meeting in the notice described?'),options=[bi('按一定程序进行。','Conducted according to established procedures.'),bi('参加的人非常多。','Attended by a very large number of people.'),bi('让人觉得很有趣。','Very enjoyable for participants.')],evidence='公司有正式的会议',explanation=bi('正式形容会议按一定形式或程序进行，不表示人数多或有趣。','正式 describes the meeting as following established forms or procedures; it does not mean many attendees or an enjoyable event.'),
sp_scenario=bi('你帮朋友安排一场有固定程序的婚礼。','You help a friend arrange a wedding with a fixed procedure.'),goal=bi('用正式和的形容婚礼，并说大家按程序参加。','Use 正式 and 的 to describe the wedding, and say that everyone follows the procedure.'),opening=bi('这场婚礼怎么安排？','How is this wedding arranged?'),sp='这是正式的婚礼，大家按程序参加。',sp_en='This is a formal wedding; everyone takes part according to the procedure.',mistake='这是正式会议的婚礼。',correction='这是正式的婚礼。',
task=bi('博物馆有新展览。你建议举办按程序进行的开幕活动。用正式和的形容这个活动，并说明建议这样安排的理由。','A museum has a new exhibition. Recommend an opening event conducted according to a procedure. Use 正式 and 的 to describe the event and explain why you recommend arranging it this way.'),construction='正式的 + [event noun]',wr='我建议举办正式的开幕活动，因为程序清楚，大家知道什么时候发言。',wr_en='I recommend holding a formal opening event because the procedure is clear and everyone knows when to speak.',wr_explain='The clear procedure and knowing when to speak justify recommending a formal opening event. 正式的 modifies the event; the reason does not claim official authorization.',situations=['school ceremony following procedure','company meeting notice and travel','friend wedding planning','museum exhibition opening recommendation'],contrast='formal procedure versus large attendance or enjoyment; notice/time/floor/bus facts do not specify any of these three properties'),
'e000672':dict(target='民族',gloss='ethnic group',intro='假设这个小岛有两个民族，人们有各自的文化传统。',meaning='有共同文化或历史认同的人群。',explain='民族 here means an ethnic group identified by shared cultural or historical identity. In place + 有 + number + 个 + 民族, count groups represented in the place, not people or passport citizenships. Counts here are hypothetical, not census claims.',intro_en='Suppose this small island has two ethnic groups; the people have their respective cultural traditions.',
passage='这是一座故事里的城市。城里有三个民族。今天，小林在这里参观，导游带他去看图书馆。图书馆旁边有一家饭店，他们中午在那里吃饭，下午再去公园。',passage_en='This is a city in a story. The city has three ethnic groups. Today Xiao Lin is visiting here, and a guide takes him to see the library. There is a restaurant beside the library. They eat there at noon and then go to the park in the afternoon.',scenario=bi('故事中的城市参观。','A visit to a fictional city.'),question=bi('城里有三个什么？','What three things are represented in the city?'),options=[bi('有共同文化或历史认同的人群。','Groups sharing cultural or historical identity.'),bi('在城里生活的个人。','Individual people living in the city.'),bi('护照上的国籍。','Citizenships shown on passports.')],evidence='城里有三个民族',explanation=bi('民族指有共同文化或历史认同的人群；三个数的是人群，不是个人或国籍。','民族 means ethnic groups sharing cultural or historical identity. Three counts groups, not individual residents or citizenships.'),
sp_scenario=bi('你为小说介绍一个假想的村子，村里有四个人群，各有文化传统。','You introduce an imaginary village for a novel, with four groups, each with cultural traditions.'),goal=bi('用民族和地点加有的句式，说村里的人群数量。','Use 民族 in place + 有 to state the number of groups in the village.'),opening=bi('请介绍小说里的村子。','Please introduce the village in the novel.'),sp='这个村子有四个民族。',sp_en='This village has four ethnic groups.',mistake='这个村子有四民族。',correction='这个村子有四个民族。',
task=bi('你设计一个假想的山谷。设定山谷里有五个有各自文化传统的人群。用民族和地点加有的句式写出这个设定，并说明选择这个设定的理由。','You are designing an imaginary valley. Set it as having five groups with their respective cultural traditions. Use 民族 in place + 有 to write this setting, and explain why you chose it.'),construction='[place] + 有 + [number] + 个 + 民族',wr='这个山谷有五个民族，因为我想写不同文化的人一起生活的故事。',wr_en='This valley has five ethnic groups because I want to write a story about people of different cultures living together.',wr_explain='Wanting a story about different cultures living together motivates the fictional five-group setting. The number counts ethnic groups, not residents or nationalities.',situations=['hypothetical island cultural groups','fictional city sightseeing','novel village introduction','imaginary valley story design'],contrast='ethnic groups versus individual residents versus citizenships; library/restaurant/park sightseeing supplies no independent answer'),
'e000673':dict(target='类',gloss='kind/type (classifier)',intro='这种灯不用电，我喜欢这类灯。',meaning='用在这或那后面，表示有共同特点的一种事物。',explain='类 is a classifier in 这类 + noun or 那类 + noun, referring to a kind with a recoverable shared characteristic. It refers to the kind, not just one selected item. Keep 类 directly before the noun, without 个 or 的.',intro_en='This sort of lamp uses no electricity; I like lamps of this kind.',
passage='小安在书店看书。她拿着一本讲动物故事的书，说她喜欢这类书。店员请她到门口等一下。那里有两把椅子，桌上有一杯水，她明天下午还会来这里。',passage_en='Xiao An is looking at books in a bookshop. Holding a book telling animal stories, she says she likes books of this kind. The assistant asks her to wait at the entrance. There are two chairs there and a glass of water on the table. She will come here again tomorrow afternoon.',scenario=bi('在书店谈喜好。','Discussing preferences in a bookshop.'),question=bi('小安说喜欢的范围是什么？','What is the scope of Xiao An’s stated preference?'),options=[bi('有这种共同特点的书。','Books sharing that characteristic.'),bi('只有手里那一本书。','Only the single book she is holding.'),bi('所有书，不管讲什么。','All books, regardless of subject.')],evidence='她喜欢这类书',explanation=bi('这类书指讲动物故事的这一种书，不只指手里一本，也不指所有书。','这类书 refers to the kind of books telling animal stories, not only the held copy or all books irrespective of subject.'),
sp_scenario=bi('你在商店看能折起来的椅子，想谈这一种椅子。','You are looking at folding chairs in a shop and want to discuss that kind of chair.'),goal=bi('用这和类谈这种能折起来的椅子，说你喜欢它们。','Use 这 and 类 to say you like this kind of folding chair.'),opening=bi('你喜欢什么样的椅子？','What kind of chairs do you like?'),sp='我喜欢这类椅子。',sp_en='I like chairs of this kind.',mistake='我喜欢这个类椅子。',correction='我喜欢这类椅子。',
task=bi('朋友要买外套。你建议买有大口袋的这一种。用这和类加外套写建议，并说明推荐这一种的理由。','A friend wants to buy a coat. Recommend the kind with large pockets. Use 这 and 类 followed by 外套 to write your recommendation and explain why you recommend this kind.'),construction='[这/那] + 类 + [noun]',wr='我建议买这类外套，因为大口袋可以放手机。',wr_en='I recommend buying coats of this kind because the large pockets can hold a phone.',wr_explain='The usefulness of large pockets for a phone justifies recommending this coat type. 这类外套 refers to the kind, not one individual coat.',situations=['lamps without electricity','animal-story book preference','folding-chair shopping conversation','large-pocket coat recommendation'],contrast='a kind with shared characteristic versus one held copy versus unrestricted all books; holding a book and its subject alone are compatible with all three preference scopes'),
'e000674':dict(target='级',gloss='level (unit of a stated scale)',intro='这个游泳能力测试分为四级。',meaning='在明确的能力或难度体系中，数层次的单位。',explain='级 counts levels in a named proficiency or difficulty scale, in test/scale + 分为 + number + 级. The number gives the total divisions, not an attained level, people, or separate tests. Put the numeral directly before 级; no 个 is inserted. Do not infer the direction of difficulty numbering.',intro_en='This swimming proficiency test is divided into four levels.',
passage='老师今天介绍一个新的汉语能力测试。这个测试分为三级。小雨想下周参加，老师请她明天来拿表格。办公室在二楼，门口有一张桌子，桌上有纸和笔。',passage_en='Today the teacher introduces a new Chinese proficiency test. The test is divided into three levels. Xiao Yu wants to take it next week, and the teacher asks her to come collect a form tomorrow. The office is on the second floor; there is a table at the entrance with paper and pens on it.',scenario=bi('介绍汉语能力测试。','Introducing a Chinese proficiency test.'),question=bi('这里的三数的是什么？','What does three count here?'),options=[bi('能力体系的层次。','Divisions of the proficiency scale.'),bi('参加测试的人。','People taking the test.'),bi('分别举行的测试。','Separate tests being held.')],evidence='这个测试分为三级',explanation=bi('级在这里数能力体系的层次，不数人或不同测试，也不说小雨达到了哪个层次。','级 counts divisions of the proficiency scale, not people or separate tests; it does not report a level Xiao Yu has attained.'),
sp_scenario=bi('你向朋友介绍分成五个层次的攀岩难度体系。','You introduce a climbing difficulty scale with five divisions to a friend.'),goal=bi('用分为和级说明攀岩难度体系的层次数量。','Use 分为 and 级 to state how many levels the climbing difficulty scale has.'),opening=bi('这个攀岩难度体系怎么划分？','How is this climbing difficulty scale divided?'),sp='这个攀岩难度体系分为五级。',sp_en='This climbing difficulty scale is divided into five levels.',mistake='这个攀岩难度体系分为五个级。',correction='这个攀岩难度体系分为五级。',
task=bi('你设计一个分成两个层次的做饭能力测试。用分为和级说明层次数量，并说明选择这样划分的理由。','You design a cooking proficiency test with two divisions. Use 分为 and 级 to state the number of levels, and explain why you choose this division.'),construction='[test/scale] + 分为 + [number] + 级',wr='这个做饭能力测试分为两级，因为两个层次容易说明。',wr_en='This cooking proficiency test is divided into two levels because two divisions are easy to explain.',wr_explain='The ease of explaining two divisions motivates the two-level cooking proficiency scale; the count describes divisions, not an attained level.',situations=['swimming proficiency test','Chinese proficiency registration','climbing difficulty scale explanation','cooking proficiency test design'],contrast='scale divisions versus participants versus separate test events; registration and office details do not determine which entity three counts'),
'e000675':dict(target='组成',gloss='be made up of constituent parts',intro='这台机器由三个部分组成。',meaning='表示一个整体有哪些构成它的部分。',explain='组成 is a verb describing composition in whole + 由 + constituent parts + 组成. The whole precedes 由; the constituents follow 由. They are parts of the whole, not an external maker or organizer. This construction alone gives no assembly time or formation event.',intro_en='This machine is made up of three parts.',
passage='医院今天介绍一个服务小组。这个小组由三位医生组成。小方想了解情况，下午到办公室问问题。办公室在一楼，门口有两把椅子，桌上有一杯水和一张纸。',passage_en='Today the hospital introduces a service team. This team is made up of three doctors. Xiao Fang wants to learn more and goes to the office in the afternoon to ask questions. The office is on the first floor, with two chairs at the entrance and a glass of water and a sheet of paper on the table.',scenario=bi('医院介绍服务小组。','A hospital introduces a service team.'),question=bi('三位医生和这个小组是什么关系？','What is the relationship between the three doctors and this team?'),options=[bi('他们是小组的成员。','They are members of the team.'),bi('他们在小组外安排工作。','They arrange its work from outside the team.'),bi('他们是小组服务的对象。','They are the people the team serves.')],evidence='这个小组由三位医生组成',explanation=bi('组成说明整体和部分的关系；三位医生是小组的成员，不是外面的安排者或服务对象。','组成 expresses a whole and its constituents: the three doctors are members, not outside organizers or recipients of the team’s services.'),
sp_scenario=bi('你向新同事介绍一份报纸，它有新闻和体育两个部分。','You introduce a newspaper with news and sports sections to a new colleague.'),goal=bi('用由和组成说明报纸的两个部分。','Use 由 and 组成 to state the newspaper’s two constituent sections.'),opening=bi('这份报纸有哪些部分？','What sections does this newspaper have?'),sp='这份报纸由新闻和体育两个部分组成。',sp_en='This newspaper is made up of two sections: news and sports.',mistake='新闻和体育两个部分由这份报纸组成。',correction='这份报纸由新闻和体育两个部分组成。',
task=bi('你为朋友选一个由茶叶和饼干搭配的礼包。用由和组成说明礼包的内容，并说明推荐这个搭配的理由。','You choose a gift package combining tea and biscuits for a friend. Use 由 and 组成 to state the package’s constituents, and explain why you recommend this combination.'),construction='[whole] + 由 + [constituent parts] + 组成',wr='我推荐这个礼包，它由茶叶和饼干组成，因为朋友喜欢喝茶时吃饼干。',wr_en='I recommend this gift package. It is made up of tea and biscuits, because my friend likes eating biscuits while drinking tea.',wr_explain='The friend’s preference for biscuits with tea justifies recommending that constituent combination. The package is the whole, and tea and biscuits are its contents; the sentence does not identify a maker.',situations=['machine parts','hospital service team membership','newspaper sections','gift package contents recommendation'],contrast='constituent membership versus outside organizer versus service recipient; the hospital setting and doctors are compatible with all three roles')}
# Authored contextual word/chunk table. Deterministic expansion chooses only these
# manually supplied readings and meanings, never dictionary candidates.
LEX={}
def lex(rows):
 for row in rows.strip().splitlines():
  if not row.strip():continue
  surface,py,gl=row.split('|');LEX[surface]=(py,gl)
lex('''
读|du2|read
例子|li4 zi5|example
学习|xue2 xi2|learn
这个|zhe4 ge5|this
词|ci2|word
听|ting1|listen to
录音|lu4 yin1|recording
回答|hui2 da2|answer
问题|wen4 ti2|question
短文|duan3 wen2|short passage
说出|shuo1 chu1|say aloud
句子|ju4 zi5|sentence
写出|xie3 chu1|write down
并|bing4|and
说明|shuo1 ming2|explain
理由|li3 you2|reason
学校|xue2 xiao4|school
明天|ming2 tian1|tomorrow
有|you3|there is/are
的|de5|modifier marker
典礼|dian3 li3|ceremony
大家|da4 jia1|everyone
按|an4|according to
程序|cheng2 xu4|procedure
参加|can1 jia1|take part
形容|xing2 rong2|describe
会议|hui4 yi4|meeting
或|huo4|or
活动|huo2 dong4|event
一定|yi1 ding4|established
形式|xing2 shi4|form
进行|jin4 xing2|be conducted
明天下午|ming2 tian1 xia4 wu3|tomorrow afternoon
公司|gong1 si1|company
小王|xiao3 wang2|Xiao Wang
今天|jin1 tian1|today
收到|shou1 dao4|receive
通知|tong1 zhi1|notice
请他|qing3 ta1|ask him to
两点|liang3 dian3|two o'clock
到|dao4|go to
三楼|san1 lou2|third floor
会议室|hui4 yi4 shi4|meeting room
在|zai4|at
楼梯|lou2 ti1|stairs
旁边|pang2 bian1|beside
门口|men2 kou3|entrance
一张|yi1 zhang1|one (flat object)
桌子|zhuo1 zi5|table
打算|da3 suan4|plan to
坐|zuo4|take (transport)
公共汽车|gong1 gong4 qi4 che1|bus
去|qu4|go to
中|zhong1|in
是|shi4|be
什么样|shen2 me5 yang4|what kind
让人|rang4 ren2|make people
觉得|jue2 de5|feel
很|hen3|very
有趣|you3 qu4|interesting/enjoyable
人|ren2|people
非常|fei1 chang2|very
多|duo1|many
不表示|bu4 biao3 shi4|does not indicate
人数|ren2 shu4|number of people
你|ni3|you
帮|bang1|help
朋友|peng2 you5|friend
安排|an1 pai2|arrange
一场|yi1 chang3|a (event)
固定|gu4 ding4|fixed
婚礼|hun1 li3|wedding
用|yong4|use
和|he2|and
说|shuo1|say
这场|zhe4 chang3|this (event)
怎么|zen3 me5|how
这|zhe4|this
博物馆|bo2 wu4 guan3|museum
新|xin1|new
展览|zhan3 lan3|exhibition
建议|jian4 yi4|recommend
举办|ju3 ban4|hold (an event)
开幕|kai1 mu4|opening
这样|zhe4 yang4|this way
我|wo3|I
因为|yin1 wei4|because
清楚|qing1 chu5|clear
知道|zhi1 dao4|know
什么时候|shen2 me5 shi2 hou5|when
发言|fa1 yan2|speak (at an event)
假设|jia3 she4|suppose
小岛|xiao3 dao3|small island
两个|liang3 ge5|two (items/groups)
人们|ren2 men5|people
各自|ge4 zi4|respective
文化|wen2 hua4|culture
传统|chuan2 tong3|tradition
有共同文化或历史认同|you3 gong4 tong2 wen2 hua4 huo4 li4 shi3 ren4 tong2|sharing cultural or historical identity
人群|ren2 qun2|group of people
一座|yi1 zuo4|a (city/building)
故事|gu4 shi5|story
里|li3|in
城市|cheng2 shi4|city
城里|cheng2 li3|in the city
三个|san1 ge5|three (items/groups)
小林|xiao3 lin2|Xiao Lin
这里|zhe4 li3|here
参观|can1 guan1|visit
导游|dao3 you2|guide
带|dai4|take (someone)
他|ta1|him
看|kan4|look at
图书馆|tu2 shu1 guan3|library
一家|yi1 jia1|a (business)
饭店|fan4 dian4|restaurant
他们|ta1 men5|they
中午|zhong1 wu3|noon
那里|na4 li3|there
吃饭|chi1 fan4|eat a meal
下午|xia4 wu3|afternoon
再|zai4|then
公园|gong1 yuan2|park
什么|shen2 me5|what
生活|sheng1 huo2|live
个人|ge4 ren2|individual person
护照|hu4 zhao4|passport
上|shang4|on
国籍|guo2 ji2|citizenship
指|zhi3|refer to
数的是|shu3 de5 shi4|what is counted is
不是|bu2 shi4|is not
为|wei4|for
小说|xiao3 shuo1|novel
介绍|jie4 shao4|introduce
一个|yi1 ge5|a/one (item)
假想|jia3 xiang3|imaginary
村子|cun1 zi5|village
村里|cun1 li3|in the village
四个|si4 ge5|four (items/groups)
各有|ge4 you3|each have
地点|di4 dian3|place
加|jia1|plus
句式|ju4 shi4|sentence pattern
数量|shu4 liang4|number/quantity
请|qing3|please
设计|she4 ji4|design
山谷|shan1 gu3|valley
设定|she4 ding4|setting/establish a fictional setting
五个|wu3 ge5|five (items/groups)
选择|xuan3 ze2|choose
想|xiang3|want to
写|xie3|write
不同|bu4 tong2|different
一起|yi1 qi3|together
这种|zhe4 zhong3|this kind of
灯|deng1|lamp
不用电|bu2 yong4 dian4|uses no electricity
喜欢|xi3 huan5|like
这或那|zhe4 huo4 na4|this or that
后面|hou4 mian4|after
表示|biao3 shi4|indicate
有共同特点|you3 gong4 tong2 te4 dian3|having shared characteristics
一种|yi1 zhong3|a kind of
事物|shi4 wu4|thing
小安|xiao3 an1|Xiao An
书店|shu1 dian4|bookshop
看书|kan4 shu1|look at/read books
她|ta1|she
拿着|na2 zhe5|is holding
一本|yi1 ben3|one (book)
讲|jiang3|tell
动物|dong4 wu4|animal
书|shu1|book
店员|dian4 yuan2|shop assistant
请她|qing3 ta1|ask her to
等一下|deng3 yi1 xia4|wait a moment
两把|liang3 ba3|two (chairs)
椅子|yi3 zi5|chair
桌上|zhuo1 shang4|on the table
一杯|yi1 bei1|a glass of
水|shui3|water
还会|hai2 hui4|will also
来|lai2|come
谈|tan2|discuss
喜好|xi3 hao4|preferences
范围|fan4 wei2|scope
只有|zhi3 you3|only
手里|shou3 li3|in one's hand
那|na4|that
所有|suo3 you3|all
不管|bu4 guan3|regardless of
不只|bu4 zhi3|not only
也不|ye3 bu4|also not
商店|shang1 dian4|shop
能|neng2|can
折起来|zhe2 qi3 lai2|fold up
它们|ta1 men5|them
要买|yao4 mai3|wants to buy
外套|wai4 tao4|coat
买|mai3|buy
大口袋|da4 kou3 dai4|large pockets
写建议|xie3 jian4 yi4|write a recommendation
推荐|tui1 jian4|recommend
可以|ke3 yi3|can
放|fang4|hold/put
手机|shou3 ji1|mobile phone
游泳|you2 yong3|swimming
能力|neng2 li4|proficiency/ability
测试|ce4 shi4|test
分为|fen1 wei2|be divided into
四|si4|four
明确|ming2 que4|explicit
难度|nan2 du4|difficulty
体系|ti3 xi4|system/scale
数|shu3|count
层次|ceng2 ci4|division/level
单位|dan1 wei4|unit
老师|lao3 shi1|teacher
汉语|han4 yu3|Chinese language
三|san1|three
小雨|xiao3 yu3|Xiao Yu
下周|xia4 zhou1|next week
拿|na2|collect
表格|biao3 ge2|form
办公室|ban4 gong1 shi4|office
二楼|er4 lou2|second floor
纸|zhi3|paper
笔|bi3|pen
分别|fen1 bie2|separately
举行|ju3 xing2|hold (event)
不数|bu4 shu3|does not count
也不说|ye3 bu4 shuo1|nor does it say
达到了|da2 dao4 le5|has attained
哪个|na3 ge5|which
向|xiang4|to
分成|fen1 cheng2|divided into
攀岩|pan1 yan2|rock climbing
划分|hua4 fen1|divide into categories
五|wu3|five
个|ge5|classifier for items/groups
做饭|zuo4 fan4|cooking
两|liang3|two
容易|rong2 yi4|easy to
这台|zhe4 tai2|this (machine)
机器|ji1 qi4|machine
由|you2|with the constituents introduced by
部分|bu4 fen5|part/section
一个整体|yi1 ge5 zheng3 ti3|a whole
哪些|na3 xie1|which
构成|gou4 cheng2|constitute
它|ta1|it
医院|yi1 yuan4|hospital
服务|fu2 wu4|serve/service
小组|xiao3 zu3|team
三位|san1 wei4|three (people, respectful)
医生|yi1 sheng1|doctor
小方|xiao3 fang1|Xiao Fang
了解|liao3 jie3|learn about
情况|qing2 kuang4|situation
问|wen4|ask
一楼|yi1 lou2|first floor
一张纸|yi1 zhang1 zhi3|a sheet of paper
关系|guan1 xi5|relationship
成员|cheng2 yuan2|member
外|wai4|outside
工作|gong1 zuo4|work
对象|dui4 xiang4|recipient
整体|zheng3 ti3|whole
外面|wai4 mian4|outside
安排者|an1 pai2 zhe3|organizer
新同事|xin1 tong2 shi4|new colleague
一份|yi1 fen4|a (newspaper)
报纸|bao4 zhi3|newspaper
新闻|xin1 wen2|news
体育|ti3 yu4|sports
这份|zhe4 fen4|this (newspaper)
选|xuan3|choose
茶叶|cha2 ye4|tea (leaves)
饼干|bing3 gan1|biscuits
搭配|da1 pei4|combination/combine
礼包|li3 bao1|gift package
内容|nei4 rong2|contents
喝茶|he1 cha2|drink tea
时|shi2|while
吃|chi1|eat
''')
# Context-specific repairs made before sealing any selected semantic file.
D['e000675'].update(wr='这个礼包由茶叶和饼干组成，我推荐这个搭配，因为朋友喜欢喝茶时吃饼干。',wr_en='This gift package is made up of tea and biscuits. I recommend this combination because my friend likes eating biscuits while drinking tea.')
D['e000671']['mistake']='这是正式婚礼。'
D['e000672'].update(intro='假设夏令营里有两个民族，大家分享各自的文化传统。',intro_en='Suppose two ethnic groups are represented at the summer camp; everyone shares their respective cultural traditions.',sp_scenario=bi('你向新同事报告一所假想学校的情况，校内有四个人群，各有文化传统。','You report on an imaginary school to a new colleague: four groups are represented, each with cultural traditions.'),goal=bi('用民族和地点加有的句式，报告校内的人群数量。','Use 民族 in place + 有 to report the number of groups represented in the school.'),opening=bi('请报告学校里的人群情况。','Please report on the groups represented in the school.'),sp='这所学校有四个民族。',sp_en='Four ethnic groups are represented in this school.',mistake='这所学校有四民族。',correction='这所学校有四个民族。',situations=['hypothetical summer-camp cultural exchange','fictional city sightseeing','imaginary school demographic report to colleague','imaginary valley story design'])
lex('''
夏令营|xia4 ling4 ying2|summer camp
分享|fen1 xiang3|share
报告|bao4 gao4|report
一所|yi1 suo3|a (school)
校内|xiao4 nei4|within the school
这所|zhe4 suo3|this (school)
''')
lex("""
有各自文化传统|you3 ge4 zi4 wen2 hua4 chuan2 tong3|having respective cultural traditions
有这种共同特点|you3 zhe4 zhong3 gong4 tong2 te4 dian3|having this shared characteristic
共同特点|gong4 tong2 te4 dian3|shared characteristics
它有|ta1 you3|it has
有哪些部分|you3 na3 xie1 bu4 fen5|has which sections
""")
EXPOSURE={'required_attempt' :'Withhold passage translation, target gloss, answer-equivalent support annotations, key and explanation until submission.','optional_assisted_view':'An optional assisted view must be explicitly labeled assisted practice and cannot replace the required unassisted attempt.','renderer_enforcement':'Not inspected; written exposure metadata only.'}
def segments(text,eid,d):
 target=d['target']; local={**LEX,target:(next(i['objective']['pronunciation']['pinyin_numbered'] for i in PACK['items'] if i['entry_id']==eid),d['gloss'])}
 result=[];at=0
 while at<len(text):
  c=text[at]
  if c.isspace():at+=1;continue
  if c in '，。；：？！、（）“”':result.append(dict(surface=c,entry_id=None,gloss=None,pinyin=None));at+=1;continue
  keys=[x for x in local if text.startswith(x,at)]
  if not keys:raise ValueError(f'{eid} unmapped {text[at:]} in {text}')
  key=max(keys,key=len);py,gl=local[key];result.append(dict(surface=key,entry_id=eid if key==target else None,gloss=gl,pinyin=py));at+=len(key)
 return result
def pinyin(text,eid,d):return ' '.join(x['pinyin'] or x['surface'] for x in segments(text,eid,d))
def make(eid,d):
 def example(zh,en):return dict(zh=zh,en=en,pinyin=pinyin(zh,eid,d))
 grammar=[x['id'] for x in PACK['grammar']]
 def rec(text,inst,payload):return dict(text=text,instructions=inst,payload=payload,grammar_prerequisites=grammar)
 intro=rec(d['intro'],bi('读例子，学习这个词。','Read the example and learn this word.'),dict(meaning_zh=d['meaning'],explanation_en=d['explain'],example=example(d['intro'],d['intro_en']),usage_notes=[d['explain']],pronunciation_notes='Use the frozen numbered target reading; all support readings and meanings are explicit contextual scaffolds.'))
 q=dict(id='q1',prompt=d['question'],options=[dict(id=k,text=v) for k,v in zip('ABC',d['options'])],answer='A',evidence_quote=d['evidence'],explanation=d['explanation'],target_dependent=True)
 rp=dict(scenario=d['scenario'],questions=[q],pinyin=pinyin(d['passage'],eid,d),translation_en=d['passage_en'],assessment_exposure=EXPOSURE)
 reading=rec(d['passage'],PACK['receptive_directions']['reading'],copy.deepcopy(rp));listening=rec(d['passage'],PACK['receptive_directions']['listening'],copy.deepcopy(rp));listening['payload'].update(speakers=[dict(id='n',role='narrator')],turns=[dict(speaker='n',text=d['passage'])],delivery_notes='One narrator; pause at sentence boundaries. Written script only.',pronunciation_notes='Standard Mandarin. Authored numbered contextual pinyin supplied.')
 speaking=rec(d['sp'],bi('说出句子。','Say your sentence.'),dict(scenario=d['sp_scenario'],goal=d['goal'],opening=d['opening'],example_response=example(d['sp'],d['sp_en']),reference_visibility='post_submission_only',common_mistakes=[dict(mistake=d['mistake'],correction=d['correction'])],completion_protocol='rehearsal_only'))
 if eid=='e000671':speaking['payload']['task_form_note_en']='正式婚礼 can be a valid attributive expression outside this selected practice form. The correction practises the frozen 正式的 + event construction; it is not a general ungrammaticality claim.'
 writing=rec(d['wr'],bi('写出句子，并说明理由。','Write your response and explain the reason.'),dict(task=d['task'],target_construction=d['construction'],expectations=d['task'],content_guidance={'0':'No required reason, or response does not address the requested claim or choice.','1':'Requested claim or choice with a thin or vague reason.','2':'Requested claim or choice and a specific coherent supporting reason are clear.'},usage_guidance={'0':'Target construction absent or selected meaning incorrect.','1':'Selected target meaning recognizable with a local form error.','2':'Correct selected target meaning and construction. Score independently of reason presence, reason placement, or unrelated grammar.'},reference_response=d['wr'],reference_translation_en=d['wr_en'],reference_pinyin=pinyin(d['wr'],eid,d),reference_explanation=d['wr_explain'],acceptable_variation=['Other coherent reasons supporting the requested recommendation or setting are acceptable; preserve the selected construction and sense.'],common_failures=['Missing required reason: content 0; thin stated reason: content 1. Score target usage independently.'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'))
 result=dict(introduction=intro,listening=listening,reading=reading,speaking=speaking,writing=writing)
 for rec in result.values():
  rec['segments']=segments(rec['text'],eid,d);rec['field_segments']=[dict(path=p,segments=segments(t,eid,d)) for p,t in field_coverage.discover_fields(rec)]
 return result
if __name__=='__main__':
 for item in PACK['items']:
  eid=item['entry_id']
  if len(sys.argv)>1 and eid not in sys.argv[1:]:continue
  semantic=make(eid,D[eid]);han=sum('\u3400'<=c<='\u9fff' for c in D[eid]['passage'])
  try:bundle=starter.assemble(item['objective'],item['job'],semantic)
  except Exception:
   p=OUT/f'{eid}-failed-candidate-001.json'
   if not p.exists():p.write_text(json.dumps(semantic,ensure_ascii=False,indent=2)+'\n')
   raise
  p=ROOT/item['semantic_output']
  if eid in ('e000672','e000675'):p=p.with_name(eid+'-semantic-r2.json')
  assert not p.exists(),'Selected output immutable'
  p.write_text(json.dumps(semantic,ensure_ascii=False,indent=2)+'\n')
  print(eid,'PASS',han,p.relative_to(ROOT),hashlib.sha256(p.read_bytes()).hexdigest())
