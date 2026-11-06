from pathlib import Path
import sys,json,copy
R=Path('/workspace/mandarin-starter-v2-d9ee1b41');sys.path.insert(0,str(R/'content/production/starter'));import starter
O=R/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2/authors/AUTH-636-637-v2'
for eid in ['e000636','e000637']:
 s=json.loads((O/(eid+'-semantic.json')).read_bytes())
 if eid=='e000636':
  s['speaking']['payload']['common_mistakes'][0]['explanation_en']='This correction practices the selected simple measured-subject + bu dao + quantity predicate. A copula can add contrastive emphasis in some contexts; the example is outside this selected practice form, not universally ungrammatical.'
  for k in ['speaking','writing']:
   s[k]['payload']['construction_support']='Use the measured noun as subject, followed directly by bu dao, then the positive number and unit. Waiting time is deng3 dai4 shi2 jian1; five minutes is wu3 fen1 zhong1. Route distance is lu4 cheng2; one kilometer is yi1 gong1 li3. Yin1 wei4 introduces the reason for the recommendation; ye3 means also before a verb.'
 else:
  explanation='儿子表示父母的男性子女，也可以成年。林安是周明的儿子，周明是林安的父亲或母亲。'
  units=[('儿子','er2 zi5','son, a male child in relation to his parent, including an adult'),('表示','biao3 shi4','means'),('父母','fu4 mu3','parents'),('的','de5','possessive marker'),('男性','nan2 xing4','male'),('子女','zi3 nv3','offspring, including adults'),('，',None,None),('也','ye3','also'),('可以','ke3 yi3','can'),('成年','cheng2 nian2','be an adult'),('。',None,None),('林安','Lin2 An1','Lin An'),('是','shi4','is'),('周明','Zhou1 Ming2','Zhou Ming'),('的','de5','possessive marker'),('儿子','er2 zi5','son, a male child in relation to his parent, including an adult'),('，',None,None),('周明','Zhou1 Ming2','Zhou Ming'),('是','shi4','is'),('林安','Lin2 An1','Lin An'),('的','de5','possessive marker'),('父亲','fu4 qin1','father'),('或','huo4','or'),('母亲','mu3 qin1','mother'),('。',None,None)]
  ss=[dict(surface=t,pinyin=py,gloss=g,entry_id=eid if t=='儿子' else None) for t,py,g in units]
  assert ''.join(t['surface'] for t in ss)==explanation
  for kind in ['listening','reading']:
   s[kind]['payload']['questions'][0]['explanation']['zh']=explanation
   for f in s[kind]['field_segments']:
    if f['path']==['payload','questions',0,'explanation','zh']: f['segments']=copy.deepcopy(ss)
  for f in s['speaking']['field_segments']:
   if f['path']==['payload','scenario','zh']:
    revised=[]
    for t in f['segments']:
     if t['surface']=='成年儿子':
      revised.extend([dict(surface='成年',pinyin='cheng2 nian2',gloss='adult',entry_id=None),dict(surface='儿子',pinyin='er2 zi5',gloss='son, a male child in relation to his parent, including an adult',entry_id=eid)])
     else: revised.append(t)
    f['segments']=revised
  s['speaking']['payload']['common_mistakes'][0]['explanation_en']='The mistaken sentence is grammatical but reverses the supplied relationship: it makes the resident the speaker’s son. The response must identify the caller as the resident’s son; it gives no claim of legal authority.'
  s['writing']['payload']['construction_support']='In the supplied support frame, wo ba + this letter + liu gei + him means I am saving this letter for him: ba places the letter before the saving verb. Wo xi wang + he + liao jie + family history means I hope he will learn the family history. Yin wei begins the reason for saving the letter, not a reason for the son relationship. The target frame keeps the recipient as subject, then shi wo de erzi.'
 # Resolve contextual annotations where a generic pronoun label had unnecessary alternatives.
 for kind,item in s.items():
  for rows in [item['segments']]+[f['segments'] for f in item['field_segments']]:
   for t in rows:
    if t['surface']=='我':t['gloss']='I, the current speaker'
    if t['surface']=='他':t['gloss']='he/him, the previously identified son'
 starter.save(O/(eid+'-semantic-002.json'),s)
print('Saved refined iteration 002; originals retained')
