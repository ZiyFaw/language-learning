import datetime,hashlib,json,pathlib,shutil,sys
C=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content')
R=pathlib.Path('/workspace/mandarin-release-v2-511/content')
B=C/'staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b'
D=B/'V2-COORDINATOR-26f023aa'
def read(p):return json.loads(p.read_text())
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):
    with p.open('x') as f:f.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def rel(p):return p.relative_to(C).as_posix()
sys.path.insert(0,str(R/'tools'));import production_queue as q
jd=B/'V2-AUTH-s000505-REC-26f023aa';p=jd/'assembled/assets.jsonl'
assert h(p)=='bf3d9c35be753ed143344c75deef032c94f3a913f1cc847fc0e0aab6e7bbf4a9'
shutil.copyfile(p,p.with_name('assets-before-context-1.jsonl'))
assets=[json.loads(z) for z in p.read_text().splitlines() if z.strip()];decisions=[]
def override(a,path,surface,pieces,reason):
    obj=a
    for k in path:obj=obj[k]
    assert obj.count(surface)==1
    item={'field_path':path,'surface':surface,'occurrence':1,'pieces':pieces,'reason':reason,'review_reference':'26f023aa lead initial contextual proposal before first independent review; author policy 0.4; exact local phrase and supported pieces, not blanket replacement'}
    a['annotation_overrides'].append(item);decisions.append({'asset_id':a['id'],**item})
for a in assets:
    if a['id']=='a-000512-listening-001':
        for path in [['text'],['payload','questions',1,'explanation','zh']]:override(a,path,'点开始',['点','开始'],'九点 is the clock time and 开始 is begin; 点开 computing is not present in this occurrence.')
    if a['id'] in ['a-000512-listening-002','a-000512-listening-003']:
        override(a,['payload','questions',0,'prompt','zh'],'中的',['中','的'],'报告中/通知中 locates the referent within the report; 的 links the modifier. It is not the zhong4 di4 idiom hit the target.')
    if a['id']=='a-000512-listening-002':
        a['payload']['author_support_glosses'].append({'surface':'另行通知','gloss':'notify later, in a separate notice'})
        decisions.append({'asset_id':a['id'],'field_path':['text'],'surface':'另行通知','gloss':'notify later, in a separate notice','reason':'The meeting location will be notified separately later. Exact attested CC-CEDICT line 19055 supports this contextual verb phrase; no new source or global lexical entry.'})
    if a['id']=='a-000512-reading-001':
        for path in [['text'],['payload','questions',1,'explanation','zh']]:override(a,path,'点开门',['点','开门'],'十点 is the clock time and 开门 means open for business; no clicking action occurs.')
    if a['id']=='a-000512-reading-002':
        for path in [['text'],['payload','questions',2,'explanation','zh']]:override(a,path,'在校门口',['在','校门口'],'在 introduces the physical posting location 校门口; the attributive enrollment item 在校 is not this construction.')
p.write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in assets))
write(jd/'initial-context-decisions-1.json',{'contributor':'26f023aa-lead','semantic_source_preserved':rel(jd/'assets.jsonl'),'raw_author_sha256':h(jd/'assets.jsonl'),'pre_context_path':rel(p.with_name('assets-before-context-1.jsonl')),'pre_context_sha256':h(p.with_name('assets-before-context-1.jsonl')),'decisions':decisions,'approval':'pending fresh independent review','revision_policy':'Initial assembly before first frozen asset review; raw author output and all pre-context bytes retained.'})
rp=B/'V2-REVIEW-LEX-s488-26f023aa/review.json';r=read(rp)
assert h(rp)=='973bb51d8cd880b2991f96502a6818e85c9e6b3f52d1782d900947f66ec5ff1d'
ap=C.parent/r['assignment_path'];assert h(ap)==r['assignment_sha256'];q.verify_hashes(C,read(ap)['input_hashes'])
for raw,sha in r['reviewed_output_hashes'].items():assert h(C/raw)==sha
assert r['reviewer_identity'] not in r['procedural_independence']['actual_semantic_authors']
l=read(B/'v2-ledger.json');j=l['jobs'][r['job_id']]
j.update(state='frozen',completed_at=r['completed_at_utc'],review_path=rel(rp),review_sha256=h(rp),accepted_lexical_scope=r['entry_decisions'],allocated_asset_ids=[],next_action='Create new immutable s488 objective and family plan before future authoring; no assets authored this round.')
old=next(x for x in l['lexical_inventory_decisions'] if x['entry_id']=='e000511')
l.setdefault('historical_lexical_inventory_decisions',[]).append({'decision':old,'review_path':rel(B/'V2-REVIEW-LEX-511-512-26f023aa/review.json'),'review_sha256':h(B/'V2-REVIEW-LEX-511-512-26f023aa/review.json')})
l['lexical_inventory_decisions']=[r['entry_decisions'][0] if x['entry_id']=='e000511' else x for x in l['lexical_inventory_decisions']]
l['stop_request']={'requested_at_observed':datetime.datetime.now(datetime.timezone.utc).isoformat(),'instruction':'Finish current round, push completed work, record progress and remaining work in PR, then stop.','round_scope':['Finish s487 current four receptive revisions independent review','Assemble and review six s505 receptive assets already authored','Record completed s488 lexical review without starting new authoring','Package, verify, owner-authorize delivery, commit, push and update PR'],'no_new_author_batches':True}
(B/'v2-ledger.json').write_text(json.dumps(l,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'context_decisions':len(decisions),'lexical_review_verified':h(rp),'stop_scope_recorded':True}))
