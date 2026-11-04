"""Apply independent review fixes to the immutable v1 snapshot, producing revision 2."""
import json,hashlib,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
old=HERE/'revisions/assets-v1.jsonl'
if not old.exists():
    old.parent.mkdir(exist_ok=True)
    old.write_bytes((HERE/'assets.jsonl').read_bytes())
rows=[json.loads(l) for l in old.read_text().splitlines()]
byid={a['id']:a for a in rows}
a=byid['a-000001-reading-001'];a['payload']['questions'][2]['prompt']['en']='How do they clean up after cooking?'
a=byid['a-000003-reading-008'];a['payload']['questions'][2]['prompt']['zh']='她为什么保存第一封短短的信？'
a=byid['a-000004-reading-001'];a['payload']['scenario']={'en':'Arranging a meeting by phone','zh':'电话里约时间'}
a['text']='今天星期一，小东打电话约朋友：“明天上午十点，在门口见。”朋友认真记下约定的时间，又问了一次地点。小东提醒，今天不用过去，免得白跑一趟。两个人都确认清楚了才挂电话。'
qq=a['payload']['questions'][0];qq['explanation']={'en':'The call happens on Monday. 明天 means the next day relative to that call, so the appointment is Tuesday.','zh':'打电话时是星期一。“明天”是打电话这一天的下一天，所以约定在星期二。'}
a=byid['a-000004-reading-007'];a['payload']['scenario']={'en':'Reading a message later','zh':'晚些时候才看到消息'}
a['text']='星期日晚上，小青写消息给小方：“明天带上那本书吧。”小方睡前没有看手机，星期一早上才发现这条消息。她先看清发送时间，再准备书，免得把消息里的时间理解错了。'
qs=a['payload']['questions'];qs[0]['explanation']={'en':'明天 is anchored to Sunday evening, when Xiaoqing wrote the message, so it refers to Monday even though Xiaofang reads it later.','zh':'“明天”以小青发消息的星期日为起点，所以指星期一，不能按小方读消息的时间再推一天。'}
qs[1]['evidence_quote']='星期一早上才发现这条消息。';qs[1]['explanation']={'en':'The text says she only notices the message on Monday morning.','zh':'文中说她星期一早上才发现这条消息。'}
qs[2].update({'prompt':{'en':'Why does Xiaofang check when the message was sent?','zh':'小方为什么先看消息的发送时间？'},'options':[{'id':'A','text':{'en':'To avoid misunderstanding which day was meant','zh':'免得理解错约定的日子'}},{'id':'B','text':{'en':'To find the price of the book','zh':'查书的价格'}},{'id':'C','text':{'en':'To check who owns the phone','zh':'看看手机是谁的'}}],'answer':'A','explanation':{'en':'She checks the sending time so she will not misinterpret the time in the message.','zh':'她看发送时间，是为了不把消息里的时间理解错。'},'evidence_quote':'她先看清发送时间，再准备书，免得把消息里的时间理解错了。','target_dependent':False})
a['payload']['author_support_glosses']=[{'surface':'发送时间','gloss':'time the message was sent'},{'surface':'理解错','gloss':'misunderstand'}]
# Other specific independent-review repairs.
def replace_option(aid, qi, old_en, new_en, new_zh):
    for op in byid[aid]['payload']['questions'][qi]['options']:
        if op['text']['en']==old_en:op['text']={'en':new_en,'zh':new_zh};return
    raise ValueError((aid,old_en))
replace_option('a-000001-reading-001',0,'Both people cook rice','Both Xiaolin and Xiaozhou','小林和小周')
replace_option('a-000002-reading-004',2,'To wash the book','To serve the finished soup','盛做好的汤')
replace_option('a-000004-reading-003',2,'Large cups cannot hold water','The large cup costs too much','大杯子太贵')
replace_option('a-000004-reading-012',2,'Writes a new textbook','Copies the difficult question again','又抄一遍不会的题')
byid['a-000003-reading-002']['payload']['questions'][0]['prompt']['en']='On which day was the bread Xiaoqing chooses made?'
byid['a-000003-reading-007']['related_asset_ids']=['a-000003-writing-005']
byid['a-000003-reading-007']['family_review']={'status':'related_story_requires_shared_family','selection_exclusion_until_adjudicated':True,'reason':'Shop history with one table years ago and expanded seating now overlaps writing005.'}
byid['a-000001-reading-009']['related_asset_ids']=['a-000001-listening-003']
byid['a-000001-reading-009']['family_review']={'status':'related_context_requires_review','selection_exclusion_until_adjudicated':True,'reason':'Blue/black umbrella ownership and drying at doorway context overlaps listening003.'}
NAMES={
'e000001':['林周','雨安','方','文杰','海宁','美东','乐青','月何','川河','岚江','成夏','兰文'],
'e000002':['平佳','安于','莉明','芳杰','辰林','河川','夕晴','卓宁','北南','章杨','雨文','远秋'],
'e000003':['玲','清','玉','宇','宁','雨','','岚','','','',''],
'e000004':['东','雨','丹','琳','秋','周','青方','竹叶','梅','方乔','安','清']}

for a in rows:
    a['revision']=2;a['lineage']['supersedes']=a['id']+'@1';a['lineage']['prompt_version']='READ-0001-review-repair-0.1.0'
    a['lineage']['revision_reason']='Independent model review corrections plus explicit entity and grammar-scaffold annotations.'
    a['status'].update({'mechanical':'pending','model_review':'pending','human_review':'pending','publication':'draft'})
    t=a['text'];p=a['payload']
    p['named_entities']=[{'surface':'小'+n,'kind':'fictional_person','gloss':'fictional person name'} for n in NAMES[a['entry_id']][int(a['id'][-3:])-1]]
    learner_fields=t+' '+json.dumps(p['questions'],ensure_ascii=False)
    p['author_support_glosses']=[x for x in p['author_support_glosses'] if x['surface']!='reference_time' and x['surface'] in learner_fields]
    for qq in p['questions']:
        for op in qq['options']:
            for old,new in [('Today afternoon','This afternoon'),('Today morning','This morning'),('Today evening','This evening')]:
                op['text']['en']=op['text']['en'].replace(old,new)
    if a['sense_id']=='s000004':
        p['assessment_intent']='scaffolded_instructional_comprehension; not validated as independent transfer assessment'
        a['difficulty_notes']='Adult scaffolded reflective discourse; higher discourse load than calendar-day passages. No beginner or transfer-suitability approval.'
        p['unresolved_review_requirements']=['Independent transfer passages without explicit disambiguating commentary remain needed for robust coverage review.']
    exceptions=[]
    def ex(surface,construction):
        if surface in t:exceptions.append({'surface':surface,'construction':construction,'reason':'Outside the narrow foundation grammar list; scaffold explicitly and check actual learner readiness.','review_status':'editorial_proposal_requires_human_review'})
    for term,desc in [('把','把 disposal construction'),('才','才 temporal restriction/later-than-expected focus'),('一边','一边…一边… simultaneous actions'),('一进门就','一…就 immediate succession'),('各做各的','各…各 distributive parallel structure'),('少多了','Degree complement 多了'),('让','让 causative/requested action'),('免得','Purpose clause preventing an unwanted result'),('连','连…都 emphatic inclusion'),('最初','Past-to-present discourse contrast'),('以前','Temporal clause/background with 以前'),('以后','After-event temporal phrase'),('只有','Only/limiting condition construction'),('不是','Negative identification/contrast'),('而是','Corrective contrast 不是…而是…'),('还没','Not yet completion'),('就','Sequence or consequence focus; context-specific interpretation'),('不再','No longer construction'),('不用','Lack of necessity'),('自己','Reflexive reference')]:ex(term,desc)
    for term in ['画过画','上过课','还没看过']:ex(term,'Experiential 过 with explicit contextual predicate')
    for term in ['收拾好','放好','洗好','收好','修好','写下','记下','拿错','看懂','看不懂','学会','找到','找到了','理解错','关不紧','看清','想出来']:
        ex(term,'Result/directional complement or resultative phrase')
    if '先' in t and '再' in t:ex('先','先…再… ordered actions')
    if '“' in t:ex('“','Direct quotation: resolve speaker/addressee and temporal reference')
    if a['sense_id']=='s000004':
        ex('今天','Contrast between a past period and the current period; distinguish from a single calendar day')
    p['declared_grammar_exceptions']=exceptions
    if '因为' in t and 'g-reason-yinwei' not in a['grammar_prerequisites']:a['grammar_prerequisites'].append('g-reason-yinwei')
    if '比' in t and 'g-comparison-bi' not in a['grammar_prerequisites']:a['grammar_prerequisites'].append('g-comparison-bi')
    # Canonical annotations are recalculated by coordinator after this freeze.
    for field in ['tokens','supporting_entry_ids','glossed_exceptions','difficulty','required_known_vocabulary']:
        a.pop(field,None)
    for qq in p['questions']:
        qq.pop('evidence_span',None)
        assert t.count(qq['evidence_quote'])==1,(a['id'],qq['id'],qq['evidence_quote'])
    assert len(p['questions'])==3
    assert any(qq['target_dependent'] for qq in p['questions'])
    for n in p['named_entities']:assert n['surface'] in t
(HERE/'assets.jsonl').write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in rows))
print(json.dumps({'revision':2,'assets':len(rows),'sha256':hashlib.sha256((HERE/'assets.jsonl').read_bytes()).hexdigest()}))
