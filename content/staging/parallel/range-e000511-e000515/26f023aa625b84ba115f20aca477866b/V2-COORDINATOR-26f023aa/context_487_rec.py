import pathlib,json,hashlib,shutil
B=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content/staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b');d=B/'V2-AUTH-s000487-REC-26f023aa';p=d/'assembled/assets.jsonl';prior=d/'assembled/pre-context-1.jsonl';assert not prior.exists();shutil.copyfile(p,prior);aa=[json.loads(x) for x in p.read_text().splitlines()];changes=[]
def edit(id,path,surface,pieces,reason):
 a=next(a for a in aa if a['id']==id);v=a
 for k in path:v=v[k]
 assert v.count(surface)==1 and ''.join(pieces)==surface
 x={'field_path':path,'surface':surface,'occurrence':1,'pieces':pieces,'reason':reason,'review_reference':'26f023aa lead provisional contextual assembly; independent review pending'};a.setdefault('annotation_overrides',[]).append(x);changes.append({'asset_id':id,**x,'field_text':v})
edit('a-000511-listening-007',['text'],'不在',['不','在'],'Speaker will not be at the location that morning: negation plus locative predicate.')
edit('a-000511-listening-008',['text'],'到了',['到','了'],'Event is approaching: arrival verb plus change-of-state/aspect particle; not a distinct whole-word scaffold.')
edit('a-000511-listening-009',['payload','questions',0,'prompt','zh'],'要领取',['要','领取'],'Going to collect a credential: 要 modal plus verb 领取; not lexical noun 要领 main points.')
edit('a-000511-reading-008',['payload','questions',2,'options',0,'text','zh'],'在教室',['在','教室'],'In the classroom: locative preposition and intact classroom noun, not 在教.')
for path in [['text'],['payload','questions',1,'explanation','zh']]:edit('a-000511-reading-009',path,'点开始',['点','开始'],'Nine oclock, then begin: clock unit 点 plus verb 开始, not click-open 点开.')
p.write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in aa));(d/'initial-context-decisions.json').write_text(json.dumps({'editor_identity':'26f023aa-lead','prior_source':str(prior.relative_to(B.parents[4])),'prior_sha256':hashlib.sha256(prior.read_bytes()).hexdigest(),'changes':changes,'independent_review':'pending'},ensure_ascii=False,indent=2)+'\n');print(len(changes),'overrides')
