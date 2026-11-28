import copy, hashlib, json, re
from pathlib import Path
ROOT=Path.cwd(); OUT=ROOT/'staging/REPAIR-e000027-reading-001'
packet=json.loads((OUT/'inputs.json').read_text())
job=json.loads((ROOT/'production/jobs/REPAIR-e000027-reading-001.json').read_text())
source_records={a['id']:a for a in map(json.loads,(ROOT/packet['sources'][0]).read_text().splitlines())}
def sha(data):return hashlib.sha256(data).hexdigest()
def ch(a):return sha(json.dumps({k:v for k,v in a.items() if k not in ('status','review_refs')},ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def bi(zh,en):return {'zh':zh,'en':en}
def question(n,prompt,options,key,explanation,evidence,target=False):
 return {'id':f'q{n}','prompt':bi(*prompt),'options':[{'id':key,'text':bi(*value)} for key,value in zip('ABC',options)],'answer':key,'explanation':bi(*explanation),'evidence_quote':evidence,'target_dependent':target}
assets=copy.deepcopy(packet['records'])
texts=[
 '安，我是梅。今天办公室里很忙。我们上午检查打印机。机器声音很大，请先用旁边的小机器。样纸放在蓝色盒子里，下午请来拿。',
 '林，我是宇。今天社区举办种子交换活动。陈在门口登记。记者下午采访我们。活动结束后，照片贴在公告栏上，时间表和地图放在桌上。请明天带一个空袋子来装种子。',
 '芳，我是乔。今天旅馆客人很多。我们的行李在前台，导游的地图在桌上。二楼的房间漏水，老板准备给客人换房间。请先拿行李，晚上再看新房间。'
]
questions=[
 [question(1,('谁上午检查打印机？','Who checks the printer in the morning?'),[('梅一个人','Mei alone'),('梅和至少一个其他人','Mei and at least one other person'),('不包括梅的一组人','A group that excludes Mei')],'B',('梅写便条。“我们”包括梅和至少一个其他人。','Mei writes the note. The subject pronoun includes Mei and at least one other person.'),'我们上午检查打印机。',True),
 question(2,('便条建议先用哪台机器？','Which machine does the note suggest using first?'),[('旁边的小机器','The small machine beside it'),('声音很大的机器','The very noisy machine'),('旁边的大机器','The large machine beside it')],'A',('便条说“请先用旁边的小机器”。','The note says to use the small machine beside it first.'),'请先用旁边的小机器。'),
 question(3,('样纸在哪里？','Where are the sample sheets?'),[('打印机旁边','Beside the printer'),('小机器旁边','Beside the small machine'),('蓝色盒子里','In the blue box')],'C',('样纸放在蓝色盒子里。','The sample sheets are in the blue box.'),'样纸放在蓝色盒子里')],
 [question(1,('记者下午采访谁？','Who does the reporter interview in the afternoon?'),[('宇一个人','Yu alone'),('不包括宇的一组人','A group that excludes Yu'),('宇和至少一个其他人','Yu and at least one other person')],'C',('宇写消息。“采访我们”表示记者采访宇和至少一个其他人。','Yu writes the message. The object pronoun identifies the interviewees as Yu and at least one other person.'),'记者下午采访我们。',True),
 question(2,('陈今天在哪里登记？','Where does Chen handle registration today?'),[('学校','At the school'),('门口','At the entrance'),('公告栏旁边','Beside the noticeboard')],'B',('陈在门口登记。','Chen handles registration at the entrance.'),'陈在门口登记。'),
 question(3,('活动结束后，什么贴在公告栏上？','What is posted on the noticeboard after the event?'),[('照片','Photographs'),('时间表','The schedule'),('地图','The map')],'A',('活动结束后，照片贴在公告栏上。','After the event, photographs are posted on the noticeboard.'),'活动结束后，照片贴在公告栏上')],
 [question(1,('前台的行李属于谁？','Who owns the luggage at reception?'),[('不包括乔的一组人','A group that excludes Qiao'),('乔和至少一个其他人','Qiao and at least one other person'),('乔一个人','Qiao alone')],'B',('乔写消息。“我们的行李”表示行李属于乔和至少一个其他人。','Qiao writes the message. The explicit possessive phrase identifies the luggage as belonging to Qiao and at least one other person.'),'我们的行李在前台',True),
 question(2,('老板为什么准备给客人换房间？','Why is the owner preparing to arrange a room change for the guests?'),[('三楼的房间很吵','The third-floor room is noisy'),('二楼的房间很小','The second-floor room is small'),('二楼的房间漏水','The second-floor room leaks')],'C',('二楼的房间漏水，所以老板准备给客人换房间。','The second-floor room leaks, so the owner is preparing to arrange a room change for the guests.'),'二楼的房间漏水，老板准备给客人换房间。'),
 question(3,('导游的地图在哪里？','Where is the guide’s map?'),[('桌上','On the table'),('前台','At reception'),('行李里','Inside the luggage')],'A',('导游的地图在桌上。','The guide’s map is on the table.'),'导游的地图在桌上。')]
]
# Editorial support is selected locally. No target translation is offered before answering.
common={
 '阅读':'read','短文':'short passage','选择':'choose','每':'each','题':'question','正确':'correct','答案':'answer',
 '我':'I; the writer','是':'am; is','今天':'today','上午':'morning','下午':'afternoon','明天':'tomorrow','晚上':'evening',
 '谁':'who','哪里':'where','哪':'which','什么':'what','为什么':'why','和':'and','至少':'at least','一':'one','个':'classifier for a person or bag','其他':'other',
 '人':'person; people','不':'not','包括':'include','的':'links an owner or description to the following noun','组':'classifier for a group of people',
 '写':'write','便条':'note','消息':'message','表示':'indicate; mean (in an explanation)','在':'be at; at','旁边':'beside; next to','里':'inside','上':'on',
 '请':'please','先':'first','再':'then; next','来':'come','拿':'take; collect','很':'degree word before an adjective; often very','小':'small','多':'many',
 '办公室':'office','忙':'busy','检查':'check; inspect','打印机':'printer','机器':'machine','声音':'sound; noise','大':'loud for noise; large for a machine',
 '用':'use','样纸':'sample sheets','放':'place; put','蓝色':'blue','盒子':'box','建议':'suggest','台':'classifier for machines','说':'say; state',
 '社区':'community','举办':'hold; organize an event','种子':'seeds','交换':'exchange','活动':'event','门口':'entrance','登记':'handle registration; register',
 '记者':'reporter','采访':'interview','结束':'end; finish','后':'after','照片':'photographs','贴':'post; stick onto a surface','公告栏':'noticeboard',
 '时间表':'schedule','地图':'map','桌':'table','带':'bring','空':'empty, of a bag','袋子':'bag','装':'put into; pack','学校':'school',
 '旅馆':'lodging; inn','客人':'guests','行李':'luggage','前台':'reception desk','导游':'guide','二':'two; second before floor','三':'three; third before floor',
 '楼':'floor of a building','房间':'room','漏水':'leak water','老板':'owner of the lodging','准备':'prepare; plan','给':'for; marks the beneficiary of an action',
 '换':'change; replace','所以':'so; as a result','吵':'noisy','新':'new; replacement, of the room',
 '展示':'display','设备':'equipment','安排':'arrangements','接待':'receive guests','参加':'take part','所有者':'owner'
}
def fields(a):
 yield ['text'],a['text']
 yield ['instructions','zh'],a['instructions']['zh']
 yield ['payload','scenario','zh'],a['payload']['scenario']['zh']
 for i,q in enumerate(a['payload']['questions']):
  yield ['payload','questions',i,'prompt','zh'],q['prompt']['zh']
  for j,o in enumerate(q['options']):yield ['payload','questions',i,'options',j,'text','zh'],o['text']['zh']
  yield ['payload','questions',i,'explanation','zh'],q['explanation']['zh']
  yield ['payload','questions',i,'evidence_quote'],q['evidence_quote']

def grammar(construction,explanation,scope='all Chinese fields where realized'):
 return {'construction':construction,'explanation':explanation,'scaffold_status':'Explicit local explanation available before questions; no mastery presumed.','scope':scope}
base_grammar=[
 grammar('identity, coordination and quantities','是 identifies a person; 和 joins people; 至少一个其他人 means at least one other person. Number + 个 + 人 counts people; 一组人 names a group. 我 refers to the writer, whose name is stated in the passage.'),
 grammar('negation and restrictive description','不 negates 包括. 不包括 + name + 的 + 一组人 describes a group that excludes that person. Name + 一个人 as an answer option means that named person alone.'),
 grammar('的 before an overt noun','的 links an owner or a descriptive clause to a following overt noun. There is no headless 的 nominalization in these assets.'),
 grammar('time expressions','今天/上午/下午/明天/晚上 appear before an action; they do not mark a tense.'),
 grammar('location','在 introduces a location; 里/上 mean inside/on. 放在 + location describes placement.'),
 grammar('information questions and instructions','谁/哪/哪里/什么/为什么 ask for a person, choice, location, thing or reason; answer options may be fragments. 请 introduces a request. 阅读短文，选择每题的正确答案 instructs the learner to read and choose an answer for each question.'),
 grammar('degree and explanations','很 precedes an adjective: 很忙 busy, 很多 many, 很小 small, 很吵 noisy; 声音很大 describes loud sound. 表示 introduces the meaning stated in a post-answer explanation.', 'where realized; question explanations are post-answer')
]
specific=[
 [grammar('machine quantities and purpose sequence','哪台机器 asks which machine; 先用 means use first; 来拿 means come to collect. 小/大/蓝色 modify a following noun.')],
 [grammar('event sequence, display and purpose','活动结束后 means after the event ends. 照片贴在公告栏上 means photographs are posted on the noticeboard. 带一个空袋子来装种子 means bring an empty bag to put seeds into; 来 introduces the purpose here.')],
 [grammar('ownership, beneficiary and action sequence','属于 + person states ownership. 准备 + action means prepare to do it; 给客人换房间 means arrange a room change for the guests, with 给 marking the beneficiary. 先...再... orders actions; 所以 marks a consequence; 二/三 + 楼 names a floor.')]
]
# These are boundary decisions only. Coordinator performs annotation and derives spans.
repairs=[
 ('我们的',['我们','的'],'Frozen pronoun plus explicit possession marker.'),
 ('至少一个其他人',['至少','一','个','其他','人'],'At least one other person; retain literal quantity and classifier.'),
 ('一个人',['一','个','人'],'A single person; not a longer lexical compound.'),
 ('不包括',['不','包括'],'Negation plus include.'),
 ('一组人',['一','组','人'],'One group plus people.'),
 ('在前台',['在','前台'],'Location at the reception desk; 在前 is not intended.'),
 ('新房间',['新','房间'],'A replacement room; 新房 is not intended.'),
 ('盒子里',['盒子','里'],'Box plus inside localizer.'),
 ('行李里',['行李','里'],'Luggage plus inside localizer.'),
 ('公告栏上',['公告栏','上'],'Noticeboard plus on localizer.'),
 ('桌上',['桌','上'],'Table plus on localizer.'),
 ('二楼',['二','楼'],'Floor numeral plus floor noun.'),
 ('三楼',['三','楼'],'Floor numeral plus floor noun.'),
 ('给客人换房间',['给','客人','换','房间'],'Beneficiary marker, guests, change, room.'),
 ('旁边的小机器',['旁边','的','小','机器'],'Location modifier, explicit 的, size adjective and machine.'),
 ('旁边的大机器',['旁边','的','大','机器'],'Location modifier, explicit 的, size adjective and machine.'),
 ('声音很大',['声音','很','大'],'Noise plus degree word plus loud adjective.'),
 ('办公室里很忙',['办公室','里','很','忙'],'Office plus degree word plus busy adjective.'),
 ('旅馆客人很多',['旅馆','客人','很','多'],'Lodging guests plus degree word plus many.'),
]
for i,a in enumerate(assets):
 a['revision']=2;a['text']=texts[i];a['payload']['questions']=questions[i]
 a['status']={'generation':'authored','mechanical':'pending','model_review':'pending','human_review':'pending','publication':'draft'}
 predecessor=ch(source_records[a['id']]);assert predecessor==packet['findings'][i]['input_content_sha256']
 a['lineage']={'supersedes':a['id']+'@1','predecessor_content_sha256':predecessor,'predecessor_source':packet['sources'][0],'generator':'gpt-6.1-sol','prompt_version':'production-envelope-0.2.0','repair_job_id':job['job_id']}
 a['grammar_prerequisites']=['g-svo'];a['grammar_exceptions']=copy.deepcopy(base_grammar+specific[i])
 a['payload'].pop('author_segmentation_overrides',None)
 a['payload']['named_entities']=[n for n in a['payload']['named_entities'] if n['surface'] in ''.join(v for p,v in fields(a))]
 a['payload']['author_support_glosses']=[{'surface':k,'gloss':v} for k,v in common.items() if any(k in s for p,s in fields(a))]
 # Remove the stale role/pair statements from scenario, family and provenance.
 a['payload']['scenario']=[bi('办公室便条：设备检查和样纸安排。','An office note about checking equipment and collecting sample sheets.'),bi('社区种子交换活动：登记、采访和照片展示。','A community seed exchange: registration, an interview and a photograph display.'),bi('旅馆消息：行李、地图和房间安排。','A lodging message about luggage, a map and room arrangements.')][i]
 a['payload']['family_description']=['Office equipment note: printer noise leads to use of a small machine; sample sheets wait in a blue box.','Community seed exchange: entrance registration, an afternoon interview and photographs displayed after the event; schedule and map stay on a table.','Lodging message: reception luggage and a table map; a leak prompts the owner to arrange a room change for guests.'][i]
 a['payload']['authoring_provenance']['assessed_target_support']='No English passage translation or target-pronoun gloss is displayed before answering. Explanations, keys, evidence and author metadata are post-answer/internal. q1 distinguishes the writer plus at least one other person, the writer alone, and a group excluding the writer; no exact group size or listener membership is assessed.'
 a['annotation_overrides']=[]
 for path,value in fields(a):
  covered=[]
  for phrase,pieces,reason in repairs:
   start=-1;occurrence=0
   while True:
    start=value.find(phrase,start+1)
    if start<0:break
    occurrence+=1;end=start+len(phrase)
    if any(start<e and b<end for b,e in covered):continue
    a['annotation_overrides'].append({'field_path':path,'surface':phrase,'occurrence':occurrence,'pieces':pieces,'reason':reason,'review_reference':job['job_id']+'; author boundary decision, independent review pending'})
    covered.append((start,end))
  start=-1;occurrence=0
  while True:
   start=value.find('我们',start+1)
   if start<0:break
   occurrence+=1
   if any(start<e and b<start+2 for b,e in covered):continue
   a['annotation_overrides'].append({'field_path':path,'surface':'我们','occurrence':occurrence,'pieces':['我们'],'reason':'Keep frozen first-person plural lexical unit atomic.','review_reference':job['job_id']+'; author boundary decision, independent review pending'})
 # Refilter after final scenario replacement.
 a['payload']['author_support_glosses']=[g for g in a['payload']['author_support_glosses'] if any(g['surface'] in s for p,s in fields(a))]
 for surface,gloss in common.items():
  if any(surface in s for p,s in fields(a)) and surface not in {g['surface'] for g in a['payload']['author_support_glosses']}:a['payload']['author_support_glosses'].append({'surface':surface,'gloss':gloss})
(OUT/'assets.jsonl').write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in assets))
print('Wrote',len(assets),'semantic assets')
