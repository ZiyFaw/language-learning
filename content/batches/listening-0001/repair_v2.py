"""Apply REVIEW-LISTEN-001 repairs to preserved v1; never run after later annotated revisions."""
import json,hashlib,random
from pathlib import Path
P=Path(__file__).parent
source=P/'history/assets.v1.jsonl'
assets=[json.loads(l) for l in source.read_text().splitlines()]
byid={a['id']:a for a in assets}
def B(en,zh):return {'en':en,'zh':zh}
def Q(en,zh,answers,quote,why_en,why_zh,target=False):
 return {'prompt':B(en,zh),'options':[{'id':'ABC'[i],'text':B(*a)} for i,a in enumerate(answers)],'answer':'A','evidence_quote':quote,'explanation':B(why_en,why_zh),'target_dependent':target}
def replace(n,turns,questions,patterns):
 a=byid[f'a-000002-listening-{n:03d}'];a['text']='\n'.join(t for s,t in turns);a['payload']['turns']=[{'speaker':s,'text':t} for s,t in turns];a['payload']['speakers']=[{'id':s,'role':s} for s in dict.fromkeys(s for s,t in turns)];a['pattern_ids']=patterns
 # Move the target question among three positions; later answers are independently shuffled.
 target=questions.pop(0);questions.insert((n-1)%3,target)
 for i,q in enumerate(questions,1):q['id']=f'q{i}'
 a['payload']['questions']=questions
 a['payload']['estimated_seconds']=round(sum('\u3400'<=c<='\u9fff' for c in a['text'])/3,2)
 # All needed facts occur within this short passage; target evidence crosses turns in some cases.
 for q in questions:
  if q['evidence_quote']=='FULL':q['evidence_quote']=a['text']
# Correct target interpretations alternate between first/replying speaker and combined roles.
replace(1,[('小孟','我周末陪阿晓去游泳。他不会游泳，你会。你陪他在浅水的地方练一下，我在岸上看东西。'),('小安','好，先从简单的开始，累了就休息。我们不要去人太多的地方，慢慢练就好。')],[
Q('Which arrangement follows Xiaomeng’s suggestion?','哪个安排符合小孟的建议？',[('Xiaoan helps Axiao; Xiaomeng watches their things','小安陪阿晓练，小孟看东西'),('Xiaomeng helps Xiaoan; Axiao watches their things','小孟陪小安练，阿晓看东西'),('Axiao teaches both friends to swim','阿晓教两个朋友游泳')],'我周末陪阿晓去游泳。他不会游泳，你会。你陪他在浅水的地方练一下，我在岸上看东西。','你 refers to Xiaoan, 他 to Axiao, and 我 to Xiaomeng; the roles differ.','“你”指小安，“他”指阿晓，“我”指小孟，三个人的安排不同。',True),
Q('Where is the practice proposed?','建议在哪里练？',[('In shallow water','在浅水的地方'),('Far out in deep water','在很远的深水处'),('On a busy road','在热闹的马路上')],'在浅水的地方练一下','The suggested practice area is shallow water.','建议在浅水的地方练习。'),
Q('What should they do when tired?','累了应该怎么办？',[('Rest','休息'),('Swim farther','游得更远'),('Hurry through the practice','赶快练完')],'累了就休息','Xiaoan suggests resting when tired.','小安建议累了就休息。')],['p000004'])
replace(2,[('阿华','桌上这两个杯子长得一样，我要喝水，不知道该拿哪一个。'),('阿敏','你的杯子在左边，我的在右边。左边是温水，右边刚加了热水。先别拿错，我去给右边那个盖上盖子。')],[
Q('Which cup can Ahua choose for warm water without taking Amin’s?','阿华要喝温水，又不拿阿敏的杯子，应该拿哪个？',[('The left cup','左边的杯子'),('The right cup','右边的杯子'),('Neither; both belong to Amin','两个都不行，都是阿敏的')],'你的杯子在左边，我的在右边。左边是温水，右边刚加了热水。','Amin’s 你的 assigns the left cup to Ahua; 我的 assigns the hot right cup to Amin.','阿敏说“你的”是阿华的左杯，“我的”是阿敏的右杯。',True),
Q('Why is Ahua unsure which cup to take?','阿华为什么不知道拿哪个？',[('The cups look alike','杯子长得一样'),('The room has no light','屋里没灯'),('Both cups are missing','两个杯子都不见了')],'这两个杯子长得一样','The cups have the same appearance.','两个杯子看起来一样。'),
Q('What will Amin do next?','阿敏接下来做什么？',[('Cover the right cup','给右边杯子盖盖子'),('Pour both cups away','把两杯水倒掉'),('Put both cups outside','把两个杯子放外面')],'我去给右边那个盖上盖子。','Amin will put a lid on the right cup.','阿敏要给右边的杯子盖上盖子。')],['p000005'])
replace(3,[('小董','我还要买票，你先上车。我的大包给你拿，小包我自己拿着，里面有钱。'),('小齐','好，车门旁边有空的地方，我在那里等。买好票再来，不用着急，车还要过几分钟才开。')],[
Q('Which bag should Xiaoqi carry while Xiaodong buys a ticket?','小董买票时，小齐应该拿哪个包？',[('Xiaodong’s large bag','小董的大包'),('Xiaodong’s small bag containing money','小董装钱的小包'),('Both bags, including the money','两个包都拿，包括钱')],'我的大包给你拿，小包我自己拿着，里面有钱。','Xiaodong gives the large bag to 你, Xiaoqi, while keeping the small bag.','小董把大包交给“你”，也就是小齐，自己留着小包。',True),
Q('What does Xiaodong still need to do?','小董还需要做什么？',[('Buy a ticket','买票'),('Eat breakfast','吃早饭'),('Find a lost wallet','找丢失的钱包')],'我还要买票','Xiaodong still needs a ticket.','小董还要买票。'),
Q('Why need Xiaodong not rush?','小董为什么不用着急？',[('The bus leaves in a few minutes','车过几分钟才开'),('The bus will stay all day','车整天不开'),('They are not taking the bus','他们不坐车')],'车还要过几分钟才开。','There are still a few minutes before departure.','开车前还有几分钟。')],['p000004'])
replace(4,[('小文','我把借来的书和自己的书都放在桌上了。两个蓝封面，分不清了。'),('小余','有纸条的是你的，没有纸条的是我的。你先拿走有纸条的那本吧，我那本留在这里，下午还想再看一章。')],[
Q('Which book should Xiaowen take without taking Xiaoyu’s?','小文要拿自己的书、不拿走小余的，应该拿哪本？',[('The one containing a note','有纸条的那本'),('The one without a note','没有纸条的那本'),('Both blue books','两本蓝色的都拿')],'有纸条的是你的，没有纸条的是我的。你先拿走有纸条的那本吧','Xiaoyu’s 你的 refers to Xiaowen’s book; 我的 refers to Xiaoyu’s.','小余说“你的”指小文的书，“我的”指小余的书。',True),
Q('Why are the books easy to confuse?','为什么容易分不清？',[('Both covers are blue','两个封面都是蓝色'),('Both have no pages','两个都没有书页'),('The table is empty','桌子是空的')],'两个蓝封面，分不清了。','Their covers share the same color.','两个封面都是蓝色的。'),
Q('Why does Xiaoyu leave one book there?','小余为什么留一本在这里？',[('To read another chapter that afternoon','下午还想再看一章'),('To throw it away','要扔掉它'),('To give it to the bus driver','要送给司机')],'下午还想再看一章。','Xiaoyu plans to read more in the afternoon.','小余下午还想再看一章。')],['p000005','p000004'])
replace(5,[('阿杰','昨天我说完以后，你马上接着说，最后一句没听清。这次我说完先点头，你看到点头再开始。'),('小云','好，中间留一点时间。我会看着你，大家也能听清楚。先练一遍，再叫其他人进来听。')],[
Q('Which cue should Xiaoyun wait for before starting?','小云开始前应该等什么信号？',[('Ajie’s nod after Ajie finishes speaking','阿杰说完后点头'),('Xiaoyun’s own nod before Ajie speaks','小云在阿杰说话前自己点头'),('The door opening','门打开')],'这次我说完先点头，你看到点头再开始。','Ajie is 我, the person giving the nod; 你 is Xiaoyun, who waits to begin.','阿杰说“我”先点头，“你”即小云看到后再开始。',True),
Q('What was hard to hear yesterday?','昨天什么没听清？',[('The last sentence','最后一句'),('Only the group’s name','只有小组名字'),('A phone announcement','电话通知')],'最后一句没听清。','The final sentence was obscured.','昨天最后一句没听清。'),
Q('What will they do before inviting others?','叫其他人进来之前做什么？',[('Practise once','先练一遍'),('Go home','回家'),('Eat dinner','吃晚饭')],'先练一遍，再叫其他人进来听。','They will rehearse once first.','他们先练一遍。')],['p000004'])
replace(6,[('小苏','门口两条围巾都掉在地上了。我记得一条是我的，另一条是你的，可是颜色太像了。'),('小唐','短的是你的，长的是我的。你先拿短的戴上吧，我不急着走，等会儿再收拾。外面风大，出去别着凉。')],[
Q('Which scarf should Xiaosu wear when leaving?','小苏出门应该戴哪条围巾？',[('The short one','短的那条'),('The long one','长的那条'),('Both, because neither belongs to Xiaotang','两条都戴，因为都不是小唐的')],'短的是你的，长的是我的。你先拿短的戴上吧','Xiaotang’s 你的 and 你 refer to Xiaosu, assigning the short scarf to Xiaosu.','小唐说“你的”和“你”都指小苏，因此小苏拿短围巾。',True),
Q('Where were the scarves found?','围巾掉在哪里？',[('On the ground by the door','门口地上'),('On a bed','床上'),('In a cupboard','柜子里')],'门口两条围巾都掉在地上了。','Both scarves were on the ground near the entrance.','两条围巾都掉在门口地上。'),
Q('Why is a scarf useful outside?','外面为什么需要围巾？',[('It is windy','风大'),('It is very hot','很热'),('It is dark indoors','屋里黑')],'外面风大，出去别着凉。','The wind could make Xiaosu cold.','外面风大，要注意别着凉。')],['p000005','p000004'])
replace(7,[('小江','这里收东西有点吵，你去小房间打电话吧。我留在这里，帮其他人收完。你不用边说边帮忙。'),('小田','好，我只要五分钟。小房间的门我会轻轻关上，电话打完再出来，不让声音影响大家。')],[
Q('Which plan separates the call from the noisy work?','哪个安排能把打电话和吵的工作分开？',[('Xiaotian calls in the small room; Xiaojiang stays to help','小田去小房间打电话，小江留下帮忙'),('Xiaojiang calls; Xiaotian stays to move things','小江打电话，小田留下收东西'),('Both call while moving things','两个人边搬东西边打电话')],'你去小房间打电话吧。我留在这里，帮其他人收完。','Xiaojiang sends 你, Xiaotian, to the small room and keeps 我, Xiaojiang, with the work.','小江让“你”即小田去小房间，自己留在这里帮忙。',True),
Q('Why is the current room noisy?','这里为什么吵？',[('People are putting things away','大家在收东西'),('A concert is playing','在开音乐会'),('The room is empty','房间是空的')],'这里收东西有点吵','Putting things away is making noise.','收东西的声音有点大。'),
Q('About how long will the call take?','电话大约要多久？',[('Five minutes','五分钟'),('An hour','一小时'),('All evening','一整晚')],'我只要五分钟。','Xiaotian expects five minutes.','小田说只要五分钟。')],['p000004'])
replace(8,[('阿玲','我准备把沙发旁边的两个充电器收起来，一个白的，一个黑的。'),('阿松','白的是你的，黑的是我的。你收好白的就行，黑的先别动，手机还在充电。我出门以前会自己收好，不会一直放在那里。')],[
Q('Which charger can Aling put away without interrupting Asong’s charging?','阿玲收哪个充电器不会影响阿松充电？',[('The white one','白色的'),('The black one','黑色的'),('Both at once','两个一起收')],'白的是你的，黑的是我的。你收好白的就行，黑的先别动，手机还在充电。','Asong assigns white to 你, Aling, and black to 我, Asong; the black charger is still in use.','阿松说白色是阿玲的，黑色是自己的；黑色的还在充电。',True),
Q('Where are the chargers?','充电器在哪里？',[('Beside the sofa','沙发旁边'),('Outside the door','门外'),('In the refrigerator','冰箱里')],'沙发旁边的两个充电器','Aling identifies their place beside the sofa.','阿玲说两个充电器在沙发旁边。'),
Q('When will Asong put the remaining charger away?','阿松什么时候收剩下的充电器？',[('Before leaving','出门以前'),('Next month','下个月'),('After someone throws it away','别人扔掉以后')],'我出门以前会自己收好','Asong will tidy it before going out.','阿松出门前会自己收好。')],['p000005','p000004'])
replace(9,[('小冯','小雨马上来。你往里面坐一点，我把包拿下来，中间就空了。小雨坐中间，我们不用搬桌子。'),('小高','好，这样大家拿菜都方便。这里的椅子有点重，坐好以后就别来回搬了，等她到了再一起点菜。')],[
Q('Which pair of actions makes room as Xiaofeng suggests?','按小冯的建议，哪两个动作能腾出位置？',[('Xiaogao moves inward; Xiaofeng removes the bag','小高往里坐，小冯拿下包'),('Xiaofeng moves inward; Xiaogao removes Xiaoyu’s bag','小冯往里坐，小高拿下小雨的包'),('Xiaoyu moves the whole table alone','小雨一个人搬整张桌子')],'你往里面坐一点，我把包拿下来，中间就空了。','你 addresses Xiaogao; 我 is Xiaofeng, so they perform different actions.','“你”指小高，“我”是小冯，两个人做不同的事。',True),
Q('Where will Xiaoyu sit?','小雨坐在哪里？',[('In the middle','中间'),('Outside','外面'),('At another table','另一张桌子')],'小雨坐中间','The middle place is reserved for Xiaoyu.','他们给小雨留中间的位置。'),
Q('When will they order food?','他们什么时候点菜？',[('After Xiaoyu arrives','小雨到了以后'),('Before anyone arrives','大家到以前'),('After leaving the restaurant','离开饭店以后')],'等她到了再一起点菜。','They will wait for Xiaoyu to order together.','他们等小雨来了再一起点菜。')],['p000004'])
replace(10,[('小竹','桌上两张画都画了同一座房子，我怕收错。哪张该放进我的袋子？'),('小禾','没有门的是你的，有门的是我的。你画的是后面，所以看不到门。我这张画的是前面，旁边还有一棵树。')],[
Q('Which drawing should Xiaozhu put in the bag?','小竹应该把哪张画放进自己的袋子？',[('The view with no door','看不到门的那张'),('The view with a door and a tree','有门和树的那张'),('Neither; both belong to Xiaohe','都不放，两张都是小禾的')],'没有门的是你的，有门的是我的。你画的是后面，所以看不到门。','Xiaohe’s 你的 refers to Xiaozhu’s rear view, not Xiaohe’s front view.','小禾说“你的”指小竹画的后面，不是小禾画的前面。',True),
Q('What do both drawings show?','两张画都画了什么？',[('The same house','同一座房子'),('Two different rivers','两条不同的河'),('Only trees','只有树')],'两张画都画了同一座房子','The subject is the same house from different sides.','两张画都画了同一座房子。'),
Q('Why does one picture have no visible door?','一张画为什么看不到门？',[('It shows the back of the house','画的是房子后面'),('The house has no door at all','房子完全没有门'),('The drawing was washed away','画被水冲掉了')],'你画的是后面，所以看不到门。','The back view does not show the entrance.','画的是后面，所以看不到门。')],['p000005','p000004'])
replace(11,[('阿勇','我还在路上。你去楼下拿小包裹吧，大包裹太重，等我回来再一起拿。号码我现在发给你。'),('阿平','好，门口地方不大，先只拿一个也方便。路上慢点，不用为了这件事赶着回来。东西放一会儿没关系。')],[
Q('What should Aping do before Ayong returns?','阿勇回来前，阿平应该怎么做？',[('Collect only the small package','只取小包裹'),('Carry the heavy package alone','一个人拿大包裹'),('Wait without collecting either package','两个都不取，只等着')],'你去楼下拿小包裹吧，大包裹太重，等我回来再一起拿。','你 assigns the small package to Aping; the large one waits for both people.','“你”让阿平取小包裹，大包裹等阿勇回来一起拿。',True),
Q('Why leave the large package for later?','为什么大包裹晚一点拿？',[('It is too heavy','太重'),('It is not theirs','不是他们的'),('It has not arrived','还没到')],'大包裹太重','Its weight requires help.','大包裹太重，需要一起拿。'),
Q('What information will Ayong send?','阿勇会发什么信息？',[('The collection number','取件号码'),('A song','一首歌'),('A restaurant menu','饭店菜单')],'号码我现在发给你。','Ayong will send the number.','阿勇说现在发号码。')],['p000004'])
replace(12,[('小程','我借来的灯放哪边合适？桌上已经有一盏灯了，两个都亮着会不会太亮？'),('小蓝','你用右边那盏，我用左边这盏。右边照着书，左边照着我的画，正好互不影响。看完以后你关右边的，我还要画一会儿。')],[
Q('Which lamp should Xiaocheng turn off after reading without stopping Xiaolan’s work?','小程看完书后应该关哪盏灯，才不影响小蓝继续画？',[('Only the right lamp','只关右边的灯'),('Only the left lamp','只关左边的灯'),('Both lamps','两盏都关')],'你用右边那盏，我用左边这盏。右边照着书，左边照着我的画，正好互不影响。看完以后你关右边的，我还要画一会儿。','Xiaolan’s 你 refers to Xiaocheng using the right lamp; 我 refers to Xiaolan still using the left one.','小蓝说“你”用右灯，指小程；“我”用左灯，指还要画画的小蓝。',True),
Q('What is Xiaocheng worried about at first?','小程一开始担心什么？',[('Two lamps might be too bright','两盏都亮可能太亮'),('There is no table','没有桌子'),('The book is missing','书不见了')],'两个都亮着会不会太亮？','Xiaocheng asks whether both lamps will be too bright.','小程问两盏都亮会不会太亮。'),
Q('What will Xiaolan keep doing?','小蓝还要继续做什么？',[('Drawing','画画'),('Sleeping','睡觉'),('Cooking','做饭')],'我还要画一会儿。','Xiaolan plans to draw longer.','小蓝还要画一会儿。')],['p000004','p000005'])
byid['a-000002-listening-012']['pattern_ids']=['p000004']
# Clarify lender, not borrower.
a=byid['a-000001-listening-009'];a['payload']['questions'][1]['prompt']['zh']='现在用的车是谁借给小方的？'
# Broad present: infer a change of practice instead of answering a definition repeated in the script.
a=byid['a-000003-listening-007']
a['payload']['questions'][0]=Q('A visitor returns after ten years. What difference should they expect at this shop?','十年后再来的客人，会看到这家店有什么变化？',[('Work is shared among several colleagues rather than done by the owner alone','工作由几位同事分工，不再只有店主一个人做'),('Five colleagues joined only for this morning and will all leave tonight','五位同事只是今天上午来，今晚都会走'),('The shop has stopped working altogether','小店已经完全不营业')],a['text'],'今天 describes the current stage after years of change, so the larger team is an ongoing change rather than a one-day visit.','“今天”指多年变化后的现阶段，因此多人分工是持续变化，不是一天的临时来访。',True)
a=byid['a-000003-listening-008']
a['text']=a['text'].replace('这不是一天里突然发生的变化，而是半年练习的结果。','这半年每天练一点，遇到不懂的地方就问，慢慢有了进步。')
a['payload']['turns'][0]['text']=a['text']
a['payload']['questions'][0]=Q('What can the learner now plan to do that was not possible at the beginning?','学习者现在能计划做什么，是刚开始时做不到的？',[('Have a short conversation with a friend','和朋友聊一会儿'),('Understand every long story without further learning','不用再学就听懂所有长故事'),('Only repeat their own name','只能重复自己的名字')],a['text'],'今天 refers to the learner’s current stage after half a year; brief conversation is now possible, while longer stories remain a goal.','“今天”指半年练习后的现阶段；已经可以短聊，更长的故事仍是目标。',True)
# All modified records preserve the version1 text in history and get explicit lineage.
for a in assets:
 a['revision']=2;a['lineage']['supersedes']=a['id']+'@1';a['lineage']['revision_reason']='REVIEW-LISTEN-001: target dependency, bilingual precision, metadata and answer-position repairs'
 a['status']={'generation':'authored','mechanical':'pending','model_review':'pending','human_review':'pending','publication':'draft'}
 for i,q in enumerate(a['payload']['questions'],1):
  q['id']=f'q{i}'
  # Content-derived per-question SHA seed, independent of numeric ID or entry order.
  original=q['options'];correct=next(o['text'] for o in original if o['id']==q['answer']);values=[o['text'] for o in original]
  material=a['id']+'@2/'+q['id']+'/'+q['prompt']['en'];digest=hashlib.sha256(material.encode()).hexdigest();random.Random(int(digest,16)).shuffle(values)
  q['options']=[{'id':'ABC'[j],'text':v} for j,v in enumerate(values)];q['answer']='ABC'[values.index(correct)]
  q.pop('evidence_span',None)
  q['option_order_transform']={'version':'sha256-seeded-python-random-shuffle-v1','seed_sha256':digest,'scope':'this question; no fixed answer-position cycle'}
  assert a['text'].count(q['evidence_quote'])==1,(a['id'],q['id'])
 # Clear any stale annotations if rerun against unannotated v1, preserving immutable source snapshot.
 for key in ['tokens','supporting_entry_ids','glossed_exceptions','difficulty','required_known_vocabulary']:a.pop(key,None)
 # All characters and turns are immutable after this revision is frozen.
 a['payload']['estimated_seconds']=round(sum('\u3400'<=c<='\u9fff' for c in a['text'])/3,2)
# Manual enumeration: names that occur as fictional labels in each script, not regex guesses.
name_lists={
'e000001':[['小林','小王'],['小陈','小周'],['阿青','阿文'],['阿东','小许'],['小叶','小吴'],['阿梅','小陆'],['小赵','小何'],['阿宁','小白'],['小方','小孙','小胡'],['小陶','小马'],['阿兰','小夏'],['小杜','小罗']],
'e000002':[['小孟','小安','阿晓'],['阿华','阿敏'],['小董','小齐'],['小文','小余'],['阿杰','小云'],['小苏','小唐'],['小江','小田'],['阿玲','阿松'],['小冯','小高','小雨'],['小竹','小禾'],['阿勇','阿平'],['小程','小蓝']],
'e000003':[['小康','小莲'],['阿芬','阿光'],['小晴','小森','阿乐'],['小牧','小河'],['阿桃','阿亮'],['小冬','小青'],[],[],['阿玉'],[],['小薇'],[]],
'e000004':[['阿成'],['小南','小秋'],['小岚','小岳'],['小慧','小博'],['阿月','阿山'],['小露','小舟'],['小沐','小石'],['阿瑞'],['小可','小全'],['小朗','小健'],['阿曼','阿坤'],['小果','小澄']]}
for a in assets:
 names=name_lists[a['entry_id']][int(a['id'][-3:])-1];speakerids={s['id'] for s in a['payload']['speakers']}
 a['payload']['named_entities']=[{'surface':name,'kind':'fictional_person','speaker_id':name if name in speakerids else None,'annotation_method':'manual_author_enumeration','assessed_target':False} for name in names]
 a['grammar_exceptions']=[{'construction':w,'status':'editorial_review_required','reason':'Outside foundation grammar inventory; scaffold before use.'} for w in ['把','才','再','先','一边','要是','的时候','以后','以前','不一定','不然','连','反而','才有','得','着'] if w in a['text']]
 a['payload']['questions']=[q for q in a['payload']['questions']]
 assert 15<=a['payload']['estimated_seconds']<=30,(a['id'],a['payload']['estimated_seconds'])
(P/'assets.jsonl').write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in assets))
report={'batch_id':'LISTEN-0001','revision':2,'source_v1_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'assets':len(assets),'questions':sum(len(a['payload']['questions']) for a in assets),'duration_min':min(a['payload']['estimated_seconds'] for a in assets),'duration_max':max(a['payload']['estimated_seconds'] for a in assets),'per_sense':{s:sum(a['sense_id']==s for a in assets) for s in sorted({a['sense_id'] for a in assets})},'answer_distribution':{v:sum(q['answer']==v for a in assets for q in a['payload']['questions']) for v in 'ABC'},'checks':['48 assets','144 questions','unique exact evidence quotations','15–30s estimates','manual name lists','revision lineage'],'model_review':'pending_recheck','human_review':'pending','audio':'not_produced'}
(P/'repair-v2-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False))
