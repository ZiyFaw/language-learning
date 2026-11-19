import copy, json, sys
from pathlib import Path
ROOT = Path('/workspace/language-learning')
sys.path.insert(0, str(ROOT/'content/production/starter'))
import starter
PACKET = ROOT/'content/staging/parallel/range-e000601-e000700/5264ad76726820e6e51f4ec85d2990e9/v2/packets/REPAIR-661-665-v2.json'
PACK = starter.read(PACKET)

def field(a, path):
    return next(f['segments'] for f in a['field_segments'] if f['path']==path)

def replace_field(a, path, text, segments):
    obj = a
    for key in path[:-1]: obj = obj[key]
    obj[path[-1]] = text
    next(f for f in a['field_segments'] if f['path']==path)['segments'] = copy.deepcopy(segments)

def S(surface, pinyin, gloss, eid=None):
    return dict(surface=surface, entry_id=eid, pinyin=pinyin, gloss=gloss)

def build(item):
    sem = starter.read(ROOT/item['source_semantic'])
    eid = item['entry_id']
    # Only contextual, explicitly inspected roles are corrected, rather than
    # applying withdrawn candidate files wholesale.
    for kind in ['listening','reading']:
        a=sem[kind]
        if eid in ['e000661','e000662','e000663','e000664']:
            for t in a['segments']:
                if t['surface']=='有': t['gloss']='there is/are'
        if eid in ['e000661','e000664','e000665']:
            for t in field(a,['payload','questions',0,'explanation','zh']):
                if t['surface']=='表示': t['gloss']='indicate'
        if eid in ['e000662','e000665']:
            for t in a['segments']:
                if t['surface']=='会面': t['gloss']='meet'
        if eid=='e000663':
            # The second 和 joins a prepositional phrase, not coordinated nouns.
            for n,t in enumerate(a['segments']):
                if t['surface']=='和' and a['segments'][n-1]['surface']=='再': t['gloss']='with'
                if t['surface']=='安排': t['gloss']='arrangements'
            for t in field(a,['payload','scenario','zh']):
                if t['surface']=='安排': t['gloss']='arrangements'
            for t in field(a,['payload','questions',0,'options',0,'text','zh']):
                if t['surface']=='出': t['gloss']='exert (force)'
        if eid=='e000665':
            for t in field(a,['payload','questions',0,'explanation','zh']):
                if t['surface']=='努力': t['gloss']='effort'
    if eid in ['e000662','e000663']:
        for path in [['payload','task','zh'],['payload','expectations','zh']]:
            for t in field(sem['writing'],path):
                if t['surface']=='建议': t['gloss']='suggestion'
    if eid=='e000663':
        for f in [{'segments':sem['writing']['segments']}]+sem['writing']['field_segments']:
            for t in f['segments']:
                if t['surface']=='训练': t['gloss']='train'
    openings = {'e000661':'We have a plan.', 'e000662':"Let me introduce my mother’s work.",
                'e000663':'Let me talk about my older brother.', 'e000664':'This is Teacher Chen.',
                'e000665':'Teacher, I have some news.'}
    sem['speaking']['payload']['opening']['en']=openings[eid]
    # New Chinese is segmented from these explicit author-selected pieces.
    vocab={}
    for a in sem.values():
        for f in [{'segments':a['segments']}]+a['field_segments']:
            for t in f['segments']: vocab.setdefault(t['surface'],copy.deepcopy(t))
    extra=[
        ('厨房','chu2 fang2','kitchen'),('拧开','ning3 kai1','twist open'),
        ('紧','jin3','tight'),('瓶盖','ping2 gai4','bottle cap'),('力气','li4 qi5','physical strength'),
        ('以前','yi3 qian2','previously'),('担任','dan1 ren4','serve as'),
        ('不再','bu2 zai4','no longer'),('还','hai2','still'),('没有','mei2 you3','not yet'),
        ('离任','li2 ren4','leave office'),('将来','jiang1 lai2','in the future'),
        ('没','mei2','not yet'),('上任','shang4 ren4','take office'),
        ('旧书','jiu4 shu1','used books'),('义卖','yi4 mai4','charity sale'),
        ('组织','zu3 zhi3','organize'),('筹到','chou2 dao4','raise successfully'),
        ('了','le5','completed-action marker'),('足够','zu2 gou4','enough'),('钱','qian2','money'),
    ]
    for x,p,g in extra: vocab[x]=S(x,p,g)
    def seg(parts):
        return [copy.deepcopy(vocab[x]) if x not in '，。？' else S(x,None,None) for x in parts.split('|')]
    def setf(a,path,parts):
        ts=seg(parts); replace_field(a,path,''.join(t['surface'] for t in ts),ts)
    if eid=='e000663':
        a=sem['speaking']; p=a['payload']
        setf(a,['payload','scenario','zh'],'你|在|厨房|看|哥哥|拧开|很|紧|的|瓶盖|。')
        p['scenario']['en']='In the kitchen, you watch your older brother twist open a very tight bottle cap.'
        setf(a,['payload','goal','zh'],'用|力量|很|大|说明|哥哥|的|力气|。')
        p['goal']['en']='Use 力量很大 to describe your older brother’s physical strength.'
        setf(a,['payload','example_response','zh'],'哥哥|的|力量|很|大|，|能|拧开|很|紧|的|瓶盖|。')
        a['text']=p['example_response']['zh']; a['segments']=copy.deepcopy(field(a,['payload','example_response','zh']))
        p['example_response']['en']='My older brother has great physical strength and can twist open a very tight bottle cap.'
        p['example_response']['pinyin']=' '.join(t['pinyin'] or t['surface'] for t in a['segments'])
        # 说说 is one reduplicated verb, with its second syllable unstressed.
        setf(a,['payload','opening','zh'],'我|说|说|哥哥|。')
        t=field(a,['payload','opening','zh']); t[1:3]=[S('说说','shuo1 shuo5','talk briefly about')]
    if eid=='e000664':
        for kind in ['listening','reading']:
            a=sem[kind]; p=a['payload']; q=p['questions'][0]
            # Remove the independent retirement clue while retaining 50–70 Han.
            ts=a['segments']; start=next(n for n,t in enumerate(ts) if t['surface']=='去年')
            del ts[start-1:start+3] # comma, 去年, 已经, 退休; keep sentence stop
            a['text']=''.join(t['surface'] for t in ts)
            p['pinyin']=' '.join(t['pinyin'] or t['surface'] for t in ts)
            p['translation_en']='Teacher Wang is a former principal of this school. This afternoon he is coming to a school history event. Students wait for him at the entrance, ready to hear him tell stories of the school. There are old photographs and books on the table.'
            if kind=='listening': p['turns'][0]['text']=a['text']
            # All alternatives retain 校长; only tenure time/status differs.
            for n,parts,en in [
                (0,'他|以前|担任|校长|，|现在|不再|担任|。','He previously served as principal and no longer holds that role.'),
                (1,'他|现在|担任|校长|，|还|没有|离任|。','He currently serves as principal and has not yet left that role.'),
                (2,'他|将来|担任|校长|，|现在|还|没|上任|。','He will serve as principal in the future and has not yet taken office.')]:
                setf(a,['payload','questions',0,'options',n,'text','zh'],parts)
                q['options'][n]['text']['en']=en
            q['explanation']['en']='原校长 means that he previously held the principal’s office and no longer holds it. All three options concern that same office; 原 distinguishes former tenure from current or future tenure.'
            for t in field(a,['payload','questions',0,'prompt','zh']):
                if t['surface']=='和': t['gloss']='with'
        a=sem['writing']; p=a['payload']
        for t in a['segments']:
            if t['surface']=='建议': t['gloss']='suggest'
        for key in ['task','expectations']:
            setf(a,['payload',key,'zh'],'报纸|编辑|需要|采访|客人|。|张老师|以前|担任|校长|，|现在|已经|退休|。|用|原|校长|写出|邀请|张老师|的|建议|，|并|说明理由|。')
            p[key]['en']='A newspaper editor needs to interview a guest. Teacher Zhang previously served as principal and is now retired. Use 原校长 to write a suggestion to invite Teacher Zhang and explain your reason for inviting him.'
            for t in field(a,['payload',key,'zh']):
                if t['surface']=='建议': t['gloss']='suggestion'
    if eid=='e000665':
        a=sem['speaking']; p=a['payload']
        setf(a,['payload','scenario','zh'],'朋友|组织|旧书|义卖|，|筹到|了|足够|的|钱|。|你|向|老师|介绍|。')
        p['scenario']['en']='Your friend organized a used-book charity sale and raised enough money. Tell the teacher about it.'
        setf(a,['payload','goal','zh'],'用|取得|成功|说明|义卖|结果|。')
        p['goal']['en']='Use 取得成功 to report the outcome of the charity sale.'
        setf(a,['payload','example_response','zh'],'朋友|的|旧书|义卖|取得|成功|。')
        p['example_response']['en']='My friend’s used-book charity sale achieved success.'
        a['text']=p['example_response']['zh']; a['segments']=copy.deepcopy(field(a,['payload','example_response','zh']))
        p['example_response']['pinyin']=' '.join(t['pinyin'] or t['surface'] for t in a['segments'])
        setf(a,['payload','common_mistakes',0,'mistake'],'朋友|的|义卖|成功|取得|。')
        setf(a,['payload','common_mistakes',0,'correction'],'朋友|的|义卖|取得|成功|。')
    return sem

if __name__=='__main__':
    for item in PACK['items']:
        if len(sys.argv)>1 and sys.argv[1]!=item['entry_id']: continue
        predecessor=starter.read(ROOT/item['bundle_path'])
        assert starter.file_hash(ROOT/item['bundle_path'])==item['bundle_sha256']
        assert starter.digest({k:predecessor[k] for k in ['objective','job','assets']})==item['job']['predecessor_sha256']
        sem=build(item)
        revised=starter.revise(predecessor,item['job'],sem)
        assert not starter.validate_bundle(revised)
        assert all(a['revision']==2 for a in revised['assets'])
        if '--seal' in sys.argv: starter.save(ROOT/item['output'],sem)
        print(json.dumps({'entry_id':item['entry_id'],'output':item['output'],'sha256':starter.digest(sem),'dry_run':'starter.revise exact predecessor/job passed','han':revised['assets'][0]['difficulty']['han_characters']},ensure_ascii=False))
