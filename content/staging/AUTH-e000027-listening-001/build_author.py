import json,re,hashlib
from pathlib import Path
D=Path(__file__).parent
B=lambda zh,en:{'zh':zh,'en':en}
def q(n,zh,en,opts,ans,ez,ee,quote,target=False):
 return {'id':f'q{n}','prompt':B(zh,en),'options':[{'id':k,'text':B(*v)} for k,v in zip('ABC',opts)],'answer':ans,'explanation':B(ez,ee),'evidence_quote':quote,'target_dependent':target}
common={'请':'please','听':'listen','对话':'conversation','广播':'announcement','选择':'choose','每':'each','题':'question','的':'links a possessor or modifier to a noun','正确':'correct','答案':'answer','我':'I; the current speaker','你':'you; the addressee','是':'be','和':'and','人':'person','说话人':'the person speaking','至少':'at least','另':'another','一':'one','个':'counter for people or things','也':'also','包括':'include','不':'not','只':'only','其他':'other','谁':'who','哪':'which','哪里':'where','在':'at; located at','放':'put; be placed','里':'inside','上':'on','可以':'can; be possible','好':'okay','好吧':'okay then','吗':'question particle','今天':'today','明天':'tomorrow','上午':'morning','下午':'afternoon','晚上':'evening','点':'o’clock','九':'nine','十':'ten','两':'two','半':'half past','先':'first','请先':'please first','门口':'entrance','来':'come','去':'go','等':'wait for','说':'say; state','中':'in; within','单独':'alone','一人':'one person','没有':'does not have; there is no','说明':'explain; indicate','具体':'specific','成员':'member','以外':'other than; outside','一组':'a group','至少一人':'at least one person','说话':'speak','说明了':'indicates','了':'marks a completed event or a changed state'}
configs=[
 {'pattern':'p000015','scenario':B('电钻维修电话。','A phone call about repairing an electric drill.'),'speakers':[{'id':'caller','role':'Caller asking about a drill repair; no named co-owner or sole pair is specified.'},{'id':'repair_desk','role':'Repair-shop receptionist answering the call.'}], 'turns':[('caller','您好，电钻声音很大，今天可以修吗？'),('repair_desk','今天师傅不在店里。明天上午送来吧。'),('caller','好，我们明天九点送电钻过去。店门口能停车吗？'),('repair_desk','可以，车停在右边。')], 'questions':[
 q(1,'谁明天送电钻？','Who will bring the drill tomorrow?', [('只有打电话的人','Only the caller'),('打电话的人和至少另一个人','The caller and at least one other person'),('只有接电话的人','Only the receptionist')],'B','“我们”包括打电话的人和至少另一个人。','The subject pronoun includes the caller who says it and at least one other person.','我们明天九点送电钻过去。',True),
 q(2,'几点送电钻？','At what time will the drill be brought?', [('上午九点','Nine in the morning'),('下午两点','Two in the afternoon'),('上午十点','Ten in the morning')],'A','打电话的人说“明天九点”，前面说的是明天上午。','The caller says nine tomorrow, after the receptionist specifies tomorrow morning.','我们明天九点送电钻过去。'),
 q(3,'车停在哪里？','Where can the car be parked?', [('店门口左边','On the left of the shop entrance'),('店里','Inside the shop'),('右边','On the right')],'C','接电话的人说“车停在右边”。','The receptionist says to park on the right.','车停在右边。')],
 'glosses':{'您好':'hello, polite greeting','电钻':'electric drill','声音':'sound; noise','很':'very','大':'loud, describing the drill noise','修':'repair','师傅':'skilled repair worker','店':'shop','送':'bring; deliver','吧':'softens a suggestion','过去':'over there, away from the caller','能':'can; be permitted to','停车':'park a vehicle','车':'car','停':'park; stop','右边':'right-hand side','左边':'left-hand side','几点':'what time','前面':'earlier in the conversation','打电话':'make a phone call','接电话':'answer a phone call','只有':'only'},
 'extra':[('degree + adjective predicate','声音很大 describes the noise as loud; no copula is inserted.'),('can/permission questions with 可以 or 能 and 吗','The modal precedes the verb; 吗 makes a yes/no question.'),('motion complements 来 and 过去','送来 is bring here; 送过去 is bring over there.'),('suggestion-final 吧','Softens the suggestion to bring the drill tomorrow.')], 'grammar':['g-svo','g-time-before-verb','g-negation-bu','g-location-zai','g-question-ma','g-question-word']},
 {'pattern':'p000016','scenario':B('社区电台录音安排。','Arranging a recording for a community radio program.'),'speakers':[{'id':'participant','role':'A participant asking about tomorrow’s recording.'},{'id':'organizer','role':'A recording organizer answering; other group members are not named.'}], 'turns':[('participant','明天的社区节目几点录音？'),('organizer','下午两点。记者在门口等我们，请先去一楼。'),('participant','好，我带照片。录音以后，照片放在哪里？'),('organizer','放在桌上，节目明天晚上播出。')], 'questions':[
 q(1,'记者等谁？','Who is the reporter waiting for?', [('只有记者','Only the reporter'),('只有回答问题的人','Only the person answering'),('回答问题的人和至少另一个人','The person answering and at least one other person')],'C','“我们”是“等”的对象，包括回答问题的人和至少另一个人。','The object pronoun refers to the organizer who answers and at least one other person. It does not identify every member.','记者在门口等我们',True),
 q(2,'录音几点开始？','What time does recording begin?', [('上午十点','Ten in the morning'),('下午两点','Two in the afternoon'),('晚上九点','Nine in the evening')],'B','回答是“下午两点”。','The answer gives two in the afternoon.','下午两点。'),
 q(3,'录音以后，照片放在哪里？','Where should the photos go after recording?', [('桌上','On the table'),('一楼门口','At the entrance on the first floor'),('蓝色箱子里','In a blue box')],'A','最后回答说“放在桌上”。','The final reply says to put them on the table.','放在桌上')],
 'glosses':{'社区':'community; neighborhood','电台':'radio station','节目':'program; radio show','录音':'record audio','记者':'reporter','一楼':'first floor; ground floor in this setting','带':'bring along','照片':'photograph','以后':'after','桌':'table','播出':'broadcast; air a program','开始':'begin','回答':'answer; reply','问题':'question','对象':'object; recipient of an action','最后':'last; final','蓝色':'blue','箱子':'box'},
 'extra':[('event + 以后','录音以后 means after recording.'),('locative modifier before verb','在门口等 means wait at the entrance; the person waited for follows 等.')], 'grammar':['g-svo','g-time-before-verb','g-possessive-de','g-location-zai','g-question-word']},
 {'pattern':'p000017','scenario':B('博物馆陶艺活动广播。','A short museum announcement about a pottery workshop.'),'speakers':[{'id':'announcer','role':'A workshop announcer; no exact ownership group is separately listed.'}], 'turns':[('announcer','各位好，陶艺活动十点开始。我们的工具放在蓝色箱子里，请先不要拿。老师九点半检查工具。家长可以在门口等，孩子先进教室。明天可以取杯子。')], 'questions':[
 q(1,'蓝色箱子里的工具是谁的？','Whose tools are in the blue box?', [('只有家长的工具','Tools belonging only to parents'),('说话人和至少另一个人的工具','Tools belonging to the announcer and at least one other person'),('只有说话人的工具','Tools belonging only to the announcer')],'B','“我们的工具”表示说话人和至少另一个人的工具。','The explicit possessive construction identifies a group including the announcer and at least one other person. It does not automatically include every listener.','我们的工具放在蓝色箱子里',True),
 q(2,'老师几点检查工具？','When does the teacher check the tools?', [('十点','Ten o’clock'),('两点','Two o’clock'),('九点半','Half past nine')],'C','广播说“老师九点半检查工具”。','The announcement states that the teacher checks them at half past nine.','老师九点半检查工具。'),
 q(3,'什么时候可以取杯子？','When can the cups be collected?', [('明天','Tomorrow'),('今天九点半','Today at half past nine'),('今天晚上','This evening')],'A','最后说“明天可以取杯子”。','The final sentence says the cups can be collected tomorrow.','明天可以取杯子。')],
 'glosses':{'博物馆':'museum','陶艺':'pottery craft','活动':'activity; workshop','各位':'everyone, polite group address','开始':'begin','工具':'tools','蓝色':'blue','箱子':'box','不要':'do not, in a request','拿':'take; pick up','老师':'teacher','检查':'check; inspect','家长':'parent or guardian','孩子':'child; children','进':'enter','教室':'classroom; workshop room','取':'collect; pick up','杯子':'cup','表示':'express; mean','什么时候':'when','最后':'last; final','广播':'spoken announcement'},
 'extra':[('negative request 不要 + verb','不要拿 asks listeners not to take the tools yet.'),('speaker-group possession with explicit 的','我们 + 的 + noun means a noun belonging to a group including the speaker; exact other owners remain unspecified.')], 'grammar':['g-svo','g-time-before-verb','g-possessive-de','g-location-zai','g-question-word']}
]
assets=[]
def fields(v,path):
 if isinstance(v,dict):
  for k,x in v.items():
   if k in ('author_support_glosses','named_entities','annotation_overrides'):continue
   yield from fields(x,path+[k])
 elif isinstance(v,list):
  for i,x in enumerate(v):yield from fields(x,path+[i])
 elif isinstance(v,str) and re.search('[\u3400-\u9fff]',v):yield path,v
for i,c in enumerate(configs,1):
 turns=[{'speaker':s,'text':t} for s,t in c['turns']]
 a={'id':f'a-000027-listening-{i:03}','revision':1,'dataset_version':'zh-Hans-en-3000-0.1.0','type':'listening','entry_id':'e000027','sense_id':'s000009','pattern_ids':[c['pattern']],'content_family_id':f'f-000027-listening-{i:03}','source_refs':['cedict-20261103'],'text':'\n'.join(t['text'] for t in turns),'instructions':B('请听对话，选择每题的正确答案。' if i<3 else '请听广播，选择每题的正确答案。','Listen and choose the correct answer for each question.'),'payload':{'scenario':c['scenario'],'questions':c['questions'],'speakers':c['speakers'],'turns':turns,'delivery_notes':['Use distinct natural conversational voices where there are two speakers.','Read at about 180 Han characters per minute; pause naturally between turns and sentences. Duration is an estimate only.','Do not add a translation, named group members, or a spoken paraphrase of the target before the questions.'],'pronunciation_notes':['Citation 我们 is wǒmen / wo3 men5; men is neutral tone. Contextual realization is not a measured acoustic claim.','Read connected speech naturally; do not mechanically prescribe a full dipping third tone in every context.'],'rate_han_per_minute':180,'audio_status':'not_produced','named_entities':[],'grammar_exceptions':[{'construction':x,'explanation':y,'scaffold_status':'explicit asset-local scaffold before practice'} for x,y in c['extra']],'authoring_provenance':{'target_evidence':'Frozen CC-CEDICT lexical evidence supports the target core only; all scene content is original fictional development material.','target_masking_check':'Without the target pronoun, no separately stated sole pair or group synonym supplies the first-person plural answer.','listener_membership':'Do not infer addressee inclusion solely from 我们; no question requires identifying unnamed other members.','scaffolding':'All local glosses and grammar supports are editorial and require review; keys and explanations are post-answer material.'}},'grammar_prerequisites':c['grammar'],'status':{'generation':'authored','mechanical':'pending','model_review':'pending','human_review':'pending','publication':'draft'},'lineage':{'supersedes':None,'generator':'gpt-6.1-sol','prompt_version':'production-envelope-0.2.0'}}
 alltext='\n'.join(v for _,v in fields(a,[]))
 a['payload']['author_support_glosses']=[{'surface':s,'gloss':g} for s,g in (common|c['glosses']).items() if s in alltext]
 # Field-scoped author decisions, not token/span annotations. Preserve lexical 我们 and explicit 的.
 a['annotation_overrides']=[]
 for path,t in fields(a,[]):
  if path[0] not in ('text','instructions','payload'):continue
  for surface,pieces in [('我们的',['我们','的']),('我们',['我们'])]:
   for n,m in enumerate(re.finditer(surface,t),1):
    if surface=='我们' and t[m.end():m.end()+1]=='的':continue
    a['annotation_overrides'].append({'field_path':path,'surface':surface,'occurrence':n,'pieces':pieces,'reason':'Preserve the frozen plural pronoun as one lexical unit; explicit 的 is a separate possessive linker where present.','review_reference':'production/frozen/e000027-v1.json; author-policy-0.3.md'})
 assets.append(a)
(D/'assets.jsonl').write_text(''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in assets))
checks=[]
for a in assets:
 p=a['payload'];n=len(re.findall('[\u3400-\u9fff]',a['text']))
 assert a['text']=='\n'.join(t['text'] for t in p['turns'])
 assert 45<=n<=90
 assert len(p['questions'])==3
 for x in p['questions']:
  assert [o['id'] for o in x['options']]==list('ABC')
  assert x['answer'] in 'ABC'
  assert a['text'].count(x['evidence_quote'])==1
  for v in [x['prompt'],x['explanation']]+[o['text'] for o in x['options']]:assert v['en'] and v['zh']
 assert any(x['target_dependent'] for x in p['questions'])
 assert all(t['speaker'] in {s['id'] for s in p['speakers']} for t in p['turns'])
 assert '我们' in a['text']
 assert not any(k in a for k in ['tokens','field_annotations','difficulty','supporting_entry_ids','glossed_exceptions'])
 checks.append({'asset_id':a['id'],'han_count_local_check':n,'estimated_seconds_at_3_han_per_second_local_check':round(n/3,3),'checks_passed':['text equals newline-joined turns','45–90 Han','three bilingual questions and A/B/C options','keys refer to options','each exact evidence quote occurs once','target-dependent question present','speaker IDs resolve','target realized','no coordinator-derived annotations'],'answer_positions':[x['answer'] for x in p['questions']]})
assert [a['id'] for a in assets]==json.load(open(D/'inputs.json'))['allocated_asset_ids']
report={'job_id':'AUTH-e000027-listening-001','kind':'author mechanical and semantic-intent checks; not independent review or approval','checks':checks,'manual_design_checks':['Three reserved situations: repair logistics, radio recording rendezvous, museum tool ownership and workshop timing.','Subject/object/explicit possessive patterns separately realized.','Target question options distinguish speaker-inclusive plurality from speaker-only or speaker-excluding ownership/participation; no named pair supplies the answer.','No automatic listener inclusion, reflexive use, possessive omission or audio claims.'],'overall':'local author checks passed; coordinator annotation and fresh review pending'}
(D/'author-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
handoff={'job_id':'AUTH-e000027-listening-001','produced_ids':[a['id'] for a in assets],'outputs':{f:hashlib.sha256((D/f).read_bytes()).hexdigest() for f in ['assets.jsonl','author-checks.json']},'actual_checks':checks,'scenarios':[{'asset_id':a['id'],'family_id':a['content_family_id'],'description':a['payload']['scenario']['en']} for a in assets],'unresolved_issues':[],'next_step':'Coordinator assembles derived token/field/evidence and duration annotations, checks local gloss coverage and grammar scaffolds, runs validation, then sends a key-free projection to a fresh reviewer before revealing keys.','approvals':{'model_review':'pending','human_review':'pending','publication':'draft'},'audio_status':'not_produced'}
(D/'handoff.json').write_text(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(checks,ensure_ascii=False,indent=2))
