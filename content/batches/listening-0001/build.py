"""Serialize individually authored LISTEN-0001 scripts, not word-substitution generation."""
import json
from pathlib import Path
OUT=Path(__file__).parent
assets=[]
def B(en,zh):return {'en':en,'zh':zh}
def Q(en,zh,answers,quote,why_en,why_zh,target=False):
 return {'prompt':B(en,zh),'answers':answers,'evidence_quote':quote,'explanation':B(why_en,why_zh),'target_dependent':target}
def add(entry,sense,patterns,title,turns,qs,notes=None,glosses=None):
 n=1+sum(a['entry_id']==entry for a in assets);stem=f'{entry[1:]}-listening-{n:03d}';text='\n'.join(t[1] for t in turns)
 speakers=[]
 for speaker,_ in turns:
  if speaker not in [x['id'] for x in speakers]:speakers.append({'id':speaker,'role':speaker})
 if len(speakers)>1:
  title=(title[0]+f" (First voice: {speakers[0]['id']}; replying voice: {speakers[1]['id']}.)",title[1]+f"（先说话的是{speakers[0]['id']}，回答的是{speakers[1]['id']}。）")
 questions=[]
 for i,q in enumerate(qs,1):
  answers=q.pop('answers');rotate=(n+i)%3;opts=[]
  for j,(en,zh) in enumerate(answers):opts.append({'id':'ABC'[(j+rotate)%3],'text':B(en,zh)})
  q.update(id=f'q{i}',options=sorted(opts,key=lambda x:x['id']),answer='ABC'[rotate]);questions.append(q)
 a={'id':'a-'+stem,'revision':1,'dataset_version':'zh-Hans-en-3000-0.1.0','type':'listening','entry_id':entry,'sense_id':sense,'pattern_ids':patterns,'content_family_id':'f-'+stem,'source_refs':['cedict-20261103'],'text':text,'instructions':B('Listen to the conversation or message, then choose one answer for each question.','请听对话或留言，然后为每个问题选择一个答案。'),'payload':{'scenario':B(*title),'questions':questions,'speakers':speakers,'delivery_notes':'Conversational Standard Mandarin. Keep roles audibly distinct; no theatrical emphasis on assessed words. Estimate excludes extra pauses; actual recording duration unverified.','turns':[{'speaker':s,'text':t} for s,t in turns],'pronunciation_notes':notes or ['Use ordinary contextual tone behavior; lexical pinyin alone is not a complete performance guide. Human audio review required.'],'rate_han_per_minute':180,'estimated_seconds':round(sum('\u3400'<=c<='\u9fff' for c in text)/3,2),'audio_status':'not_produced'},'grammar_prerequisites':['g-svo','g-time-before-verb','g-possessive-de','g-negation-bu','g-negation-mei','g-you','g-location-zai'],'author_scaffold_candidates':glosses or [],'status':{'generation':'authored','mechanical':'pending','model_review':'pending','human_review':'pending','publication':'draft'},'lineage':{'supersedes':None,'generator':'ChatGPT','prompt_version':'brief-0.1.0'},'material_origin':'newly_generated_original_teaching_material; sources support lexical meaning, not these fictional scenarios','authoring_review_flags':['Support words exceed early-entry frequency ceiling; scaffolded mode and lexical annotation review required.','Proper names are fictional labels; keep names intact as name spans rather than treating each character as mastered support vocabulary.','Grammar list is provisional and exceptions require human/editorial checking.']}
 assets.append(a)
# 我: self-reference across role, object, and possession contexts.
add('e000001','s000001',['p000001','p000003'],('A lunch exchange','午饭时'),[
('小林','小王，我的饭里没有肉，只有菜。你桌上的那盒有肉。'),('小王','那我们换一下吧。我今天想吃菜，不想吃肉。你也不用再去买饭了。')],[
Q('Whose lunch has only vegetables before the exchange?','换饭以前，谁的饭里只有菜？',[('Xiaolin’s','小林的'),('Xiaowang’s','小王的'),('Both lunches','两个人的')],'我的饭里没有肉，只有菜。','Xiaolin uses 我的 to refer to Xiaolin’s own lunch.','小林说“我的饭”，指小林自己的饭。',True),
Q('Why does Xiaowang propose exchanging lunches?','小王为什么想换饭？',[('Xiaowang wants vegetables today','小王今天想吃菜'),('Both lunches are cold','两盒饭都凉了'),('Xiaowang has no lunch','小王没有饭')],'我今天想吃菜，不想吃肉。','Xiaowang says vegetables are preferred today.','小王说今天想吃菜，不想吃肉。'),
Q('What can Xiaolin avoid doing?','小林可以不用做什么？',[('Buying another lunch','再去买饭'),('Eating lunch','吃午饭'),('Returning the box','还饭盒')],'你也不用再去买饭了。','The exchange means Xiaolin need not buy another meal.','换一下以后，小林不用再去买饭。')])
add('e000001','s000001',['p000002'],('A missed call','没接到的电话'),[
('小陈','小周，刚才是你找我吗？我在楼下，没有听见电话。'),('小周','对，我想问你下午有没有时间。桌子太重了，一个人搬不动，想请你来帮忙。')],[
Q('Who was Xiaozhou trying to contact?','小周刚才想找谁？',[('Xiaochen','小陈'),('The neighbor downstairs','楼下的邻居'),('A delivery worker','送货的人')],'小周，刚才是你找我吗？','Xiaochen’s 我 identifies Xiaochen as the person being contacted.','小陈说“找我”，这里的“我”是小陈。',True),
Q('Why was the call missed?','为什么没接到电话？',[('Xiaochen was downstairs and did not hear it','小陈在楼下，没听见'),('The phone was broken','电话坏了'),('Xiaochen did not want to help','小陈不想帮忙')],'我在楼下，没有听见电话。','The caller was not heard while Xiaochen was downstairs.','小陈在楼下，没有听见电话。'),
Q('What help is needed?','需要帮什么忙？',[('Moving a heavy table','搬重桌子'),('Buying a phone','买电话'),('Finding a room','找房间')],'桌子太重了，一个人搬不动','One person cannot move the heavy table.','桌子太重，一个人搬不动。')])
add('e000001','s000001',['p000003'],('Two umbrellas','两把伞'),[
('阿青','门边那把蓝伞不是我的。我的伞在包里，是黑色的。'),('阿文','蓝伞是我的，我放在那里让它干一干。外面已经不下雨了，你出门不用打开伞。')],[
Q('Which umbrella belongs to Awen?','哪把伞是阿文的？',[('The blue umbrella by the door','门边的蓝伞'),('The black umbrella in the bag','包里的黑伞'),('Neither umbrella','两把都不是')],'蓝伞是我的，我放在那里让它干一干。','Awen’s 我的 refers to Awen, distinguishing the blue umbrella from Aqing’s black one.','阿文说蓝伞是“我的”，指阿文自己的伞。',True),
Q('Where is Aqing’s umbrella?','阿青的伞在哪里？',[('In the bag','在包里'),('By the door','在门边'),('Outside','在外面')],'我的伞在包里，是黑色的。','Aqing says the black umbrella is in the bag.','阿青说自己的黑伞在包里。'),
Q('Why need Aqing not open an umbrella outside?','阿青出去为什么不用打开伞？',[('The rain has stopped','已经不下雨了'),('The umbrella is too small','伞太小'),('Awen will drive','阿文会开车')],'外面已经不下雨了','Awen reports that it is no longer raining.','阿文说外面已经不下雨了。')])
add('e000001','s000001',['p000001'],('Sharing a kitchen task','一起做饭'),[
('阿东','小许，我洗菜，你做饭，好吗？菜已经放在水里了。'),('小许','好。不过米还没洗，你先帮我拿一下米。我做饭的时候，你可以把菜放到盘子里。')],[
Q('Who offers to wash the vegetables?','谁提出洗菜？',[('Adong','阿东'),('Xiaoxu','小许'),('Neither person','两个人都没有')],'小许，我洗菜，你做饭，好吗？','Adong’s 我 assigns the vegetable-washing task to Adong.','阿东说“我洗菜”，表示阿东洗菜。',True),
Q('What is not yet washed?','什么还没洗？',[('The rice','米'),('The plate','盘子'),('The table','桌子')],'不过米还没洗','Xiaoxu says the rice still needs washing.','小许说米还没洗。'),
Q('What should Adong bring first?','阿东先要拿什么？',[('The rice','米'),('A bowl of cooked rice','一碗饭'),('A cup of water','一杯水')],'你先帮我拿一下米。','The first request is to bring the rice.','小许先请阿东拿米。')],glosses=[{'surface':'把','gloss':'marks the object affected by the action','reason':'construction exception requiring review'}])
add('e000001','s000001',['p000002'],('Meeting after work','下班见面'),[
('小叶','小吴，下班以后在门口等我一下。我的工作还差五分钟。'),('小吴','没问题，我先下楼买两杯水。你不用着急，做完再下来，我们一起走去车站。')],[
Q('Who asks to be waited for?','谁请对方等一下？',[('Xiaoye','小叶'),('Xiaowu','小吴'),('A person at the station','车站的人')],'小吴，下班以后在门口等我一下。','Xiaoye’s 我 is the person Xiaowu is asked to wait for.','小叶说“等我”，是请小吴等小叶。',True),
Q('About how much work remains?','工作大约还要多久？',[('Five minutes','五分钟'),('Half an hour','半小时'),('An hour','一小时')],'我的工作还差五分钟。','Xiaoye estimates five more minutes.','小叶说还差五分钟。'),
Q('How will they go to the station?','他们怎么去车站？',[('Walk together','一起走去'),('Take a taxi','坐出租车'),('Ride separate bikes','各自骑车')],'我们一起走去车站。','Xiaowu proposes walking there together.','小吴说一起走去车站。')])
add('e000001','s000001',['p000003'],('A notebook mix-up','拿错本子'),[
('阿梅','小陆，你拿的本子是我的，里面写着我的名字。你的本子在椅子上。'),('小陆','对不起，两个本子都是绿色的，我拿错了。你的字很小，我刚才没看清楚。')],[
Q('Who owns the notebook Xiaolu picked up?','小陆拿的本子是谁的？',[('Amei','阿梅'),('Xiaolu','小陆'),('Their teacher','他们的老师')],'你拿的本子是我的','Amei’s 我的 identifies Amei as its owner.','阿梅说本子是“我的”，指阿梅的本子。',True),
Q('Where is Xiaolu’s notebook?','小陆的本子在哪里？',[('On the chair','在椅子上'),('In the bag','在包里'),('At home','在家里')],'你的本子在椅子上。','Amei points Xiaolu to the chair.','阿梅说小陆的本子在椅子上。'),
Q('What made the two notebooks easy to confuse?','为什么容易拿错？',[('Both are green','两个都是绿色的'),('Neither has a name','两个都没名字'),('Both are closed in a box','两个都放在盒子里')],'两个本子都是绿色的','The notebooks share the same color.','两个本子都是绿色的。')])
add('e000001','s000001',['p000001'],('Taking turns on a trip','路上轮流开车'),[
('小赵','小何，你已经开了很久，休息一下吧。下面这段路我来开。'),('小何','好，我有一点累了。我们先在前面停车，换好座位再走，不用赶时间。')],[
Q('Who will drive the next part?','接下来谁开车？',[('Xiaozhao','小赵'),('Xiaohe','小何'),('A third friend','另一个朋友')],'下面这段路我来开。','Xiaozhao’s 我 means Xiaozhao will take over.','小赵说“我来开”，表示小赵接着开。',True),
Q('Why is a change suggested?','为什么提出换人？',[('Xiaohe has driven for a long time','小何已经开了很久'),('Xiaozhao cannot find the way','小赵找不到路'),('The car needs fuel','车需要加油')],'你已经开了很久，休息一下吧。','Xiaozhao suggests a break after long driving.','小赵觉得小何开了很久，需要休息。'),
Q('What will they do before switching seats?','换座位以前先做什么？',[('Stop the car ahead','先在前面停车'),('Go faster','开快一点'),('Buy tickets','买票')],'我们先在前面停车','They plan to park before changing seats.','他们先停车，再换座位。')])
add('e000001','s000001',['p000002'],('Practising a song','练习唱歌'),[
('阿宁','小白，我总是唱错最后一句。你能听我唱一遍吗？'),('小白','可以。我们先不放音乐，你慢慢唱。我听完以后再告诉你哪里需要改，不会中间打断你。')],[
Q('Whose singing will Xiaobai listen to?','小白要听谁唱歌？',[('Aning’s','阿宁的'),('Xiaobai’s own recording','小白自己的录音'),('A teacher’s','老师的')],'你能听我唱一遍吗？','Aning asks Xiaobai to listen to Aning singing; 我 refers to Aning.','阿宁说“听我唱”，这里的“我”是阿宁。',True),
Q('Which part is difficult for Aning?','阿宁哪里总唱错？',[('The final line','最后一句'),('The first word','第一个字'),('The whole song title','整个歌名')],'我总是唱错最后一句。','Aning identifies the last line as the problem.','阿宁说最后一句总唱错。'),
Q('When will Xiaobai offer suggestions?','小白什么时候提建议？',[('After listening to the whole attempt','听完以后'),('During every line','每句中间'),('Before Aning starts','阿宁开始以前')],'我听完以后再告诉你哪里需要改','Xiaobai will listen first, then comment.','小白听完以后才说哪里需要改。')])
add('e000001','s000001',['p000003'],('A borrowed bicycle','借来的自行车'),[
('小方','这不是我的车，是小胡借给我的。我的车坏了，还在店里。'),('小孙','那你今天骑慢一点吧。小胡的车比你的大，座位也高，先看看坐着合不合适。')],[
Q('Whose own bicycle is at the shop?','谁自己的车在店里？',[('Xiaofang’s','小方的'),('Xiaohu’s','小胡的'),('Xiaosun’s','小孙的')],'我的车坏了，还在店里。','Xiaofang’s 我的 refers to Xiaofang’s broken bicycle.','小方说“我的车”，指小方自己的车。',True),
Q('Who lent the bicycle being used?','现在用的车是谁借的？',[('Xiaohu','小胡'),('Xiaosun','小孙'),('The shop worker','店员')],'是小胡借给我的','Xiaofang says Xiaohu lent this bicycle.','小方说这辆车是小胡借给自己的。'),
Q('What does Xiaosun suggest checking?','小孙建议先检查什么？',[('Whether the high seat is suitable','高座位坐着是否合适'),('Whether the basket is full','车筐是不是满了'),('Whether the shop is open','店是不是开着')],'座位也高，先看看坐着合不合适。','The seat is higher, so comfort and suitability should be checked.','座位比较高，要先看看坐着合不合适。')])
add('e000001','s000001',['p000001'],('Who carries the bags?','谁拿袋子'),[
('小陶','小马，这两个袋子有点重。我拿大的，你拿小的吧。'),('小马','谢谢，不过大袋子里都是面包，看着大，其实很轻。小袋子里是书，我也拿得动，我们走吧。')],[
Q('Who proposes carrying the large bag?','谁提出拿大袋子？',[('Xiaotao','小陶'),('Xiaoma','小马'),('Both together','两个人一起')],'我拿大的，你拿小的吧。','Xiaotao’s 我 assigns the large bag to Xiaotao.','小陶说“我拿大的”，表示自己拿大袋子。',True),
Q('Why is the large bag actually light?','大袋子为什么其实很轻？',[('It contains bread','里面是面包'),('It is empty','里面是空的'),('It contains paper cups','里面是纸杯')],'大袋子里都是面包，看着大，其实很轻。','Bread fills the bag without making it heavy.','袋子里是面包，虽然大，但很轻。'),
Q('What is in the small bag?','小袋子里是什么？',[('Books','书'),('Bread','面包'),('Clothes','衣服')],'小袋子里是书','Xiaoma says the small bag holds books.','小马说小袋子里是书。')])
add('e000001','s000001',['p000002'],('A photo outside','在外面拍照'),[
('阿兰','小夏，请帮我拍张照片吧。后面那棵树很好看，我想站在树旁边。'),('小夏','好，你往左边走一点。现在人和树都能拍进去。我拍两张，你回去再选喜欢的。')],[
Q('Who wants to be in the photo?','谁想出现在照片里？',[('Alan','阿兰'),('Xiaoxia','小夏'),('Both people together','两个人一起')],'请帮我拍张照片吧。','Alan asks Xiaoxia to photograph Alan; 我 refers to the requester.','阿兰请小夏帮“我”拍照，指给阿兰拍。',True),
Q('Where does Alan want to stand?','阿兰想站在哪里？',[('Beside the tree','树旁边'),('Behind Xiaoxia','小夏后面'),('Inside a shop','店里')],'我想站在树旁边。','Alan chooses a position next to the tree.','阿兰想站在树旁边。'),
Q('Why will Xiaoxia take two pictures?','小夏为什么拍两张？',[('So Alan can choose one later','让阿兰回去再选'),('The first one was lost','第一张丢了'),('There are two trees','有两棵树')],'我拍两张，你回去再选喜欢的。','Two pictures give Alan a choice afterwards.','拍两张是为了让阿兰以后选喜欢的。')])
add('e000001','s000001',['p000003'],('Seats for a film','看电影的座位'),[
('小杜','小罗，我的票是五排六号，你的是五排八号。我们中间还有一个座位。'),('小罗','没关系，我们按票坐吧。电影开始以后就不说话了，看完再一起聊，不一定要坐在旁边。')],[
Q('Who has seat six in row five?','谁的座位是五排六号？',[('Xiaodu','小杜'),('Xiaoluo','小罗'),('Neither person','两个人都不是')],'我的票是五排六号','Xiaodu’s 我的 refers to Xiaodu’s ticket.','小杜说“我的票”，指小杜自己的票。',True),
Q('How many seats are between their seats?','他们中间隔着几个座位？',[('One','一个'),('Two','两个'),('None','没有')],'我们中间还有一个座位。','Xiaodu says there is one intervening seat.','小杜说中间还有一个座位。'),
Q('When do they plan to discuss the film?','他们打算什么时候聊电影？',[('After watching it','看完以后'),('During the film','电影中间'),('Before buying tickets','买票以前')],'看完再一起聊','Xiaoluo suggests talking after the film.','小罗建议看完再聊。')])
# 你: who is addressed and whose property is meant.
add('e000002','s000002',['p000004'],('A swimming invitation','约着游泳'),[
('小孟','小安，你会游泳吗？周末我想去游泳，不想一个人去。'),('小安','我会一点，但是游得不快。我们去浅一点的地方吧。我先问问那里周末开不开门，再告诉你。')],[
Q('Who is being asked about swimming ability?','谁被问到会不会游泳？',[('Xiaoan','小安'),('Xiaomeng','小孟'),('A worker at the pool','游泳馆的工作人员')],'小安，你会游泳吗？','Xiaomeng addresses Xiaoan with 你.','小孟对小安说“你”，是在问小安。',True),
Q('How does Xiaoan describe their swimming?','小安觉得自己游得怎么样？',[('Can swim a little, but not fast','会一点，但不快'),('Very fast','很快'),('Cannot swim at all','完全不会')],'我会一点，但是游得不快。','Xiaoan can swim somewhat but slowly.','小安会一点，但是游得不快。'),
Q('What will Xiaoan check first?','小安先要问什么？',[('Whether the place opens on weekends','周末开不开门'),('Whether Xiaomeng owns a bike','小孟有没有自行车'),('Whether it will rain tonight','今晚会不会下雨')],'我先问问那里周末开不开门','Xiaoan will check weekend opening.','小安先问那里周末开不开门。')])
add('e000002','s000002',['p000005'],('A cup on the desk','桌上的杯子'),[
('阿华','阿敏，你的杯子怎么放在我桌上了？里面的水还很热。'),('阿敏','刚才我的桌子在擦，我就先放到你那边了。等水凉一点我再拿走，免得一不小心碰到手。')],[
Q('Whose cup is on Ahua’s desk?','阿华桌上是谁的杯子？',[('Amin’s','阿敏的'),('Ahua’s','阿华的'),('The cleaner’s','打扫人的')],'阿敏，你的杯子怎么放在我桌上了？','Ahua’s 你的 refers to Amin’s cup.','阿华对阿敏说“你的杯子”，指阿敏的。',True),
Q('Why was the cup moved?','为什么把杯子放过去？',[('Amin’s desk was being wiped','阿敏的桌子在擦'),('Ahua asked for water','阿华要喝水'),('The cup was empty','杯子空了')],'刚才我的桌子在擦','Amin’s own desk was being cleaned.','阿敏自己的桌子正在擦。'),
Q('When will Amin move it again?','阿敏什么时候再拿走杯子？',[('When the water is cooler','水凉一点以后'),('After lunch tomorrow','明天午饭后'),('As soon as it is refilled','加满水以后')],'等水凉一点我再拿走','Amin waits for the water to cool.','阿敏等水凉一点再拿走。')])
add('e000002','s000002',['p000004'],('Waiting for a bus','等车'),[
('小董','小齐，你先上车吧，我还在买票。车上人不多，应该有座位。'),('小齐','好，我在车门旁边等你。你的包先给我拿着，这样你拿钱方便一点。我不会往里面走太远。')],[
Q('Who is asked to board first?','谁被请先上车？',[('Xiaoqi','小齐'),('Xiaodong','小董'),('The ticket seller','卖票的人')],'小齐，你先上车吧','Xiaodong uses 你 to ask Xiaoqi to board.','小董对小齐说“你先上车”。',True),
Q('What is Xiaodong still doing?','小董还在做什么？',[('Buying a ticket','买票'),('Looking for the bus','找车'),('Eating breakfast','吃早饭')],'我还在买票。','Xiaodong has not finished buying a ticket.','小董还在买票。'),
Q('Why will Xiaoqi carry the bag?','小齐为什么帮忙拿包？',[('To make getting money easier','方便小董拿钱'),('To take it home alone','自己带回家'),('To sell it','把包卖掉')],'这样你拿钱方便一点','Holding the bag frees Xiaodong’s hands.','拿着包能让小董更方便拿钱。')])
add('e000002','s000002',['p000005'],('Returning a book','还书'),[
('小文','小余，你的书我看完了，今天带来还给你。里面的纸条我没有拿出来。'),('小余','谢谢，那张纸上写着我想再看的几页。你觉得这本书怎么样？有空我们可以聊聊最后一章。')],[
Q('Who owns the book being returned?','还回来的书是谁的？',[('Xiaoyu’s','小余的'),('Xiaowen’s','小文的'),('A library’s','图书馆的')],'小余，你的书我看完了','Xiaowen addresses Xiaoyu and calls it 你的书.','小文对小余说“你的书”，指小余的书。',True),
Q('What was left inside the book?','书里留下了什么？',[('A note','纸条'),('A ticket','车票'),('Money','钱')],'里面的纸条我没有拿出来。','Xiaowen left the note in place.','小文没有拿出书里的纸条。'),
Q('Which part might they discuss?','他们有空可能聊哪一部分？',[('The last chapter','最后一章'),('Only the title','只聊书名'),('The first page only','只聊第一页')],'有空我们可以聊聊最后一章。','Xiaoyu proposes discussing the last chapter.','小余提出聊聊最后一章。')])
add('e000002','s000002',['p000004'],('At a shared rehearsal','排练时'),[
('阿杰','小云，这一次你先说，我等你说完再开始。昨天我们一起说，大家没听清。'),('小云','好，那我说完就看你一下。你看到我点头，再说下一句，这样就不会抢在一起了。')],[
Q('Who should speak first this time?','这次谁先说？',[('Xiaoyun','小云'),('Ajie','阿杰'),('The audience','观众')],'小云，这一次你先说','Ajie directs 你 to Xiaoyun.','阿杰对小云说“你先说”。',True),
Q('What went wrong yesterday?','昨天出了什么问题？',[('They spoke at the same time','他们一起说话'),('Nobody spoke','谁也没说话'),('The room was empty','屋里没人')],'昨天我们一起说，大家没听清。','Overlapping speech made them hard to hear.','两个人一起说，大家没听清。'),
Q('What signal will Xiaoyun give?','小云会给什么信号？',[('A nod','点头'),('A phone call','打电话'),('A clap','拍手')],'你看到我点头，再说下一句','Xiaoyun tells Ajie to wait for a nod.','小云让阿杰看到点头再说。')])
add('e000002','s000002',['p000005'],('A scarf in the hallway','走廊里的围巾'),[
('小苏','小唐，你的围巾掉在门口了，我刚捡起来。是那条灰色的，对吧？'),('小唐','对，我出来时没注意。谢谢你，不然等到外面冷了才发现。我先放进包里，回去再戴。')],[
Q('Whose scarf was found?','捡到的是谁的围巾？',[('Xiaotang’s','小唐的'),('Xiaosu’s','小苏的'),('A stranger’s','陌生人的')],'小唐，你的围巾掉在门口了','Xiaosu uses 你的 for Xiaotang’s scarf.','小苏对小唐说“你的围巾”，指小唐的。',True),
Q('Where was the scarf?','围巾在哪里？',[('By the entrance','门口'),('On a bus','公交车上'),('In a classroom drawer','教室抽屉里')],'掉在门口了，我刚捡起来。','Xiaosu found it at the entrance.','小苏在门口捡起了围巾。'),
Q('What will Xiaotang do with it now?','小唐现在把围巾放哪里？',[('In the bag','包里'),('Around the neck immediately','马上围在脖子上'),('On the floor','地上')],'我先放进包里，回去再戴。','Xiaotang will put it in the bag first.','小唐先把围巾放进包里。')])
add('e000002','s000002',['p000004'],('Choosing a quiet place','选个安静地方'),[
('小江','小田，你要打电话的话，可以去小房间。我们在这里收东西，声音会有点大。'),('小田','好，我只要五分钟。打完电话我就回来帮忙，小房间的门我会轻轻关上，不影响别人。')],[
Q('Who is offered the small room for a call?','谁可以去小房间打电话？',[('Xiaotian','小田'),('Xiaojiang','小江'),('Everyone together','所有人一起')],'小田，你要打电话的话，可以去小房间。','Xiaojiang addresses Xiaotian with 你.','小江对小田说“你”，是在给小田提建议。',True),
Q('Why might the current room be noisy?','这里为什么可能有点吵？',[('People are putting things away','有人在收东西'),('A band is practising','乐队在练习'),('A phone keeps ringing','电话一直响')],'我们在这里收东西，声音会有点大。','Packing things will make noise.','大家收东西会有声音。'),
Q('What will Xiaotian do after the call?','小田打完电话做什么？',[('Return to help','回来帮忙'),('Go straight home','直接回家'),('Stay in the room to sleep','留在小房间睡觉')],'打完电话我就回来帮忙','Xiaotian promises to return and help.','小田说打完电话就回来帮忙。')])
add('e000002','s000002',['p000005'],('A missing charger','找充电器'),[
('阿玲','阿松，你的充电器是不是白色的？沙发旁边有一个，黑色的那个是我的。'),('阿松','对，白色的是我的。我早上给手机充电，忘了收起来。等我回家再拿，你先放在桌上就行。')],[
Q('Whose charger is white?','白色充电器是谁的？',[('Asong’s','阿松的'),('Aling’s','阿玲的'),('Both people share it','两个人共用的')],'阿松，你的充电器是不是白色的？','Aling asks Asong about Asong’s charger; Asong confirms it.','阿玲说“你的充电器”指阿松的，阿松随后确认了。',True),
Q('Where is the white charger now?','白色充电器现在在哪里？',[('Beside the sofa','沙发旁边'),('In a shop','店里'),('In Asong’s pocket','阿松口袋里')],'沙发旁边有一个','Aling reports one beside the sofa.','阿玲说沙发旁边有一个。'),
Q('Where should Aling put it?','阿玲应该把它放在哪里？',[('On the table','桌上'),('Outside the door','门外'),('Inside the fridge','冰箱里')],'你先放在桌上就行。','Asong asks for it to be left on the table.','阿松说先放在桌上就行。')])
add('e000002','s000002',['p000004'],('Making space at a table','桌边让个位置'),[
('小冯','小高，你往里面坐一点好吗？小雨等会儿也来，我们给她留个地方。'),('小高','没问题，我把包放到椅子下面。这样她来了就能坐下，不用再搬桌子，大家吃饭也方便。')],[
Q('Who is asked to move inward?','谁被请往里面坐一点？',[('Xiaogao','小高'),('Xiaofeng','小冯'),('Xiaoyu','小雨')],'小高，你往里面坐一点好吗？','Xiaofeng’s 你 addresses Xiaogao.','小冯对小高说“你”，请小高挪位置。',True),
Q('Why do they need more room?','为什么需要留地方？',[('Xiaoyu will join them','小雨也会来'),('They want a second table','他们想多放一张桌子'),('They are leaving','他们要走了')],'小雨等会儿也来，我们给她留个地方。','They are making room for Xiaoyu.','他们给等会儿来的小雨留位置。'),
Q('Where will Xiaogao put the bag?','小高把包放哪里？',[('Under the chair','椅子下面'),('On the food','饭菜上面'),('Outside the window','窗外')],'我把包放到椅子下面。','Xiaogao moves the bag below the chair.','小高把包放到椅子下面。')],glosses=[{'surface':'把','gloss':'marks an object being moved','reason':'construction exception requiring review'}])
add('e000002','s000002',['p000005'],('Checking a drawing','看一张画'),[
('小竹','小禾，你的画里为什么没有门？房子和窗户都有了。'),('小禾','门在另一边，从这里看不到。我画的是房子后面，不是前面。你看，旁边还有一条小路通到前面。')],[
Q('Who made the drawing being discussed?','他们在讨论谁的画？',[('Xiaohe’s','小禾的'),('Xiaozhu’s','小竹的'),('A teacher’s','老师的')],'小禾，你的画里为什么没有门？','Xiaozhu’s 你的 identifies the drawing as Xiaohe’s.','小竹说“你的画”，指小禾的画。',True),
Q('Why is no door visible?','为什么看不到门？',[('The picture shows the back of the house','画的是房子后面'),('The house has no entrance','房子没有入口'),('The drawing is unfinished','画还没画完')],'我画的是房子后面，不是前面。','The doorway is on the other side.','画的是后面，门在另一边。'),
Q('What leads to the front?','什么通到前面？',[('A small path','一条小路'),('A river','一条河'),('A staircase inside','里面的楼梯')],'旁边还有一条小路通到前面。','A path runs around to the front.','旁边的小路通到前面。')])
add('e000002','s000002',['p000004'],('Helping with a package','帮忙拿包裹'),[
('阿勇','阿平，你现在在家吗？楼下有我的包裹，可是我还在路上。'),('阿平','我在。你把号码发给我，我下楼帮你拿。包裹要是不重，我先带上来，放在门边等你回来。')],[
Q('Who is being asked whether they are home?','谁被问到在不在家？',[('Aping','阿平'),('Ayong','阿勇'),('The delivery worker','送货员')],'阿平，你现在在家吗？','Ayong addresses Aping with 你.','阿勇对阿平说“你”，是在问阿平。',True),
Q('Where is Ayong?','阿勇在哪里？',[('Still on the way','还在路上'),('Already downstairs','已经在楼下'),('In the kitchen','在厨房')],'可是我还在路上。','Ayong has not arrived home.','阿勇还在路上，没到家。'),
Q('What information does Aping request?','阿平要什么信息？',[('The collection number','取件号码'),('The price of the package','包裹的价格'),('Tomorrow’s weather','明天的天气')],'你把号码发给我','Aping asks Ayong to send the number needed to collect it.','阿平请阿勇发号码，方便取包裹。')])
add('e000002','s000002',['p000004','p000005'],('Sharing a desk lamp','借用台灯'),[
('小程','小蓝，你的灯能借我用一会儿吗？我这边太暗，看不清书上的字。'),('小蓝','可以，你拿过去吧。我现在不看书，用不上。等你看完放回来就好，不用急着还我。')],[
Q('Whose lamp does Xiaocheng want to borrow?','小程想借谁的灯？',[('Xiaolan’s','小蓝的'),('Xiaocheng’s own lamp','小程自己的'),('A neighbor’s','邻居的')],'小蓝，你的灯能借我用一会儿吗？','Xiaocheng uses 你的 to refer to Xiaolan’s lamp.','小程对小蓝说“你的灯”，指小蓝的灯。',True),
Q('Why is the lamp needed?','为什么需要借灯？',[('It is too dark to read clearly','太暗，看不清字'),('The room is too cold','房间太冷'),('The book needs drying','书需要晾干')],'我这边太暗，看不清书上的字。','Xiaocheng needs better light for reading.','小程需要灯来看清书上的字。'),
Q('When should it be returned?','灯什么时候还？',[('After Xiaocheng finishes reading','小程看完书以后'),('Immediately','马上'),('After buying a new book','买新书以后')],'等你看完放回来就好','Xiaolan allows the lamp to remain until reading is finished.','小蓝说看完再放回来就好。')])
# 今天, calendar-day use: each time reference stays local to the fictional utterance.
add('e000003','s000003',['p000006'],('A shop visit','去店里'),[
('小康','我们明天去那家店，好不好？'),('小莲','明天店里不开门，今天去吧。现在还早，我们吃完午饭再出门，买好东西还能在附近走一走，不用着急回来。')],[
Q('When does Xiaolian suggest going to the shop?','小莲建议哪天去店里？',[('The day of this conversation','说话的这一天'),('The following day','第二天'),('Two days later','两天以后')],'明天店里不开门，今天去吧。','今天 selects the current day instead of tomorrow.','“今天”是说话的这一天，不是明天。',True),
Q('Why not go tomorrow?','为什么不明天去？',[('The shop will be closed','店不开门'),('They have no money','他们没钱'),('They do not like the shop','他们不喜欢这家店')],'明天店里不开门','Xiaolian says the shop is closed tomorrow.','小莲说明天店里不开门。'),
Q('What will they do before leaving?','出门前先做什么？',[('Eat lunch','吃午饭'),('Take a train','坐火车'),('Buy things','买东西')],'我们吃完午饭再出门','They will leave after lunch.','他们吃完午饭再出门。')])
add('e000003','s000003',['p000006'],('Finishing a report','写完报告'),[
('阿芬','这份报告今天要交吗？我还想再检查一次。'),('阿光','不用，后天上午才交。今天先把数字看一遍，明天再读文字，慢慢检查比急着交上去好。')],[
Q('What is planned for today?','今天计划做什么？',[('Check the numbers','检查数字'),('Submit the report','交报告'),('Print all the copies','打印所有份数')],'今天先把数字看一遍','今天 places number-checking on the current day.','“今天”把检查数字安排在说话当天。',True),
Q('When is the report due?','报告什么时候交？',[('The morning after tomorrow','后天上午'),('This afternoon','今天下午'),('Next month','下个月')],'后天上午才交。','The deadline is the morning after tomorrow.','阿光说后天上午才交。'),
Q('Why split the checks across days?','为什么分开检查？',[('To check carefully instead of rushing','为了仔细检查，不急着交'),('The report is lost','报告丢了'),('Nobody can read it','谁都看不懂')],'慢慢检查比急着交上去好。','A careful review is preferred to rushed submission.','阿光觉得仔细检查比急着交好。')])
add('e000003','s000003',['p000006'],('A birthday meal','生日吃饭'),[
('小晴','今天是阿乐的生日，我们晚上一起吃饭吧。我已经问过他，他六点以后有空。'),('小森','好，我下班就过去。蛋糕不用买太大，我们只有三个人，吃不完就浪费了。')],[
Q('When is Ale’s birthday relative to this conversation?','阿乐的生日和这次说话是什么关系？',[('It is on the same day','就在说话这一天'),('It was yesterday','是昨天'),('It will be next week','是下星期')],'今天是阿乐的生日','今天 identifies the same calendar day as the conversation.','“今天”表示生日就在说话的这一天。',True),
Q('When is Ale free?','阿乐几点以后有空？',[('After six','六点以后'),('After three','三点以后'),('After ten','十点以后')],'他六点以后有空。','Xiaoqing says Ale is free after six.','小晴说阿乐六点以后有空。'),
Q('Why choose a small cake?','为什么蛋糕不用太大？',[('Only three people will eat it','只有三个人吃'),('Ale dislikes cake','阿乐不喜欢蛋糕'),('The shop sells only small cakes','店里只有小蛋糕')],'我们只有三个人，吃不完就浪费了。','With only three people, a large cake may be wasted.','只有三个人，大蛋糕可能吃不完。')])
add('e000003','s000003',['p000006'],('A library return','还图书'),[
('小牧','这些书今天就要还了，我差点忘记。你可以陪我去图书馆吗？'),('小河','可以，我正好也想借本书。我们带上袋子，外面有点下雨，别让书淋湿了。')],[
Q('When must Xiaomu return the books?','小牧什么时候要还书？',[('On the day they are speaking','说话当天'),('Tomorrow evening','明天晚上'),('Next weekend','下个周末')],'这些书今天就要还了','今天 marks the return as due on the current day.','“今天”表示这些书说话当天就要还。',True),
Q('Why does Xiaohe also want to go?','小河为什么也想去？',[('To borrow a book','想借本书'),('To meet a teacher','想见老师'),('To work there','要在那里上班')],'我正好也想借本书。','Xiaohe wants to borrow a book.','小河也想借一本书。'),
Q('Why take a bag?','为什么带袋子？',[('To keep rain off the books','不让书被雨淋湿'),('To carry lunch','装午饭'),('To hide the books','把书藏起来')],'外面有点下雨，别让书淋湿了。','The bag protects the books from rain.','带袋子是为了不让书淋湿。')])
add('e000003','s000003',['p000006'],('Choosing when to wash clothes','什么时候洗衣服'),[
('阿桃','今天太阳很好，我想洗床单，昨天洗的衣服已经干了。'),('阿亮','那我把阳台空出来。我的衣服明天再洗，先让床单晒一晒，晚上睡觉时就能用了。')],[
Q('When does Atao want to wash the sheet?','阿桃想什么时候洗床单？',[('Today, while it is sunny','今天，趁有太阳'),('Yesterday','昨天'),('Tomorrow night','明天晚上')],'今天太阳很好，我想洗床单','今天 links the washing plan to the present sunny day.','“今天”把洗床单的计划放在当前这个晴天。',True),
Q('What has already dried?','什么已经干了？',[('Yesterday’s washing','昨天洗的衣服'),('The sheet','床单'),('The balcony floor','阳台地面')],'昨天洗的衣服已经干了。','The clothes washed yesterday are dry.','昨天洗的衣服已经干了。'),
Q('What will Aliang do first?','阿亮先做什么？',[('Clear the balcony','把阳台空出来'),('Wash all the clothes','把衣服都洗了'),('Go to sleep','去睡觉')],'那我把阳台空出来。','Aliang will free space for drying the sheet.','阿亮先把阳台空出来，方便晒床单。')])
add('e000003','s000003',['p000006'],('A changed appointment','改时间'),[
('小冬','我们不是明天下午见吗？你怎么今天就来了？'),('小青','对不起，我记错日子了。你今天有事就先忙，我去附近看书。明天还是原来的时间，我不会再弄错了。')],[
Q('When has Xiaoqing arrived?','小青哪天来了？',[('Today, one day before the plan','今天，比约好的早一天'),('Tomorrow, as planned','明天，和约好的一样'),('A week after the plan','比约好的晚一星期')],'你怎么今天就来了？','今天 contrasts the arrival day with the planned tomorrow.','“今天”与约好的“明天”相对，说明来早了一天。',True),
Q('Why did Xiaoqing arrive early?','小青为什么来早了？',[('The date was remembered incorrectly','记错日子了'),('The meeting was cancelled','见面取消了'),('Xiaodong called earlier','小冬提前打电话了')],'我记错日子了。','Xiaoqing admits a date mistake.','小青说自己记错了日子。'),
Q('Will the original meeting time change?','原来约好的时间会变吗？',[('No, it stays the same tomorrow','不会，明天还是原来的时间'),('Yes, it moves to tonight','会，改到今晚'),('They have not discussed it','他们没说')],'明天还是原来的时间','The original time remains in place.','小青说“明天还是原来的时间”。')])
# 今天, broader present period. Fictional speakers describe only their own situation.
add('e000003','s000004',['p000007'],('Looking back at a small shop','回顾一家小店'),[
('店主','十年前，这家小店只有我一个人。今天，我们已经有五个同事，大家分工合作。这些变化花了很多年，不是一天两天就能做好的。店变了，我还想保持原来的认真。')],[
Q('What does 今天 mean in this message?','这段话里的“今天”是什么意思？',[('The shop’s current stage','小店现在这个阶段'),('Only the hours before lunch','只指午饭前的几个小时'),('Ten years ago','十年前')],'十年前，这家小店只有我一个人。今天，我们已经有五个同事，大家分工合作。','The contrast between ten years ago and current staffing makes 今天 refer to the present stage.','十年前与现在的人员情况形成对比，“今天”指现阶段。',True),
Q('How many people worked there ten years ago?','十年前有几个人在店里做事？',[('One','一个'),('Five','五个'),('Ten','十个')],'十年前，这家小店只有我一个人。','The owner worked alone then.','店主说十年前只有自己一个人。'),
Q('What does the owner want to retain?','店主想保留什么？',[('The original care in the work','原来的认真'),('Only one worker','只留一个人'),('The old opening date','原来的开店日期')],'店变了，我还想保持原来的认真。','The owner wants continued care despite growth.','店变大了，店主还想保持认真。')])
add('e000003','s000004',['p000007'],('A learning journey','学习经历'),[
('学员','刚开始学中文时，我只会说自己的名字。今天，我能和朋友聊一会儿了。这不是一天里突然发生的变化，而是半年练习的结果。以后我还想学会讲更长的故事。')],[
Q('Does 今天 here mean only one calendar day?','这里的“今天”只指某一天吗？',[('No, it describes the learner’s current ability','不是，指学习者现阶段的能力'),('Yes, only the first day of study','是，只指开始学习的第一天'),('It means tomorrow’s class','指明天的课')],'这不是一天里突然发生的变化，而是半年练习的结果。','今天 contrasts an earlier stage with the current learning stage.','“今天”是在对比学习初期和现在的阶段。',True),
Q('What could the learner say at the beginning?','刚开始能说什么？',[('Their own name','自己的名字'),('Long stories','长故事'),('Everything friends said','朋友说的所有话')],'我只会说自己的名字。','At first, only the learner’s name was available.','学习者一开始只会说自己的名字。'),
Q('What is the next goal?','以后的目标是什么？',[('Telling longer stories','讲更长的故事'),('Stopping practice','停止练习'),('Changing their name','改名字')],'以后我还想学会讲更长的故事。','Longer storytelling is the stated next goal.','学习者说以后想讲更长的故事。')])
add('e000003','s000004',['p000007'],('A family garden over time','家里小园子的变化'),[
('阿玉','小时候，我家的小园子只有几盆花。今天，家人一起照顾它，里面还有菜和小树。这些变化慢慢发生，家人都花了不少心思。每个人都有自己负责的一块地方。')],[
Q('Which contrast does 今天 establish?','“今天”在对比什么？',[('Childhood and the present stage','小时候和现在的阶段'),('This morning and this evening','今天早上和晚上'),('Two plans for tomorrow','明天的两个计划')],'小时候，我家的小园子只有几盆花。今天，家人一起照顾它，里面还有菜和小树。','The comparison spans years, so 今天 means the present period.','对比的是这些年的变化，因此“今天”指现阶段。',True),
Q('What did the garden contain in childhood?','小时候园子里有什么？',[('A few pots of flowers','几盆花'),('Many large trees','很多大树'),('Only vegetables','只有菜')],'小时候，我家的小园子只有几盆花。','Ayu recalls just a few flowerpots.','阿玉说小时候只有几盆花。'),
Q('How is the work organized now?','现在怎么分工？',[('Each person cares for an area','每个人负责一块地方'),('One neighbor does everything','一个邻居全做'),('No one looks after it','没有人照顾')],'每个人都有自己负责的一块地方。','Each family member has a defined area.','每个人都有自己负责的地方。')])
add('e000003','s000004',['p000007'],('A music group’s progress','乐队的进步'),[
('成员','三年前，我们这个小乐队连一首歌都唱不齐。今天，大家已经能一起完成一场小演出了。听众不多，我们也很高兴，因为现在比刚开始时配合得好多了，还会继续练习。')],[
Q('What period does 今天 point to?','这里的“今天”指什么时候？',[('The group’s current stage after years of practice','经过几年练习后的现阶段'),('Only the morning of its first rehearsal','只指第一次练习的早上'),('A future performance','未来的一次演出')],'三年前，我们这个小乐队连一首歌都唱不齐。今天，大家已经能一起完成一场小演出了。','今天 contrasts the present capability with three years earlier.','“今天”把现在的能力与三年前对比。',True),
Q('What was difficult at the start?','刚开始什么很难？',[('Singing one song together in time','把一首歌唱整齐'),('Finding a large audience','找到很多听众'),('Buying tickets','买票')],'连一首歌都唱不齐','The group could not sing a song together properly.','乐队当时连一首歌都唱不齐。'),
Q('Why are they pleased despite a small audience?','听众不多，他们为什么也高兴？',[('They cooperate much better now','现在配合好多了'),('They no longer need practice','不用再练习了'),('They earned a lot of money','赚了很多钱')],'因为现在比刚开始时配合得好多了','Improved coordination is the reason for satisfaction.','他们高兴是因为配合进步了。')])
add('e000003','s000004',['p000007'],('A changed reading habit','阅读习惯的变化'),[
('小薇','以前，我总觉得读书要一次读完才有用。今天，我不这样想了，每晚读几页也很好。我已经这样读了几个月，每晚读一点，心里更轻松。慢慢读，反而记得更清楚。')],[
Q('How should 今天 be understood here?','这里应该怎样理解“今天”？',[('As the speaker’s present outlook','说话人现阶段的看法'),('As a decision made only this morning','仅指今天早上的决定'),('As tomorrow’s reading plan','明天的阅读计划')],'我已经这样读了几个月，每晚读一点，心里更轻松。','The habit has lasted months, so 今天 describes the present stage.','这个习惯已保持几个月，“今天”指现阶段。',True),
Q('What did Xiaowei used to believe?','小薇以前觉得怎样读才有用？',[('Finishing in one sitting','一次读完'),('Reading only the title','只看书名'),('Reading without thinking','不用想就读')],'以前，我总觉得读书要一次读完才有用。','The old belief required finishing at once.','小薇以前觉得要一次读完才有用。'),
Q('What benefit does slower reading bring for Xiaowei?','慢慢读对小薇有什么好处？',[('Remembering more clearly','记得更清楚'),('Never needing a book','不需要书'),('Reading every book in one day','一天读完所有书')],'慢慢读，反而记得更清楚。','Xiaowei reports clearer recall with slower reading.','小薇说慢慢读记得更清楚。')])
add('e000003','s000004',['p000007'],('A group learns to cook','一起学做饭'),[
('组员','刚住到一起时，我们谁也不太会做饭。今天，四个人都能做几道菜了。过去一年，每周学一点，才有现在的进步。周末我们轮流做饭，不再总是从外面买现成的。')],[
Q('What does 今天 contrast with?','“今天”与哪个时期形成对比？',[('When the group first moved in together','刚住到一起的时候'),('Breakfast earlier this morning','今天早上的早饭'),('Next year’s plans','明年的计划')],'刚住到一起时，我们谁也不太会做饭。今天，四个人都能做几道菜了。','今天 marks the current stage after a year of learning.','“今天”指经过一年学习后的现阶段。',True),
Q('How did they improve?','他们怎么进步的？',[('Learning a little every week','每周学一点'),('By changing houses','通过搬家'),('In a single afternoon','只用一个下午')],'过去一年，每周学一点','They learned gradually over a year.','他们在过去一年里每周学一点。'),
Q('What do they do on weekends now?','他们现在周末怎么做饭？',[('Take turns cooking','轮流做饭'),('Always buy prepared meals','总买现成的'),('Never eat at home','从不在家吃')],'周末我们轮流做饭','The group now takes turns cooking.','他们现在周末轮流做饭。')])
# 明天: next-day reference, distinct practical decisions.
add('e000004','s000005',['p000008'],('Picking up a repaired watch','取修好的表'),[
('阿成','我的表修好了吗？我今天下班以后能来拿吗？'),('店员','还差一点，明天上午来吧。我们再检查一下，确认走得准了再给你。你不用白跑，出门前可以先打个电话。')],[
Q('Should Acheng make the planned trip after work today?','阿成今天下班后应该按原计划去取表吗？',[('No; wait until the next morning','不应该，等到第二天上午'),('Yes; it is ready this evening','应该，今天晚上就好了'),('No; the watch cannot be repaired','不应该，表不能修好')],'还差一点，明天上午来吧。','明天 places collection on the day after this conversation.','“明天”表示说话后的第二天。',True),
Q('Why is it not ready now?','现在为什么还不能取？',[('It needs a little more work and checking','还需要一点处理和检查'),('The owner lost the receipt','表主人丢了收据'),('The shop is closed','店已经关了')],'我们再检查一下，确认走得准了再给你。','The shop will check that the watch keeps accurate time.','店里还要确认表走得准。'),
Q('How can Acheng avoid a wasted trip?','阿成怎么避免白跑？',[('Call before leaving','出门前先打电话'),('Arrive before dawn','天亮以前到'),('Ask a neighbor to pay','请邻居付款')],'出门前可以先打个电话。','Calling first confirms readiness.','先打电话能确认是否可以取。')])
add('e000004','s000005',['p000008'],('Preparing for a walk','准备出去走走'),[
('小南','明天我们去河边走走吧。今天我还有些衣服没洗，想先在家收拾。'),('小秋','好，明天早上我来找你。带点水就行，走累了就坐一会儿，不一定要走很远。')],[
Q('Which plan matches Xiaonan’s proposal?','哪个安排符合小南的提议？',[('Household tasks today, river walk the next day','今天做家务，第二天去河边'),('River walk today, washing next week','今天去河边，下周洗衣服'),('Do both immediately','马上把两件事一起做')],'明天我们去河边走走吧。','明天 means the following day.','“明天”是说话这一天的后一天。',True),
Q('Why does Xiaonan want to stay home today?','小南今天为什么想在家？',[('To wash clothes and tidy up','洗衣服、收拾'),('To wait for a doctor','等医生'),('Because the river is closed','因为河边不开放')],'今天我还有些衣服没洗，想先在家收拾。','Xiaonan has household tasks to finish.','小南还有衣服没洗，想先收拾。'),
Q('Must they walk a long distance?','他们一定要走很远吗？',[('No, they can rest when tired','不用，累了可以坐一会儿'),('Yes, they must finish a race','要，他们必须跑完比赛'),('They must not stop','他们不能停下')],'走累了就坐一会儿，不一定要走很远。','The walk is flexible, with rests allowed.','他们可以休息，不一定走很远。')])
add('e000004','s000005',['p000008'],('A lunch order','订午饭'),[
('小岚','明天的午饭你想吃什么？我现在要一起订。今天的饭已经订好了，不能改。'),('小岳','那明天给我订一份面吧，不要辣的。我下午还有事，想吃得快一点，不用等太久。')],[
Q('Will Xiaoyue’s noodle choice change today’s lunch?','小岳选择面条，会改变今天的午饭吗？',[('No; the choice is for the following day','不会，选择的是第二天的饭'),('Yes; today’s order will be replaced','会，今天的饭会换掉'),('No; no lunch will be ordered','不会，因为不再订饭')],'今天的饭已经订好了，不能改。','Today is fixed; 明天 identifies the following day’s meal being chosen.','今天已经订好，正在选择的是“明天”的饭。',True),
Q('What does Xiaoyue request?','小岳要什么？',[('Noodles without spice','不辣的面'),('Spicy rice','辣的米饭'),('Only fruit','只要水果')],'那明天给我订一份面吧，不要辣的。','Xiaoyue orders non-spicy noodles.','小岳想吃不辣的面。'),
Q('Why prefer a quick meal?','为什么想吃快一点？',[('There is something to do in the afternoon','下午还有事'),('The food is free','饭是免费的'),('No chairs are available','没有椅子')],'我下午还有事，想吃得快一点','Xiaoyue has afternoon commitments.','小岳下午有事，所以想吃快一点。')])
add('e000004','s000005',['p000008'],('Bringing a document','带一份材料'),[
('小慧','我把材料忘在家里了，今天没办法给你看。'),('小博','没关系，你明天带来就行。我们后天才开会，还有时间。今晚你先看一下有没有漏页，别急着重新打印。')],[
Q('If Xiaohui brings the document as suggested, will it arrive before the meeting?','小慧按建议带材料，会在开会前带来吗？',[('Yes, one day before the meeting','会，比开会早一天'),('No, one day after the meeting','不会，比开会晚一天'),('It arrives only after the meeting ends','要等会议结束才到')],'你明天带来就行。','明天 permits bringing it on the day after the conversation.','“明天”表示可以第二天带来。',True),
Q('Why is there still time?','为什么还来得及？',[('The meeting is the day after tomorrow','后天才开会'),('The meeting is cancelled','会议取消了'),('The document is not needed','材料不用了')],'我们后天才开会，还有时间。','The meeting is not until the following day after tomorrow.','会议在后天，所以还有时间。'),
Q('What should Xiaohui check tonight?','小慧今晚先检查什么？',[('Whether pages are missing','有没有漏页'),('The office door','办公室的门'),('The train timetable','火车时刻表')],'今晚你先看一下有没有漏页','Xiaobo asks for a missing-page check.','小博请小慧看看有没有漏页。')])
add('e000004','s000005',['p000008'],('Saving a video call','安排视频聊天'),[
('阿月','今天家里有客人，晚上可能比较吵。我们明天再视频，好吗？'),('阿山','好，明天我也有空。你不用一边陪客人一边打电话，我们找个安静的时候，慢慢聊你的旅行。')],[
Q('Does Ayue need to make the video call while the guests are there tonight?','阿月今晚陪客人时还需要视频聊天吗？',[('No, the call can wait until the next day','不用，可以等到第二天'),('Yes, the call must happen tonight','需要，必须今晚聊'),('No, they will never call again','不用，他们以后不再聊了')],'我们明天再视频，好吗？','明天 postpones the call until the next day.','“明天”把视频聊天推迟到第二天。',True),
Q('Why is tonight inconvenient?','今晚为什么不方便？',[('There are guests and it may be noisy','有客人，可能比较吵'),('The phone is lost','手机丢了'),('Ashan refuses to talk','阿山不想聊天')],'今天家里有客人，晚上可能比较吵。','Guests may make the home noisy.','家里有客人，晚上可能比较吵。'),
Q('What do they plan to discuss?','他们准备聊什么？',[('Ayue’s trip','阿月的旅行'),('A broken computer','坏电脑'),('A school exam','学校考试')],'慢慢聊你的旅行。','Ashan suggests discussing Ayue’s travel.','阿山说可以慢慢聊阿月的旅行。')])
add('e000004','s000005',['p000008'],('A new class','第一次上课'),[
('小露','明天是我第一次上这门课，我有点担心找不到教室。'),('小舟','我们一起去吧。我知道那栋楼，明天早一点出门就好。今天晚上先把书放进包里，早上就不会手忙脚乱。')],[
Q('What is the order of the proposed preparation and class?','按建议，准备和上课的顺序是什么？',[('Pack tonight, attend the first class the next day','今晚装好书，第二天第一次上课'),('Attend class tonight, pack the next day','今晚上课，第二天装书'),('Wait a month before packing','等一个月才装书')],'明天是我第一次上这门课','明天 places the first class on the next day.','“明天”表示第一次课在第二天。',True),
Q('What worries Xiaolu?','小露担心什么？',[('Not finding the classroom','找不到教室'),('Having no classmates','没有同学'),('The class being too short','课太短')],'我有点担心找不到教室。','Xiaolu worries about locating the classroom.','小露担心找不到教室。'),
Q('What preparation is suggested tonight?','建议今晚做什么准备？',[('Put the books in the bag','把书放进包里'),('Go to the classroom to sleep','去教室睡觉'),('Return all the books','还掉所有书')],'今天晚上先把书放进包里','Packing tonight makes the morning calmer.','今晚先装好书，早上就不会太忙乱。')])
add('e000004','s000005',['p000008'],('A shared cleaning plan','一起打扫'),[
('小沐','明天上午我们一起打扫房间吧。今天先把不要的纸挑出来。'),('小石','好，我负责地面，你擦桌子。明天中午有人要来，早点开始就不用赶。窗户也打开，让屋里透透气。')],[
Q('Will the room be cleaned before the visitor arrives, if they follow this plan?','按这个计划，会在客人到之前打扫吗？',[('Yes, cleaning is the next morning and the visit is at noon','会，第二天上午打扫，中午客人来'),('No, the visitor comes before cleaning starts','不会，客人先到再打扫'),('No, cleaning is a month later','不会，一个月后才打扫')],'明天上午我们一起打扫房间吧。','明天 places the cleaning on the next day.','“明天”把打扫安排在第二天。',True),
Q('Who will clean the floor?','谁负责地面？',[('Xiaoshi','小石'),('Xiaomu','小沐'),('The visitor','客人')],'我负责地面，你擦桌子。','Xiaoshi assigns the floor to themself.','小石说自己负责地面。'),
Q('Why start early?','为什么早点开始？',[('Someone is coming at noon','中午有人要来'),('The room will be removed','房间要拆掉'),('They dislike daylight','他们不喜欢白天')],'明天中午有人要来，早点开始就不用赶。','An early start avoids rushing before the visitor arrives.','中午有人来，早开始就不用赶。')])
add('e000004','s000005',['p000008'],('Waiting to buy shoes','晚一天买鞋'),[
('阿瑞','这双鞋有点紧，可是我很喜欢这个颜色。'),('店员','大一号的明天会到，您不用今天就决定。明天再来试试，走着舒服再买。鞋子是每天要穿的，不能只看颜色。')],[
Q('Can Arui follow the advice and try the larger size today?','阿瑞按建议试大一号的鞋，今天能试吗？',[('No, it arrives the next day','不能，第二天才到'),('Yes, it is already in the shop','能，店里已经有了'),('No, it will never be available','不能，以后也不会有')],'大一号的明天会到','明天 means the next day after the conversation.','“明天”是说话这一天的后一天。',True),
Q('What is wrong with the current pair?','现在这双鞋有什么问题？',[('It is a little tight','有点紧'),('Its color is disliked','颜色不喜欢'),('It has no laces','没有鞋带')],'这双鞋有点紧','Arui finds the shoes tight.','阿瑞说鞋有点紧。'),
Q('What does the worker advise checking before buying?','店员建议买前注意什么？',[('Whether walking feels comfortable','走着舒不舒服'),('Whether friends own the same color','朋友有没有同色的'),('Whether the box is large','鞋盒大不大')],'走着舒服再买','Comfort while walking should guide the purchase.','店员建议走着舒服再买。')])
add('e000004','s000005',['p000008'],('Packing food for an outing','准备出门的食物'),[
('小可','明天出去一天，吃的现在就准备好吗？'),('小全','面包今天买，水果明天早上再洗。不然放一夜可能不好吃。水也记得带，我们到了那里不一定马上能找到商店。')],[
Q('Should they wash the fruit tonight along with preparing the bread?','他们今晚准备面包时，也应该把水果洗好吗？',[('No; leave washing until the morning of the outing','不应该，等出门那天早上洗'),('Yes; everything must be washed tonight','应该，今晚都要洗好'),('No; wait until they return from the outing','不应该，回来以后才洗')],'水果明天早上再洗。','明天 schedules washing for the next morning, not tonight.','“明天”表示第二天早上再洗，不是今晚。',True),
Q('What will be bought today?','今天买什么？',[('Bread','面包'),('A new bag','新包'),('A washing machine','洗衣机')],'面包今天买','The plan is to buy bread today.','计划是今天买面包。'),
Q('Why take water?','为什么要带水？',[('A shop may not be easy to find on arrival','到了不一定马上找到商店'),('All the shops are known to be closed','已经知道所有商店都关门'),('They will wash clothes outside','要在外面洗衣服')],'我们到了那里不一定马上能找到商店。','They may not find a shop immediately.','他们不一定马上能找到商店。')])
add('e000004','s000005',['p000008'],('Returning a borrowed tool','还工具'),[
('小朗','锤子我用完了，现在给你送回去吧。'),('小健','不急，明天带来就好。我今天不在家，明天下午才要用。你顺路过来的时候放在门口，我回来会看见的。')],[
Q('Does Xiaolang need to deliver the hammer today to meet Xiaojian’s need?','为了不耽误小健用锤子，小朗必须今天送吗？',[('No, returning it the next day is sufficient','不必，第二天带来就够了'),('Yes, it must arrive immediately','必须，现在马上送'),('No, Xiaojian no longer needs it','不必，小健不再需要它了')],'不急，明天带来就好。','明天 allows return on the following day.','“明天”表示第二天送来就可以。',True),
Q('Why not deliver it immediately?','为什么不用现在送？',[('Xiaojian is not home today','小健今天不在家'),('The hammer is still being used','锤子还在用'),('Xiaolang cannot find it','小朗找不到锤子')],'我今天不在家','Xiaojian says nobody will receive it now.','小健今天不在家，所以不急着送。'),
Q('Where can Xiaolang leave it?','小朗可以把它放在哪里？',[('At the door','门口'),('In the river','河里'),('At the station','车站')],'放在门口，我回来会看见的。','Xiaojian asks for it to be left at the door.','小健说放门口，回来会看见。')])
add('e000004','s000005',['p000008'],('Checking an email draft','看邮件草稿'),[
('阿曼','这封邮件我写好了，但不确定语气是不是太急。'),('阿坤','先别发，明天早上再读一次吧。今天你很累，明天休息好了，可能会有不同的感觉。事情不急，晚一点发也来得及。')],[
Q('Should Aman send the email before resting tonight?','阿曼今晚休息前应该先发邮件吗？',[('No; rest and reread it the next morning','不应该，休息后第二天早上再读'),('Yes; send it immediately without rereading','应该，不再读就马上发'),('No; delete the message permanently','不应该，永远删掉这封邮件')],'明天早上再读一次吧。','明天 means waiting until the following morning.','“明天”表示等到第二天早上再读。',True),
Q('What is Aman unsure about?','阿曼不确定什么？',[('Whether the tone is too urgent','语气是不是太急'),('Whether the address exists','地址是否存在'),('Whether the computer is on','电脑开没开')],'不确定语气是不是太急','Aman is concerned about the message’s tone.','阿曼担心邮件语气太急。'),
Q('Why is waiting acceptable?','为什么可以晚一点发？',[('The matter is not urgent','事情不急'),('Nobody will ever read it','永远没人看'),('The internet is broken','网络坏了')],'事情不急，晚一点发也来得及。','The message can wait without missing its purpose.','事情不急，晚一点发还来得及。')])
add('e000004','s000005',['p000008'],('Planning a quiet practice','安排练琴'),[
('小果','我今天还没练琴，可是现在已经很晚了。'),('小澄','那就明天白天练吧。邻居可能已经睡了，你现在可以先看看乐谱，不弹出声音。明天练的时候也先关好门，别太早开始。')],[
Q('What order follows Xiaocheng’s suggestion?','哪个顺序符合小澄的建议？',[('Read the score tonight, play during the next day','今晚看谱，第二天白天弹'),('Play loudly tonight, read the score next month','今晚大声弹，下月看谱'),('Stop practising permanently','以后都不练了')],'那就明天白天练吧。','明天 postpones actual playing to the following day.','“明天”把实际弹奏安排到第二天。',True),
Q('Why avoid playing now?','为什么现在不弹？',[('The neighbors may be asleep','邻居可能睡了'),('The instrument is missing','琴不见了'),('There is no music to practise','没有曲子可练')],'邻居可能已经睡了','Late playing might disturb sleeping neighbors.','现在弹可能影响已经睡觉的邻居。'),
Q('What can Xiaoguo do quietly tonight?','小果今晚可以安静地做什么？',[('Look over the score','看看乐谱'),('Play more loudly','弹得更响'),('Call every neighbor','给每个邻居打电话')],'你现在可以先看看乐谱，不弹出声音。','Reading the score needs no instrument sound.','看乐谱不用弹出声音。')])

# Relation questions use the complete short dialogue when the supporting facts cross turns.
for a in assets:
 if a['entry_id']=='e000004':
  a['payload']['questions'][0]['evidence_quote']=a['text']
  n=int(a['id'][-3:])
  explanations={
  1:('The shop asks for the next morning, so the planned visit this evening is too early.','店员请第二天上午来，所以今天下班后去太早。'),
  2:('The household work is today; 明天 places the river walk on the following day.','今天先做家务，“明天”把河边散步放到第二天。'),
  3:('Today’s order is fixed. The noodle request concerns tomorrow, so it does not change today’s meal.','今天的饭不能改，面条是订明天的，不会改变今天的午饭。'),
  4:('Tomorrow is one day before the meeting on the day after tomorrow.','明天带来，比后天开会早一天。'),
  5:('The guests are there tonight; 明天 postpones the call until the following day.','客人今晚在家，“明天”把视频推迟到第二天。'),
  6:('The books are packed tonight and the first class is tomorrow, so packing comes first.','今晚先装好书，明天第一次上课，准备在上课前。'),
  7:('Both events are tomorrow, but morning cleaning comes before the noon visit.','两件事都在明天，上午打扫在中午来客之前。'),
  8:('The larger size arrives tomorrow, so it cannot be tried on today.','大一号明天才到，因此今天不能试。'),
  9:('The outing and fruit washing are tomorrow; bread is prepared today.','出门和洗水果都在明天，面包今天准备。'),
  10:('Xiaojian says tomorrow is enough because the hammer is needed tomorrow afternoon.','小健明天下午才用，因此第二天带来就行。'),
  11:('The advice is to wait until tomorrow morning after rest before deciding to send.','建议休息后明天早上再读，再决定发送。'),
  12:('The score can be read silently tonight; 明天 moves audible practice to the next day.','今晚可以安静看谱，“明天”把有声音的练习放到第二天。')}
  a['payload']['questions'][0]['explanation']=B(*explanations[n])
# Provisional grammar and scaffold metadata explicitly retain exceptions for editorial review.
for a in assets:
 t=a['text'];g=set(a['grammar_prerequisites'])
 for surface,gid in [('因为','g-reason-yinwei'),('了','g-aspect-le'),('会','g-modal-hui'),('比','g-comparison-bi'),('吗','g-question-ma'),('是','g-shi')]:
  if surface in t:g.add(gid)
 a['grammar_prerequisites']=sorted(g)
 a['grammar_exceptions']=[{'construction':w,'status':'editorial_review_required','reason':'Outside foundation grammar inventory; scaffold before use.'} for w in ['把','才','再','先','一边','要是','的时候','以后','以前','不一定','不然','连','反而','才有','得','着'] if w in t]
 a['payload']['delivery_notes']+=' Present the neutral first/replying voice legend with the scenario; it supplies identity labels only, not assessed facts.'

# Serialize only after all fixed authored records are assembled.
if __name__=='__main__':
 assert len(assets)==48
 for a in assets:
  assert len(a['payload']['questions'])==3
  assert any(q['target_dependent'] for q in a['payload']['questions'])
  for q in a['payload']['questions']:
   assert a['text'].count(q['evidence_quote'])==1,(a['id'],q['id'],q['evidence_quote'])
 (OUT/'assets.jsonl').write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in assets))
 report={'batch_id':'LISTEN-0001','assets':len(assets),'questions':sum(len(a['payload']['questions']) for a in assets),'per_entry':{e:sum(a['entry_id']==e for a in assets) for e in sorted({a['entry_id'] for a in assets})},'per_sense':{s:sum(a['sense_id']==s for a in assets) for s in sorted({a['sense_id'] for a in assets})},'duration_estimates_seconds':{a['id']:a['payload']['estimated_seconds'] for a in assets},'duration_outliers':[a['id'] for a in assets if not 15<=a['payload']['estimated_seconds']<=30],'unique_evidence_quotes':True,'audio_produced':False,'human_review':'pending','independent_model_review':'pending','annotations':'coordinator pending'}
 (OUT/'author-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k!='duration_estimates_seconds'},ensure_ascii=False))
