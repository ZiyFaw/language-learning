import pathlib,json,hashlib,shutil
B=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content/staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b');d=B/'V2-AUTH-s000487-SPEAK-26f023aa';p=d/'assembled/assets.jsonl';prior=d/'assembled/pre-context-1.jsonl';assert not prior.exists();shutil.copyfile(p,prior);aa=[json.loads(x) for x in p.read_text().splitlines()];changes=[]
def edit(a,path,surface,pieces,reason):
 v=a
 for k in path:v=v[k]
 assert v.count(surface)==1 and ''.join(pieces)==surface
 x={'field_path':path,'surface':surface,'occurrence':1,'pieces':pieces,'reason':reason,'review_reference':'26f023aa lead provisional initial contextual assembly; independent review pending'};a.setdefault('annotation_overrides',[]).append(x);changes.append({'asset_id':a['id'],**x,'field_text':v})
for a in aa:
 for n,g in [('1','one; numbered item, or first after the ordinal marker'),('2','two; second numbered item'),('3','three; third numbered item')]:
  assert not any(x['surface']==n for x in a['payload']['author_support_glosses']);a['payload']['author_support_glosses'].append({'surface':n,'gloss':g});changes.append({'asset_id':a['id'],'kind':'scaffold','surface':n,'gloss':g,'reason':'Actual numbered task opportunities and opening ordinal references inspected, not card names.'})
for path in [['payload','scenario','zh'],['payload','roles','partner','zh']]:edit(aa[0],path,'就业服务台',['就业','服务台'],'Employment modifies the service desk; preserve existing explicit 就业 and 服务台 scaffolds.')
for path in [['payload','scenario','zh'],['payload','opening','zh'],['payload','opportunities',0,'zh']]:edit(aa[1],path,'新房间',['新','房间'],'New modifies room; preserve 房间, not 新房 newly built house/bridegroom room plus stranded 间.')
edit(aa[1],['payload','opening','zh'],'来安排',['来','安排'],'来 introduces joint planning, followed by arrange 安排; not the proper-name substring 来安.')
for path in [['payload','opening','zh'],['payload','opportunities',0,'zh']]:edit(aa[2],path,'位居民',['位','居民'],'Polite person classifier 位 followed by resident 居民, not lexical 位居 to be situated/rank.')
p.write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in aa));(d/'initial-context-decisions.json').write_text(json.dumps({'editor_identity':'26f023aa-lead','prior_source':str(prior.relative_to(B.parents[4])),'prior_sha256':hashlib.sha256(prior.read_bytes()).hexdigest(),'changes':changes,'independent_review':'pending'},ensure_ascii=False,indent=2)+'\n');print(len(changes),'changes')
