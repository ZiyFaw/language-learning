import sys,json,copy,hashlib,re
from pathlib import Path
ROOT=Path('/workspace/language-learning'); sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter,field_coverage
BASE=ROOT/'content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2'
PACK=json.loads((BASE/'packets/AUTH-656-660-v2.json').read_text()); OWN=BASE/'authors/AUTH-656-660-v2'
LEX={}
def vocab(s):
 for line in s.strip().splitlines():
  a,b,c=line.split('|'); LEX[a]=(b,c)
vocab('''我|wo3|I
我们|wo3 men5|we
你|ni3|you
你们|ni3 men5|you (plural)
他|ta1|he
她|ta1|she
的|de5|possessive or attributive marker
是|shi4|is
不|bu4|not
没|mei2|did not
有|you3|there is; have
在|zai4|at
也|ye3|also
和|he2|and
都|dou1|all
这|zhe4|this
这个|zhe4 ge5|this
什么|shen2 me5|what
谁|shei2|who
吗|ma5|question marker
因为|yin1 wei4|because
很|hen3|quite
好|hao3|good
要|yao4|plan to
想|xiang3|want to
请|qing3|please
说|shuo1|say
用|yong4|use
写|xie3|write
听|ting1|listen to
读|du2|read
看|kan4|look at
学习|xue2 xi2|study
中文|Zhong1 wen2|Chinese language
汉语|Han4 yu3|Chinese language
句子|ju4 zi5|sentence
意思|yi4 si5|meaning
例子|li4 zi5|example
说明|shuo1 ming2|explain
原因|yuan2 yin1|reason
一个|yi1 ge5|one
两个|liang3 ge5|two
今天|jin1 tian1|today
明天|ming2 tian1|tomorrow
周末|zhou1 mo4|weekend
下周|xia4 zhou1|next week
现在|xian4 zai4|now
朋友|peng2 you5|friend
老师|lao3 shi1|teacher
同学|tong2 xue2|classmate
学生|xue2 sheng5|student
活动|huo2 dong4|event
搞|gao3|put on; organize (an event)
参加|can1 jia1|attend; participate in
安排|an1 pai2|arrange
组织|zu3 zhi1|organize
音乐|yin1 yue4|music
读书|du2 shu1|reading books
跳舞|tiao4 wu3|dance
电影|dian4 ying3|film
学校|xue2 xiao4|school
图书馆|tu2 shu1 guan3|library
公园|gong1 yuan2|park
社区|she4 qu1|neighborhood community
公司|gong1 si1|company
大家|da4 jia1|everyone
喜欢|xi3 huan5|like
一起|yi4 qi3|together
认识|ren4 shi5|get to know
新|xin1|new
邻居|lin2 ju1|neighbor
欢迎|huan1 ying2|welcome
准备|zhun3 bei4|prepare
节目|jie2 mu4|program items
孩子|hai2 zi5|child
只是|zhi3 shi4|only
休息|xiu1 xi5|rest
房间|fang2 jian1|room
借|jie4|borrow
书|shu1|book
故事|gu4 shi5|story
讲|jiang3|tell
爷爷|ye2 ye5|grandfather
生日|sheng1 ri4|birthday
家里|jia1 li3|at home
客人|ke4 ren2|guest
选|xuan3|choose
地方|di4 fang5|place
时间|shi2 jian1|time
问题|wen4 ti2|question
录音|lu4 yin1|recording
回答|hui2 da2|answer
短文|duan3 wen2|short passage
目标|mu4 biao1|target
词|ci2|word
并|bing4|and also
解释|jie3 shi4|explain
建议|jian4 yi4|suggest
打算|da3 suan4|intend to
同事|tong2 shi4|coworker
俱乐部|ju4 le4 bu4|club
通知|tong1 zhi1|notice
为了|wei4 le5|in order to
开心|kai1 xin1|happy
忙|mang2|busy
所以|suo3 yi3|therefore
小王|Xiao3 Wang2|Xiao Wang
小李|Xiao3 Li3|Xiao Li
小林|Xiao3 Lin2|Xiao Lin
小陈|Xiao3 Chen2|Xiao Chen
小张|Xiao3 Zhang1|Xiao Zhang
哪|na3|which
最|zui4|most
合适|he2 shi4|suitable
内容|nei4 rong2|content
表示|biao3 shi4|express
不是|bu2 shi4|is not
而是|er2 shi4|but rather
主动|zhu3 dong4|proactively
开始|kai1 shi3|begin
对话|dui4 hua4|conversation
练习|lian4 xi2|practice
给|gei3|to (recipient)
看看|kan4 kan5|have a look
到|dao4|to; arrive at
来|lai2|come
能|neng2|can
帮助|bang1 zhu4|help
让|rang4|let; enable
更|geng4|more
多|duo1|many; much
需要|xu1 yao4|need
可以|ke3 yi3|can
每周|mei3 zhou1|every week
只有|zhi3 you3|only
还是|hai2 shi5|or (question)
但是|dan4 shi4|but
已经|yi3 jing1|already
了|le5|completed-action or change marker
会|hui4|will
''')
vocab('''做|zuo4|do
这样做|zhe4 yang4 zuo4|doing this''')
vocab('说话|shuo1 hua4|speak')
vocab('对|dui4|to (person addressed)')
TARGETS={'e000657':'搞','e000656':'提高','e000658':'范围','e000659':'车','e000660':'例如'}
def seg(text,eid):
 out=[]; i=0; target=TARGETS[eid]
 while i<len(text):
  c=text[i]
  if c.isspace():i+=1;continue
  if not c.isalnum():out.append(dict(surface=c,entry_id=None,gloss=None,pinyin=None));i+=1;continue
  matches=[w for w in LEX if text.startswith(w,i)]
  if not matches:raise ValueError(f'Unscaffolded {text[i:]} IN {text}')
  w='说' if text.startswith('说明天',i) else max(matches,key=len);p,g=LEX[w]
  if w=='建议' and (i>0 and text[i-1]=='写' or text.startswith('建议和',i)):g='suggestion; advice'
  if w=='了' and i>0 and text[i-1]=='坏':g='change-of-state marker'
  if w=='没有' and text.startswith('没有上课',i):g='did not'
  if w=='和' and any(text.startswith(x,i) for x in ('和同事','和中文老师','和新朋友','和朋友')):g='with'
  out.append(dict(surface=w,entry_id=eid if w==target else None,gloss=g,pinyin=p));i+=len(w)
 return out
def B(zh,en):return {'zh':zh,'en':en}
def record(text,instr,payload):return dict(text=text,instructions=instr,payload=payload,grammar_prerequisites=['g-svo','g-time-before-verb','g-possessive-de','g-shi','g-you','g-negation-bu','g-reason-yinwei','g-location-zai','g-question-word'])
def make(eid,d):
 intro=record(d['intro'],B('读例子，学习这个词。','Read the example and learn this word.'),dict(explanation_en=d['definition'],meaning_zh=d['meaning'],example=dict(zh=d['intro'],en=d['intro_en'],pinyin=d['intro_py']),usage_notes=d['notes'],pronunciation_notes='Use the frozen numbered reading; support pinyin is explicitly scaffolded.'))
 q=dict(id='q1',prompt=B(*d['q']),options=[dict(id=k,text=B(*v)) for k,v in zip('ABC',d['options'])],answer=d['answer'],explanation=B(*d['explanation']),evidence_quote=d['evidence'],target_dependent=True)
 shared=dict(scenario=B(*d['scene']),questions=[q],pinyin=d['pass_py'],translation_en=d['pass_en'],assessment_exposure={'required_attempt':'Withhold passage translation, target gloss and answer explanation until submission.','optional_assisted_view':'Optional assisted practice must be labeled; it is not a required unassisted attempt.','renderer_enforcement':'Not inspected; written metadata only.'})
 listen=record(d['passage'],PACK['receptive_directions']['listening'],dict(**copy.deepcopy(shared),speakers=[dict(id='n',role='narrator')],delivery_notes='One narrator; pause at sentence boundaries. Written script only.',turns=[dict(speaker='n',text=d['passage'])],pronunciation_notes='Standard Mandarin; numbered pinyin supplied.'))
 read=record(d['passage'],PACK['receptive_directions']['reading'],copy.deepcopy(shared))
 speak=record(d['sref'],B('主动开始对话，用目标词说话。','Begin proactively and use the target word.'),dict(scenario=B(*d['sscene']),goal=B(*d['sgoal']),opening=B(*d['opening']),example_response=dict(zh=d['sref'],en=d['sref_en'],pinyin=d['sref_py']),reference_visibility='post_submission_only',common_mistakes=[dict(mistake=d['error'],correction=d['correction'])],completion_protocol='rehearsal_only',correction_explanation_en=d['error_note']))
 write=record(d['wref'],B('写句子，用目标词，并说明原因。','Write sentences using the target word and give a reason.'),dict(task=B(*d['task']),target_construction=d['construction'],expectations=B(*d['expect']),content_guidance={'0':'Missing the required reason, off topic, or no relevant response.','1':'Addresses the task but gives a thin or vague reason.','2':'Addresses the requested claim/recommendation and provides a concrete relevant reason.'},usage_guidance={'0':'Target absent or its selected sense/construction is not conveyed.','1':'Selected target meaning is recoverable but target construction has an error.','2':'Correct selected target construction. Score independently of reason presence, quality, placement, or unrelated grammar.'},reference_response=d['wref'],reference_translation_en=d['wref_en'],reference_pinyin=d['wref_py'],reference_explanation=d['wexplain'],acceptable_variation=d['variations'],common_failures=d['failures'],reference_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1,feedback_visibility='post_submission_only'))
 sem=dict(introduction=intro,listening=listen,reading=read,speaking=speak,writing=write)
 for item in sem.values():
  item['segments']=seg(item['text'],eid);item['field_segments']=[dict(path=p,segments=seg(t,eid)) for p,t in field_coverage.discover_fields(item)]
 packet=next(i for i in PACK['items'] if i['entry_id']==eid)
 path=Path(packet['semantic_output']); path=ROOT/path
 starter.save(path,sem)
 try:starter.assemble(packet['objective'],packet['job'],sem)
 except Exception as e: print('FAILED PRESERVED',path,e);raise
 print(json.dumps({'entry_id':eid,'path':str(path.relative_to(ROOT)),'sha256':starter.file_hash(path),'dry_validation':'passed','han':sum('\u3400'<=c<='\u9fff' for c in d['passage'])},ensure_ascii=False))
 return dict(entry_id=eid,semantic_path=str(path.relative_to(ROOT)),semantic_sha256=starter.file_hash(path),dry_validation='passed',situations=d['situations'],family_comparison=d['comparison'],target_dependency=d['dependency'],uncertainties=[])
DATA={}
DATA['e000657']=dict(
 intro='我们学校搞音乐活动。',intro_en='Our school puts on music events.',intro_py='wo3 men5 xue2 xiao4 gao3 yin1 yue4 huo2 dong4.',definition='In informal speech, 搞活动 means to organize or put on an event. The subject arranges it rather than merely attending.',meaning='安排、组织活动。',notes=['Keep 搞 before 活动, with an event modifier if needed. This lesson does not teach every meaning of 搞.'],
 passage='周末我们图书馆搞读书活动。小王准备故事，小李准备房间。我只是来借书，不参加活动。今天大家都很忙，明天孩子和爷爷也来。',pass_py='zhou1 mo4 wo3 men5 tu2 shu1 guan3 gao3 du2 shu1 huo2 dong4. Xiao3 Wang2 zhun3 bei4 gu4 shi5, Xiao3 Li3 zhun3 bei4 fang2 jian1. wo3 zhi3 shi4 lai2 jie4 shu1, bu4 can1 jia1 huo2 dong4. jin1 tian1 da4 jia1 dou1 hen3 mang2, ming2 tian1 hai2 zi5 he2 ye2 ye5 ye3 lai2.',pass_en='This weekend our library is putting on a reading event. Xiao Wang prepares stories, and Xiao Li prepares the room. I am only coming to borrow books, and will not attend the event. Everyone is busy today; tomorrow children and grandfathers are coming too.',scene=('图书馆的周末通知。','A weekend notice from a library.'),q=('图书馆做什么？','What is the library doing?'),options=[('组织读书活动。','Putting on a reading event.'),('参加读书活动。','Attending a reading event.'),('不参加读书活动。','Not attending a reading event.')],answer='A',explanation=('搞读书活动表示组织读书活动。','搞读书活动 means to organize a reading event.'),evidence='我们图书馆搞读书活动',
 sscene=('你和同事准备公司的欢迎活动。','You and a coworker are preparing a company welcome event.'),sgoal=('用搞活动说你们的打算。','Use 搞活动 to state your plan as organizers.'),opening=('对同事说你们要做什么。','Tell your coworker what you plan to do.'),sref='我们公司要搞欢迎活动。',sref_en='Our company plans to put on a welcome event.',sref_py='wo3 men5 gong1 si1 yao4 gao3 huan1 ying2 huo2 dong4.',error='我们公司要搞。',correction='我们公司要搞欢迎活动。',error_note='In this standalone response, bare 搞 leaves the event object unspecified; supply 欢迎活动 for the selected pattern.',
 task=('给邻居写建议，用搞活动说社区要做什么，并说明这样做的原因。','Write a suggestion to a neighbor. Use 搞活动 to say what event the community should put on, and explain why it should do so.'),expect=('写社区的活动和这样做的原因，用搞活动。','Name the community event and a reason to put it on; use 搞活动.'),construction='[organizer] + 搞 + [modifier] + 活动',wref='我们社区可以搞跳舞活动，因为大家想认识新邻居。',wref_en='Our community can put on a dancing event because everyone wants to get to know new neighbors.',wref_py='wo3 men5 she4 qu1 ke3 yi3 gao3 tiao4 wu3 huo2 dong4, yin1 wei4 da4 jia1 xiang3 ren4 shi5 xin1 lin2 ju1.',wexplain='The community is the organizer. The desire to meet new neighbors is the reason for the suggested dancing event.',variations=['Other concrete community events and relevant reasons are acceptable.'],failures=['Merely attending someone else’s event does not express the organizer use.','Missing reason earns content 0 while a correct 搞活动 may still earn usage 2.'],situations={'introduction':'School organizes music events.','receptive':'Library puts on a reading event while narrator only borrows books.','speaking':'Coworkers plan a company welcome event.','writing':'Community dancing suggestion to meet new neighbors.'},comparison='All four use event organizing as the lexical action, but institutions, purposes, roles and event types differ. School music illustration is not library story preparation; company welcome planning is not a neighborhood social recommendation. Writing differs from receptive in community integration versus library reading programming. Only listening/reading share the same situation.',dependency='Tests organizing versus attending/not attending the same reading event; all options share the event referent. Preparation details support the scene but do not explicitly paraphrase the organizational role.')
if __name__=='__main__':
 results=[]
 for eid in sys.argv[1:] or ['e000657']:results.append(make(eid,DATA[eid]))
 if len(results)==5:starter.save(BASE/'handoffs/AUTH-656-660-v2.json',dict(author_identity='AUTH-656-660-v2',actual_model=None,entries=results,independent_approval=False))
