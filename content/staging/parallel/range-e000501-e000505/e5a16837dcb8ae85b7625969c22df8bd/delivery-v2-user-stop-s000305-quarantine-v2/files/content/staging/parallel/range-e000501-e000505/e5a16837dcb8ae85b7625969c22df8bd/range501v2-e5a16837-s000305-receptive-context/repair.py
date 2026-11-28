import json,pathlib,hashlib,copy,re,collections,datetime
D=pathlib.Path(__file__).parent;C=pathlib.Path('/workspace/mandarin-e000501-e000505/content');B=D.parent
assignment=json.loads((D/'assignment.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def chash(r):return hashlib.sha256(json.dumps({k:v for k,v in r.items() if k not in ('status','review_refs')},ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
assert sha(D/'assignment.json')=='7e1e7d894a438a767e1a445490f3561815f9195ee4edc09de26bd148a02d63e3'
for p,h in assignment['input_hashes'].items():assert sha(C/p)==h,p
source=B/'range501v2-e5a16837-s000305-receptive-glossdedup/assets-annotated.jsonl';raw=source.read_text().splitlines();assets=[json.loads(x) for x in raw];original=copy.deepcopy(assets)
predecessors={r['id']:r for r in map(json.loads,(D/'predecessors.jsonl').read_text().splitlines())}
changed=[]
def at(r,path):
 for x in path:r=r[x]
 return r

def add(r,path,surface,pieces,reason):
 s=at(r,path);assert s.count(surface)==1,(r['id'],path,surface)
 override={'field_path':path,'surface':surface,'occurrence':1,'pieces':pieces,'reason':reason,'review_reference':assignment['job_id']+': author contextual repair proposal; independent review pending.'}
 r['annotation_overrides'].append(override);changed.append({'asset_id':r['id'],'field_path':path,'surface':surface,'occurrence':1,'pieces':pieces,'reason':reason})
for r in assets:
 if r['id'] not in predecessors:continue
 prior=predecessors[r['id']];assert r==prior
 r['revision']=2
 r['lineage'].update({'supersedes':r['id']+'@1','predecessor_source':'content/'+str((D/'predecessors.jsonl').relative_to(C)),'predecessor_source_sha256':sha(D/'predecessors.jsonl'),'predecessor_content_sha256':chash(prior),'repair_job_id':assignment['job_id'],'repair_operator':'/root/v2_auth305_receptive','repair_method':'Field/occurrence-specific contextual segmentation and local glossary repair only; all learner strings preserved.','actual_model':None})
 # Drop stale derived annotations only on new revisions; coordinator regenerates them.
 for key in ['tokens','glossed_exceptions','field_annotations','supporting_entry_ids','required_known_vocabulary','frequency_support_exceptions','difficulty']:
  r.pop(key,None)
 r['payload'].pop('estimated_seconds',None)
 for q in r['payload']['questions']:q.pop('evidence_span',None)
 r['status']={'generation':'authored','mechanical':'pending','model_review':'pending','human_review':'pending','publication':'draft'}
 if r['id']=='a-000502-listening-001':
  for path in [['text'],['payload','questions',1,'explanation','zh']]:
   add(r,path,'在下午',['在','下午'],'This occurrence states that the class is in the afternoon: time-linking 在 followed by 下午, not humble-self 在下 plus 午.')
  add(r,['payload','questions',0,'options',0,'text','zh'],'在教',['在','教'],'This answer alternative uses progressive 在 before the verb teach (教 jiao1), not the religion-believer whole word 在教.')
  for path in [['text'],['payload','questions',2,'options',2,'text','zh'],['payload','questions',2,'explanation','zh']]:
   add(r,path,'十分钟',['十','分钟'],'The exact occurrence is a ten-minute duration: numeral 十 plus minute unit 分钟, not the degree adverb 十分 plus 钟.')
  for g in r['payload']['author_support_glosses']:
   if g['surface']=='在':g['gloss']='in; at; with a time phrase locates an event in time; before an activity can mark that it is ongoing'
  r['grammar_exceptions'].append({'construction':'在 with an event time; progressive 在 before an activity; numeral plus duration unit','explanation':'在 + time phrase locates an event in that time; 在 before an activity can mark it as ongoing. A duration uses numeral 十 plus 分钟 (minutes). These local boundaries apply only to the specified actual fields.','scaffold_status':'Explicit local support for surrounding non-target time, aspect and quantity grammar before answering; no target learning-relation definition is added.','scope':'only actual field/occurrences listed in the new annotation overrides'})
 elif r['id']=='a-000502-listening-002':
  for path in [['payload','questions',0,'options',2,'text','zh'],['payload','questions',0,'explanation','zh']]:
   add(r,path,'有了',['有','了'],'This actual clause uses have/possess 有 plus change-of-state 了 for now having an ability, not either dictionary idiom of the whole string 有了.')
  r['payload']['author_support_glosses'].append({'surface':'带去','gloss':'take along with one; here take the towel to the pool'})
  r['payload']['author_support_gloss_visibility']['带去']='local_before_answer_when_requested'
  r['grammar_exceptions'].append({'construction':'Have/possess 有 plus change-of-state 了','explanation':'有 can be followed by change-of-state 了 and an overt object: the clause says that the subject now has that object or ability. This construction is supported within the relevant answer alternative and after-answer explanation.','scaffold_status':'Explicit local support for surrounding non-target possession/change grammar; it does not identify which option the passage supports.','scope':'q1 option C and q1 explanation only'})
 elif r['id']=='a-000502-reading-001':
  for path in [['text'],['payload','questions',2,'options',0,'text','zh'],['payload','questions',2,'explanation','zh']]:
   add(r,path,'旧地图',['旧','地图'],'The carried item is an old map: adjective 旧 modifies whole noun 地图, not former-haunts 旧地 followed by 图.')

# Author-only local checks; no annotation or global validator is imported or invoked.
assert [r['id'] for r in assets]==assignment['allocated_asset_ids']
assert [r['revision'] for r in assets]==[2,2,1,2,2,1]
reports=[]
for r,old,line in zip(assets,original,raw):
 aid=r['id'];isnew=aid in predecessors
 if not isnew:assert r==old
 # All authored learner strings, questions, keys, evidence and audio turns remain exact.
 assert r['text']==old['text'] and r['instructions']==old['instructions']
 for key in ['scenario','turns','speakers','delivery_notes','pronunciation_notes']:
  assert r['payload'].get(key)==old['payload'].get(key)
 for n,o in zip(r['payload']['questions'],old['payload']['questions']):
  assert {k:v for k,v in n.items() if k!='evidence_span'}=={k:v for k,v in o.items() if k!='evidence_span'}
  assert r['text'].count(n['evidence_quote'])==1
 assert r['pattern_ids']==old['pattern_ids'] and r['content_family_id']==old['content_family_id']
 gs=r['payload']['author_support_glosses'];counts=collections.Counter(g['surface'] for g in gs)
 duplicates=[{'surface':s,'count':n,'glosses':sorted(set(g['gloss'] for g in gs if g['surface']==s))} for s,n in counts.items() if n>1]
 assert not any(len(x['glosses'])>1 for x in duplicates)
 if isnew:assert not duplicates
 fields=[(['text'],r['text'])]+[(f['path'],f['text']) for f in old['field_annotations']]
 assert all(any(g['surface'] in s for p,s in fields) for g in gs)
 spans={}
 for o in r['annotation_overrides']:
  assert 'turns' not in o['field_path'] and 'evidence_quote' not in o['field_path']
  s=at(r,o['field_path']);starts=[m.start() for m in re.finditer(re.escape(o['surface']),s)]
  assert 1<=o['occurrence']<=len(starts) and ''.join(o['pieces'])==o['surface']
  st=starts[o['occurrence']-1];en=st+len(o['surface']);p=tuple(o['field_path'])
  assert not any(st<e and b<en for b,e in spans.setdefault(p,[]));spans[p].append((st,en))
 assert r['annotation_overrides'][:len(old['annotation_overrides'])]==old['annotation_overrides']
 if isnew:assert r['lineage']['predecessor_content_sha256']==chash(predecessors[aid])
 reports.append({'asset_id':aid,'revision':r['revision'],'mode':'new_contextual_repair' if isnew else 'exact_carried_record','predecessor_content_sha256':chash(old) if isnew else None,'chinese_fields_inspected_including_canonical':len(fields),'author_support_glosses_count':len(gs),'duplicate_nonconflicting_glosses':duplicates,'han_count':len(re.findall('[\u3400-\u9fff]',r['text'])),'existing_override_count':len(old['annotation_overrides']),'new_override_count':len(r['annotation_overrides'])-len(old['annotation_overrides'])})
# Preserve byte-equivalent JSON records for all carried rows.
out=[]
for r,oldline in zip(assets,raw):out.append(json.dumps(r,ensure_ascii=False,separators=(',',':')) if r['id'] in predecessors else oldline)
(D/'assets.jsonl').write_text('\n'.join(out)+'\n')
for i,r in enumerate(assets):
 if r['id'] not in predecessors:assert out[i].encode()==raw[i].encode()
findings=[{'id':'carried-l003-ten-minute-boundary','severity':'major','affected_ids':['a-000502-listening-003'],'evidence':'Pinned carried record has 十分/钟 in canonical 我每天只用手机练十分钟 and q3 option A 十分钟. Correct contextual units are 十/分钟. Exact-carry requirement prohibits changing this record in this job.','next_action':'Coordinator should route a separately authorized L003 contextual revision before final semantic acceptance.'}]
h={
 'job_id':assignment['job_id'],'worker_identity':assignment['worker_identity'],'runtime_identity':'/root/v2_auth305_receptive','repair_round':1,
 'model_provenance':{'requested_model':'gpt-6.1-sol','requested_reasoning_effort':'high','actual_model':None,'reason':'Actual runtime model identifier is not exposed.'},
 'assignment_sha256':sha(D/'assignment.json'),'input_hash_verification':{'result':'all_match','count':len(assignment['input_hashes']),'hashes':assignment['input_hashes']},
 'produced_ids':[r['id'] for r in assets],'revisions':{r['id']:r['revision'] for r in assets},'output_sha256':{'assets.jsonl':sha(D/'assets.jsonl')},
 'predecessor_source':'content/'+str((D/'predecessors.jsonl').relative_to(C)),'predecessor_source_sha256':sha(D/'predecessors.jsonl'),
 'changed_occurrence_decisions':changed,'other_exact_changes':[
 {'asset_id':'a-000502-listening-001','field':'payload.author_support_glosses[在].gloss','change':'Contextual time and progressive uses added to the single existing 在 gloss.'},
 {'asset_id':'a-000502-listening-002','field':'payload.author_support_glosses + visibility','change':'Added one contextual 带去 gloss: take the towel along to the pool; source candidate CC-CEDICT line37485 row SHA a9ab6c30dbebdbaec67edad88ef5b5afc72f9060539f90bcc9336b708ea2edae.'},
 {'asset_ids':list(predecessors),'field':'revision,lineage,status,derived annotation metadata','change':'Revision1→2 bound to exact supplied predecessor; workflow pending; stale coordinator-derived annotations/spans/durations removed only in changed records for regeneration.'},
 {'asset_ids':['a-000502-listening-001','a-000502-listening-002'],'field':'grammar_exceptions','change':'Added surrounding time/aspect/duration and possession/change construction support without changing assessed learner strings.'}],
 'local_checks':{'result':'passed_with_transparent_carried_findings','records':reports,'exact_carried_line_bytes_verified':True,'all_learner_strings_questions_keys_evidence_unchanged':True,'existing_overrides_preserved':True,'all_overrides_actual_and_nonoverlapping':True,'gloss_surfaces_present':True,'gloss_surfaces_nonconflicting':True,'new_revision_gloss_surfaces_unique':True,'full_supplied_chinese_field_segmentation_inspected':True,'notes':['All 21 pinned input hashes verified.','The two reported 在下午 cases each cover two diagnostic tokens; token and exception findings are duplicate reporting, not separate lexical corrections.','All canonical text and every supplied Chinese field were inspected. Additional 十分钟 boundary repairs were selected only for actual L001 fields; carried L003 was not changed.','Prior lexical target/result/degree overrides are retained. No mirrored turn/evidence overrides added.','All derived metadata for carried records remains byte-equivalent to pinned source.','No annotator, global validator, independent review or self-approval performed.']},
 'redundant_metadata_notes':[{'asset_id':'a-000502-reading-002','surface':'目前','count':2,'gloss':'at present','disposition':'Identical, nonconflicting pre-existing metadata preserved under exact-carry instruction; coordinator explicitly instructed it is nonblocking.'}],
 'unresolved_issues':findings,'next_step':'Coordinator reannotates changed records and computes metadata, checks the separate carried L003 boundary finding, then runs pinned mechanical checks and independent blind review.',
 'completed_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(D/'handoff.json').write_text(json.dumps(h,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'assets_sha256':sha(D/'assets.jsonl'),'handoff_sha256':sha(D/'handoff.json'),'new_override_count':len(changed),'records':reports},ensure_ascii=False))
