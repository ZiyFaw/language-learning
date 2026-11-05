import pathlib,json,hashlib,shutil
B=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content/staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b');d=B/'V2-AUTH-s000487-WRITI-INTRO-26f023aa';p=d/'assembled/assets.jsonl';prior=d/'assembled/pre-context-1.jsonl';assert not prior.exists();shutil.copyfile(p,prior);aa=[json.loads(x) for x in p.read_text().splitlines()];changes=[]
def edit(a,path,surface,pieces,reason):
 v=a
 for k in path:v=v[k]
 assert v.count(surface)==1 and ''.join(pieces)==surface
 x={'field_path':path,'surface':surface,'occurrence':1,'pieces':pieces,'reason':reason,'review_reference':'26f023aa lead provisional initial context assembly; independent review pending'};a.setdefault('annotation_overrides',[]).append(x);changes.append({'asset_id':a['id'],**x,'field_text':v})
writing=[a for a in aa if a['type']=='writing']
for a in writing:edit(a,['instructions','zh'],'用词表',['用','词表'],'Use the word list; intact noun 词表, not lexical 用词 wording plus 表.')
a=next(a for a in writing if a['id'].endswith('008'));edit(a,['payload','expectations','zh'],'用完整',['用','完整'],'Use complete sentences; 用 instrumental verb and 完整 complete, not resultative 用完 use up.')
a=next(a for a in writing if a['id'].endswith('009'));edit(a,['payload','task','zh'],'用词表',['用','词表'],'Use the word list, same verb+noun relation in this separate actual learner field.');edit(a,['text'],'不方便',['不','方便'],'Not convenient for later checking; negation 不 plus predicate 方便, with explicit existing support.')
p.write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in aa));(d/'initial-context-decisions.json').write_text(json.dumps({'editor_identity':'26f023aa-lead','prior_source':str(prior.relative_to(B.parents[4])),'prior_sha256':hashlib.sha256(prior.read_bytes()).hexdigest(),'changes':changes,'independent_review':'pending'},ensure_ascii=False,indent=2)+'\n');print(len(changes),'overrides')
