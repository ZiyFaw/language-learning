import datetime,hashlib,json,pathlib
C=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content')
B=C/'staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b'
def read(p):return json.loads(p.read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def content(a):return hashlib.sha256(json.dumps({k:v for k,v in a.items() if k not in ('status','review_refs')},ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
l=read(B/'v2-ledger.json');versions={};latest={};mechanical=set();decisions={}
for jid,j in l['jobs'].items():
    if not j.get('assembled_source'):continue
    p=C/j['assembled_source'];assert digest(p)==j['assembled_sha256']
    for line in p.read_text().splitlines():
        a=json.loads(line);key=(a['id'],a['revision']);assert key not in versions
        versions[key]={'asset':a,'source':j['assembled_source'],'job_id':jid,'content_sha256':content(a)}
        if a['id'] not in latest or a['revision']>latest[a['id']]['asset']['revision']:latest[a['id']]=versions[key]
    if j.get('mechanical_report'):
        for r in read(C/j['mechanical_report'])['records']:
            if r['passed']:mechanical.add((r['asset_id'],r['revision'],r['content_sha256']))
for jid,j in l['jobs'].items():
    paths=j.get('retained_review_paths',[])+([j['review_path']] if j.get('review_path') else [])
    for raw in paths:
        p=C/raw
        if raw==j.get('review_path'):assert digest(p)==j['review_sha256']
        r=read(p)
        for d in r.get('assets',[]):
            k=(d['asset_id'],d.get('revision',d.get('input_revision')),d.get('input_content_sha256',d.get('content_sha256')))
            decisions.setdefault(k,[]).append({'decision':d['decision'],'review_path':raw,'reviewer_identity':r['reviewer_identity']})
counts={'authored':len(latest),'mechanically_valid':0,'independently_asset_reviewed':0,'accepted_draft':0,'human_approved':0,'integrated':0}
for aid,x in latest.items():
    a=x['asset'];k=(aid,a['revision'],x['content_sha256']);x['mechanical_passed']=k in mechanical;x['review_decisions']=decisions.get(k,[])
    x['accepted_draft']=x['mechanical_passed'] and any(d['decision']=='accepted_draft' for d in x['review_decisions'])
    counts['mechanically_valid']+=x['mechanical_passed'];counts['independently_asset_reviewed']+=bool(x['review_decisions']);counts['accepted_draft']+=x['accepted_draft']
l['progress']=counts;l['last_reconciled_at']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(B/'v2-ledger.json').write_text(json.dumps(l,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(counts))
