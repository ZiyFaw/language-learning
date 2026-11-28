import pathlib,json,hashlib,shutil
B=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content/staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b')
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for typ in ['SPEAK','WRITI']:
 d=B/f'V2-AUTH-s000486-{typ}-26f023aa';src=d/'assembled/assets.jsonl';prior=d/'assembled/pre-context-1.jsonl';assert not prior.exists();shutil.copyfile(src,prior)
 aa=[json.loads(s) for s in src.read_text().splitlines()];changes=[]
 def edit(a,path,surface,pieces,why):
  v=a
  for k in path:v=v[k]
  assert v.count(surface)==1 and ''.join(pieces)==surface,(a['id'],path,surface)
  x={'field_path':path,'surface':surface,'occurrence':1,'pieces':pieces,'reason':why,'review_reference':'26f023aa lead provisional context analysis before first independent asset review'}
  a.setdefault('annotation_overrides',[]).append(x);changes.append({'asset_id':a['id'],**x,'field_text':v})
 if typ=='SPEAK':
  for a in aa:
   for n,g in [('1','one; card number 1'),('2','two; card number 2'),('3','three; card number 3')]:
    assert not any(x['surface']==n for x in a['payload']['author_support_glosses']);a['payload']['author_support_glosses'].append({'surface':n,'gloss':g});changes.append({'asset_id':a['id'],'kind':'scaffold','surface':n,'gloss':g,'reason':'All digit occurrences in this brief are explicit numbered scenario cards, checked individually.'})
  edit(aa[0],['payload','opportunities',0,'zh'],'有帮助',['有','帮助'],'Have helpful value for the interview: existential/possessive predicate 有 plus noun 帮助.')
  for path in [['payload','acceptable_patterns',1],['payload','model_examples',1,'zh']]:edit(aa[0],path,'什么时候',['什么','时候'],'Interrogative modifier 什么 plus time noun 时候, asking when the letter was written.')
  edit(aa[1],['payload','scenario','zh'],'做作业',['做','作业'],'Do homework; boundary preserves 作业, not the adjective 做作 artificial.')
  edit(aa[2],['payload','scenario','zh'],'上交流',['上','交流'],'在纸上 is the location, followed by 交流 communicate; not 上交 hand in.')
  edit(aa[2],['payload','opportunities',2,'zh'],'有帮助',['有','帮助'],'Have helpful value for older relatives: predicate 有 plus noun 帮助.')
 else:
  edit(aa[0],['payload','task','zh'],'中选择',['中','选择'],'Select from the quoted alternatives; 中 location followed by 选择 choose, not 中选 be elected.')
  edit(aa[0],['payload','task','zh'],'在建议',['在','建议'],'In the recommendation: 在 plus noun 建议, not 在建 under construction.')
  for a in aa:edit(a,['payload','word_use_support','zh'],'不单独',['不','单独'],'Do not use the character alone: negation 不 plus 单独 alone, not additive 不单 not only.')
  edit(aa[1],['payload','reference_explanation_bilingual','zh'],'不公开',['不','公开'],'Do not disclose private feelings: negation 不 plus verb 公开 disclose, not 不公 unfair.')
  edit(aa[2],['payload','reference_explanation_bilingual','zh'],'中的',['中','的'],'Within romantic communication: localizer 中 plus attributive 的, not hit the target 中的.')
 src.write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in aa))
 (d/'initial-context-decisions.json').write_text(json.dumps({'editor_identity':'26f023aa-lead','prior_source':str(prior.relative_to(B.parent.parent.parent.parent.parent)),'prior_sha256':h(prior),'changes':changes,'independent_review':'pending','scope':'Provisional field-specific decisions; no raw author content or shared tools changed.'},ensure_ascii=False,indent=2)+'\n')
 print(typ,len(changes),h(src))
