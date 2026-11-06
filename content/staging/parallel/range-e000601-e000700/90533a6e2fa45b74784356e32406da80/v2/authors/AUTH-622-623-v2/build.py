"""Owned semantic authoring; all chunks/readings/glosses below are author-chosen."""
import json, sys, copy, hashlib
from pathlib import Path
ROOT=Path.cwd()
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter, field_coverage
BASE=Path('content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2')
PACK=json.loads((BASE/'packets/AUTH-622-623-v2.json').read_text())
OWN=BASE/'authors/AUTH-622-623-v2'
# This is a hand-authored contextual phrase table, never a dictionary lookup.
TABLE='''
先生~xian1 sheng5~Mr.; polite title after a man's surname
关注~guan1 zhu4~pay attention to; follow developments closely
陈~chen2~Chen (supplied surname)
周~zhou1~Zhou (supplied surname)
刘~liu2~Liu (supplied surname)
孙~sun1~Sun (supplied surname)
欢迎~huan1 ying2~welcome
您~nin2~you (courteous address)
来~lai2~come to
社区~she4 qu1~community
手工~shou3 gong1~crafts
展示~zhan3 shi4~demonstration
读~du2~read
例句~li4 ju4~example sentence
理解~li3 jie3~understand
用法~yong4 fa3~usage
姓氏~xing4 shi4~surname
后~hou4~after
用于~yong4 yu2~used for
礼貌地~li3 mao4 de5~courteously
称呼~cheng1 hu5~address; call someone by a title
成年~cheng2 nian2~adult
男子~nan2 zi3~man
的~de5~modifier or possessive linker
称谓~cheng1 wei4~title or form of address
听~ting1~listen to
录音~lu4 yin1~recording
回答~hui2 da2~answer
这个~zhe4 ge5~this
问题~wen4 ti2~question
短文~duan3 wen2~short passage
失物招领处~shi1 wu4 zhao1 ling3 chu4~lost-property desk
职员~zhi2 yuan2~clerk
对~dui4~to (person being addressed)
认领人~ren4 ling3 ren2~claimant
说话~shuo1 hua4~speak
请~qing3~please (polite request marker)
在~zai4~at; in (location)
这里~zhe4 li3~here
等~deng3~wait
我~wo3~I; me
去~qu4~go to
取~qu3~retrieve
雨伞~yu3 san3~umbrella
好~hao3~all right
谢谢~xie4 xie5~thank you
蓝色~lan2 se4~blue
左边~zuo3 bian5~left-hand side
柜子~gui4 zi5~cabinet
里~li3~inside
这边~zhe4 bian1~this side
有~you3~there is; have
椅子~yi3 zi5~chair
可以~ke3 yi3~may; can (permission)
坐~zuo4~sit
着~zhe5~durative marker for seated posture
这里的~zhe4 li3 de5~in this context
表达~biao3 da2~express; convey
哪种~na3 zhong3~which kind of
意思~yi4 si5~meaning
礼貌~li3 mao4~courtesy; courteous
姓~xing4~have the surname
男士~nan2 shi4~man (courteous term)
说明~shuo1 ming2~state; indicate
人~ren2~person
是~shi4~is (identification)
教师~jiao4 shi1~teacher
丈夫~zhang4 fu5~husband
只是~zhi3 shi4~only serves as
男性~nan2 xing4~male
不说明~bu4 shuo1 ming2~does not state
职业~zhi2 ye4~occupation
或~huo4~or
婚姻关系~hun1 yin1 guan1 xi4~marital relationship
开口~kai1 kou3~begin speaking
完成~wan2 cheng2~complete
任务~ren4 wu5~task
公共步道~gong1 gong4 bu4 dao4~public walkway
上~shang4~on
一名~yi4 ming2~one (person-counting phrase)
掉了~diao4 le5~has dropped (completed event)
入场券~ru4 chang3 quan4~entry ticket
先~xian1~first
用~yong4~use
加~jia1~plus; add
再~zai4~then
提醒~ti2 xing3~alert; remind
他~ta1~him; he
你~ni3~you
主动~zhu3 dong4~on your own initiative
提醒他~ti2 xing3 ta1~alert him
顺序~shun4 xu4~order
错误~cuo4 wu4~incorrect
应为~ying1 wei2~should be
写~xie3~write
短消息~duan3 xiao3 xi1~short message
并~bing4~and
给出~gei3 chu1~give; provide
原因~yuan2 yin1~reason
给~gei3~to (recipient)
维修协调员~wei2 xiu1 xie2 tiao2 yuan2~maintenance coordinator
写信~xie3 xin4~write a message
开头~kai1 tou2~at the beginning
请求~qing3 qiu2~request
修~xiu1~repair
走廊~zou3 lang2~corridor
灯~deng1~light
解释~jie3 shi4~explain
为什么~wei4 shen2 me5~why
需要~xu1 yao4~need
维修~wei2 xiu1~repair; maintenance
因为~yin1 wei4~because
晚上~wan3 shang5~at night
很暗~hen3 an4~is dark
居民~ju1 min2~residents
看不清~kan4 bu5 qing1~cannot see clearly (fixed supplied phrase)
台阶~tai2 jie1~steps
注意~zhu4 yi4~pay attention to
事情~shi4 qing5~matter; issue
怎样~zen3 yang4~how
发展~fa1 zhan3~develop
望远镜~wang4 yuan3 jing4~telescope
发射~fa1 she4~launch
项目~xiang4 mu4~project
进展~jin4 zhan3~progress; developments
消费者~xiao1 fei4 zhe3~consumer
小组~xiao3 zu3~group
周三~zhou1 san1~Wednesday
开会~kai1 hui4~hold a meeting
会议~hui4 yi4~meeting
地点~di4 dian3~location
东街~dong1 jie1~East Street
二楼~er4 lou2~second floor
小会议室~xiao3 hui4 yi4 shi4~small meeting room
产品~chan3 pin3~product
召回~zhao4 hui2~recall
调查~diao4 cha2~investigation
下一次~xia4 yi1 ci4~next
周六~zhou1 liu4~Saturday
上午~shang4 wu3~morning
十点~shi2 dian3~ten o'clock
不变~bu4 bian4~unchanged
这句话~zhe4 ju4 hua4~this sentence
主要~zhu3 yao4~primarily
与~yu3~with; in relation to
什么~shen2 me5~what
关系~guan1 xi4~relationship
留意~liu2 yi4~pay attention to
执行~zhi2 xing2~carry out
工作~gong1 zuo4~work
回避~hui2 bi4~avoid
消息~xiao1 xi5~news; updates
表示~biao3 shi4~express; indicate
并不~bing4 bu4~does not (emphatic negation)
断言~duan4 yan2~assert
负责~fu4 ze2~be responsible for
防洪准备~fang2 hong2 zhun3 bei4~flood preparation
志愿者~zhi4 yuan4 zhe3~volunteer
简报~jian3 bao4~briefing
协调员~xie2 tiao2 yuan2~coordinator
分配~fen1 pei4~assign; distribute
信息~xin4 xi1~information
你的~ni3 de5~your
重点~zhong4 dian3~focus; priority
河流~he2 liu2~river
水位~shui3 wei4~water level
变化~bian4 hua4~change
主语~zhu3 yu3~subject
宾语~bin1 yu3~object
报告~bao4 gao4~report
测量~ce4 liang2~measure
导师~dao3 shi1~adviser
奖学金~jiang3 xue2 jin1~scholarship
评选~ping2 xuan3~selection process
教育~jiao4 yu4~education
费用~fei4 yong4~expenses
安排~an1 pai2~plan; arrange
学费~xue2 fei4~tuition fees
预算~yu4 suan4~budget
对我~dui4 wo3~toward me (erroneous object frame here)
'''
D={}
for line in TABLE.strip().splitlines():
    s,p,g=line.split('~');D[s]=(p,g)
D.update({x:(None,None) for x in '，。：“”？、；！+（）'})
ANNOT={}
ACTIVE_ENTRY=None
def C(marked):
    chunks=marked.split('|'); txt=''.join(chunks)
    seg=[]
    for s in chunks:
        if s not in D: raise KeyError('Missing author annotation '+repr(s))
        p,g=D[s]
        if ACTIVE_ENTRY=='e000623' and s=='上' and '简报' in chunks: g='at (the briefing)'
        if ACTIVE_ENTRY=='e000623' and s=='的':
            prev=chunks[chunks.index(s)-1]
            g='possessive linker' if prev in ('您','我','职员','你') else 'modifier linker'
        seg.append(dict(surface=s,entry_id=None,gloss=g,pinyin=p))
    if txt in ANNOT: assert ANNOT[txt]==seg
    ANNOT[txt]=seg
    return txt

def B(marked,en):return dict(zh=C(marked),en=en)
def pinyin(text):return ' '.join(s['pinyin'] or s['surface'] for s in ANNOT[text])
def item(text,ins,payload,grammar):return dict(text=text,instructions=ins,payload=payload,grammar_prerequisites=grammar)
def intro(ex,en,meaning,usage):
    return item(ex,B('读|例句|，|理解|用法|。','Read the example and understand the usage.'),dict(explanation_en=meaning[1],meaning_zh=C(meaning[0]),example=dict(zh=ex,pinyin=pinyin(ex),en=en),usage_notes=usage,pronunciation_notes=['Use the frozen numbered citation reading; support readings are explicitly scaffolded.']),['g-svo','g-possessive-de'])
def receptive(turns,scenario,q,translation,grammar):
    C('听|录音|，|回答|这个|问题|。'); C('读|短文|，|回答|这个|问题|。')
    text='\n'.join(t['text'] for t in turns)
    seg=[]
    for t in turns:seg+=ANNOT[t['text']]
    ANNOT[text]=seg
    payload=dict(scenario=scenario,questions=[q],speakers=[dict(id='clerk',role='Lost-property clerk'),dict(id='claimant',role='Adult male claimant surnamed Zhou')] if len(turns)>1 else [dict(id='group',role='Consumer-group spokesperson')],turns=turns,delivery_notes=['Clear conversational delivery with natural pauses; no audio has been produced.'],pronunciation_notes=['Use citation readings in the supplied scaffolds; natural connected-speech tone changes may occur.'],pinyin=pinyin(text),translation_en=translation)
    a=item(text,PACK['receptive_directions']['listening'],payload,grammar)
    b=item(text,PACK['receptive_directions']['reading'],{k:copy.deepcopy(v) for k,v in payload.items() if k in ('scenario','questions','pinyin','translation_en')},grammar)
    return a,b

def speak(scenario,goal,opening,ex,en,mistake,correction,grammar):
    return item(ex,B('开口|完成|任务|。','Speak to complete the task.'),dict(scenario=scenario,goal=goal,opening=opening,example_response=dict(zh=ex,en=en,pinyin=pinyin(ex)),reference_visibility='post_submission_only',completion_protocol='rehearsal_only',common_mistakes=[dict(mistake=C(mistake),correction=C(correction))]),grammar)
def write(task,construction,ex,explanation,variation,failures,content,usage,grammar):
    return item(ex,B('写|短消息|，|并|给出|原因|。','Write a short message and give a reason.'),dict(task=task,target_construction=construction,expectations=task,reference_response=ex,reference_explanation=explanation,acceptable_variation=variation,common_failures=failures,content_guidance=content,usage_guidance=usage,reference_visibility='post_submission_only',feedback_visibility='post_submission_only',reason_required=True,missing_reason_content_score=0,thin_reason_content_score=1),grammar)

def build622():
    ex=C('陈|先生|，|欢迎|您|来|社区|手工|展示|。')
    out={'introduction':intro(ex,'Mr. Chen, welcome to the community craft demonstration.',('用于|礼貌地|称呼|成年|男子|的|称谓|。','先生 is Mr., a polite title placed after a man’s surname when addressing him.'),['The host welcomes an invited adult male craft demonstrator surnamed Chen. The surname precedes the title.','The title here does not assert an occupation or marital relationship.','The address formula is explicitly taught. Pronounce xian1 sheng5, with neutral-tone sheng.'])}
    turns=[dict(speaker='clerk',text=C('周|先生|，|请|在|这里|等|，|我|去|取|您|的|雨伞|。')),dict(speaker='claimant',text=C('好|，|谢谢|。|我|的|蓝色|雨伞|在|左边|的|柜子|里|。')),dict(speaker='clerk',text=C('这边|有|椅子|，|您|可以|坐|着|等|。')),dict(speaker='claimant',text=C('好|，|我|在|这里|等|，|谢谢|您|。'))]
    q=dict(id='q1',prompt=B('这里的|称谓|表达|哪种|意思|？','What does the title convey here?'),options=[dict(id='A',text=B('礼貌地|称呼|姓|周|的|男士|。','It courteously addresses the man surnamed Zhou.')),dict(id='B',text=B('礼貌地|说明|姓|周|的|人|是|教师|。','It courteously states that the man surnamed Zhou is a teacher.')),dict(id='C',text=B('礼貌地|说明|姓|周|的|人|是|职员|的|丈夫|。','It courteously states that the man surnamed Zhou is the clerk’s husband.'))],answer='A',explanation=B('这里的|先生|只是|男性|称谓|，|不说明|职业|或|婚姻关系|。','Here the surname-plus-title provides courteous male address. It does not assert his occupation or his relationship to the clerk; he could independently hold such roles.'),evidence_quote=C('周|先生|，|请|在|这里|等'),target_dependent=True)
    out['listening'],out['reading']=receptive(turns,B('失物招领处|的|职员|对|认领人|说话|。','A lost-property clerk speaks to a claimant.'),q,'Mr. Zhou, please wait here while I go and retrieve your umbrella.\nAll right, thank you. My blue umbrella is in the cabinet on the left.\nThere is a chair on this side; you may sit and wait.\nAll right, I will wait here. Thank you.',['g-svo','g-location-zai','g-possessive-de','g-you'])
    sx=C('刘|先生|，|您|的|入场券|掉了|。')
    out['speaking']=speak(B('公共步道|上|，|一名|姓|刘|的|成年|男子|掉了|入场券|。','On a public walkway, an adult man surnamed Liu has dropped his entry ticket.'),B('先|用|姓氏|加|先生|称呼|他|，|再|提醒|他|。','Address him with surname + 先生, then alert him to the dropped ticket.'),B('你|主动|开口|提醒他|。','You initiate the alert; use 入场券 for entry ticket and 掉了 for has dropped.'),sx,'Mr. Liu, you have dropped your entry ticket.','先生|刘|，|您|的|入场券|掉了|。','刘|先生|，|您|的|入场券|掉了|。',['g-svo','g-possessive-de','g-aspect-le'])
    wx=C('孙|先生|，|请|修|走廊|的|灯|，|因为|晚上|走廊|很暗|。')
    out['writing']=write(B('给|姓|孙|的|成年|男性|维修协调员|写信|。|开头|用|姓氏|加|先生|称呼|他|，|请求|修|走廊|的|灯|，|并|解释|为什么|需要|维修|。','Write directly to the adult male maintenance coordinator surnamed Sun. Open with his surname + 先生, request repair of the corridor light, and explain why the repair is needed.'),'Surname + 先生 as direct address, followed by a repair request and an explicit reason.',wx,'The opening directly addresses Mr. Sun. The request specifies the corridor light, and the because-clause explains that the corridor is dark at night.',['A different explicit, relevant consequence for residents is acceptable.','Alternative natural request wording is acceptable; surname + title direct address and a stated reason are required.'],['Missing the stated reason scores content 0.','Reversing title and surname fails the selected address form.'],{'0':'No relevant repair request, or the required reason is absent.','1':'A repair request and a stated but thin or unclear reason.','2':'Requests corridor-light repair and clearly explains a relevant reason.'},{'0':'The required surname + title address is absent or unusable.','1':'Recognizable intended surname + title address with an ordering or form error.','2':'Correct surname + 先生 direct address, with understandable supporting clauses.'},['g-svo','g-possessive-de','g-reason-yinwei','g-time-before-verb'])
    return out

def build623():
    ex=C('我|关注|望远镜|发射|项目|的|进展|。')
    out={'introduction':intro(ex,'I follow the progress of the telescope launch project closely.',('注意|事情|怎样|发展|。','关注 means to pay attention to, or follow closely, the developments of an issue or process.'),['An astronomy hobbyist shares this scientific interest with a friend.','Use explicit subject + 关注 + process/development object. This attention does not by itself claim participation, worry or endorsement.','This lesson excludes the separate social-media follow operation. Use guan1 zhu4.'])}
    passage=C('消费者|小组|周三|开会|。|会议|地点|是|东街|二楼|的|小会议室|。|小组|关注|产品|召回|调查|的|进展|。|下一次|会议|是|周六|上午|十点|，|地点|不变|。')
    q=dict(id='q1',prompt=B('“|小组|关注|产品|召回|调查|的|进展|”|这句话|主要|说明|小组|与|调查|有|什么|关系|？','In the sentence about the investigation’s progress, what relationship of the group to the investigation is stated?'),options=[dict(id='A',text=B('说明|小组|执行|调查|工作|。','It states that the group carries out the investigation.')),dict(id='B',text=B('说明|小组|留意|调查|进展|。','It states that the group follows the investigation’s developments closely.')),dict(id='C',text=B('说明|小组|回避|调查|消息|。','It states that the group avoids news of the investigation.'))],answer='B',explanation=B('关注|表示|留意|进展|，|并不|断言|小组|负责|调查|工作|。','关注 states attention to developments. It does not itself assert that the group conducts the investigation, although attention and investigation work could coexist. It also does not express avoiding updates.'),evidence_quote=C('小组|关注|产品|召回|调查|的|进展|。'),target_dependent=True)
    out['listening'],out['reading']=receptive([dict(speaker='group',text=passage)],B('消费者|小组|报告|会议|信息|。','A consumer group gives meeting information in an update.'),q,'The consumer group meets on Wednesday. The meeting location is the small meeting room on the second floor on East Street. The group follows the progress of the product-recall investigation closely. The next meeting is at ten on Saturday morning, at the same location.',['g-svo','g-time-before-verb','g-shi','g-possessive-de','g-negation-bu'])
    sx=C('我|关注|河流|水位|的|变化|。')
    out['speaking']=speak(B('防洪准备|志愿者|简报|上|，|协调员|分配|信息|工作|。|你的|重点|是|河流|水位|变化|。','At a flood-preparation volunteer briefing, a coordinator is assigning information work. Your focus is changes in the river water level.'),B('用|主语|加|关注|加|宾语|报告|你的|重点|。','Report your focus using subject + 关注 + object. Say that you are following changes in the river water level.'),B('你|主动|对|协调员|开口|。','You initiate your report to the coordinator. 河流水位的变化 means changes in the river water level; you are reporting attention, without claiming measurement duties.'),sx,'I am following changes in the river water level.','河流|水位|的|变化|关注|我|。','我|关注|河流|水位|的|变化|。',['g-svo','g-possessive-de','g-shi'])
    wx=C('我|关注|奖学金|评选|的|进展|，|因为|我|需要|安排|学费|预算|。')
    out['writing']=write(B('给|导师|写|短消息|。|用|主语|加|关注|加|宾语|说明|你|关注|奖学金|评选|的|进展|，|并|给出|与|教育|费用|安排|有|关系|的|原因|。','Write a short update to your adviser. Use subject + 关注 + object to state that you are following the progress of scholarship selection, and give an explicit reason connected to planning educational expenses.'),'Explicit subject + 关注 + scholarship-selection progress object, with a stated education-expense reason.',wx,'The sentence names the selection process as the focus of attention and explains why it matters: tuition budgeting. No scholarship result is invented.',['A different clear education-expense planning reason is acceptable.','One sentence with 因为 or two linked sentences with an explicit reason are acceptable.'],['No reason scores content 0.','Stating that the scholarship has been awarded is unsupported by the task.','Reversing the attention-giver and the process makes the target relation wrong.'],{'0':'The required reason is missing, or the response does not address scholarship-selection progress.','1':'The focus is relevant and a reason is stated, but its connection to education-expense planning is thin.','2':'States attention to scholarship-selection progress and explains a clear education-expense planning reason.'},{'0':'关注 is absent or expresses the wrong subject–object relation.','1':'The intended subject + 关注 + process relation is recognizable but has a form error.','2':'Uses an explicit subject + 关注 + scholarship-selection progress object correctly.'},['g-svo','g-possessive-de','g-reason-yinwei'])
    return out

if __name__=='__main__':
    selected=sys.argv[1:] or ['e000622','e000623']
    for entry in selected:
        ACTIVE_ENTRY=entry
        sem={'e000622':build622,'e000623':build623}[entry]()
        packet=next(x for x in PACK['items'] if x['entry_id']==entry)
        for kind,a in sem.items():
            def targetify(segments):
                result=copy.deepcopy(segments)
                for s in result:
                    if s['surface']==('先生' if entry=='e000622' else '关注'):s['entry_id']=entry
                return result
            a['segments']=targetify(ANNOT[a['text']])
            a['field_segments']=[dict(path=p,segments=targetify(ANNOT[v])) for p,v in field_coverage.discover_fields(a)]
        # Preflight in memory, then exclusive final save and validation of saved bytes.
        pre=starter.assemble(packet['objective'],packet['job'],sem)
        assert starter.validate_bundle(pre)==[]
        path=Path(packet['semantic_output'])
        starter.save(path,sem)
        saved=json.loads(path.read_text())
        final=starter.assemble(packet['objective'],packet['job'],saved)
        assert starter.validate_bundle(final)==[]
        report=dict(entry_id=entry,semantic_path=str(path),sha256=starter.file_hash(path),saved_byte_assemble='passed',saved_byte_validate_bundle='passed',han_characters=sum('\u3400'<=c<='\u9fff' for c in saved['listening']['text']))
        starter.save(OWN/(entry+'-validation.json'),report)
        print(json.dumps(report))
