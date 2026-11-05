import json,pathlib,hashlib,copy,re,datetime
D=pathlib.Path(__file__).parent;C=pathlib.Path('/workspace/mandarin-e000501-e000505/content');a=json.loads((D/'assignment.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def chash(r):return hashlib.sha256(json.dumps({k:v for k,v in r.items() if k not in ('status','review_refs')},ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
assert sha(D/'assignment.json')=='a1cf7b88f9df63ef7072b4ba614f89c2220958dcaf37c80844e001b60b952add'
for p,h in a['input_hashes'].items():assert sha(C/p)==h,p
src=D.parent/'range501v2-e5a16837-s000305-receptive-context/assets-annotated.jsonl';lines=src.read_text().splitlines();records=[json.loads(s) for s in lines];old=copy.deepcopy(records);pre=json.loads((D/'predecessor.jsonl').read_text());r=records[2];assert r==pre and r['id']=='a-000502-listening-003' and r['revision']==1
paths=[['text'],['payload','questions',2,'options',0,'text','zh']]
new=[]
for p in paths:
 s=r
 for k in p:s=s[k]
 assert s.count('十分钟')==1
 o={'field_path':p,'surface':'十分钟','occurrence':1,'pieces':['十','分钟'],'reason':'This exact occurrence expresses a ten-minute duration: numeral 十 followed by minute unit 分钟. The degree adverb 十分 and clock/bell 钟 are not the intended units.','review_reference':a['job_id']+': contextual repair proposal by original author; independent review pending.'}
 r['annotation_overrides'].append(o);new.append(copy.deepcopy(o))
r['revision']=2
r['lineage'].update({'supersedes':'a-000502-listening-003@1','predecessor_source':'content/'+str((D/'predecessor.jsonl').relative_to(C)),'predecessor_source_sha256':sha(D/'predecessor.jsonl'),'predecessor_content_sha256':chash(pre),'repair_job_id':a['job_id'],'repair_operator':'/root/v2_auth305_receptive','repair_method':'Two actual occurrence-scoped 十分钟 duration boundary overrides; all learner content, local glosses and prior overrides preserved.','actual_model':None})
removed=[]
for k in ['tokens','glossed_exceptions','field_annotations','supporting_entry_ids','required_known_vocabulary','frequency_support_exceptions','difficulty']:
 if k in r:removed.append(k);r.pop(k)
r['payload'].pop('estimated_seconds',None)
for q in r['payload']['questions']:q.pop('evidence_span',None)
r['status']={'generation':'authored','mechanical':'pending','model_review':'pending','human_review':'pending','publication':'draft'}
assert [x['id'] for x in records]==a['allocated_asset_ids']
assert [x['revision'] for x in records]==[2,2,2,2,2,1]
assert r['payload']['author_support_glosses']==pre['payload']['author_support_glosses']
assert r['annotation_overrides'][:-2]==pre['annotation_overrides']
assert r['text']==pre['text'] and r['instructions']==pre['instructions'] and r['pattern_ids']==pre['pattern_ids'] and r['content_family_id']==pre['content_family_id']
assert r['payload']['scenario']==pre['payload']['scenario'] and r['payload']['turns']==pre['payload']['turns']
for x,y in zip(r['payload']['questions'],pre['payload']['questions']):assert x=={k:v for k,v in y.items() if k!='evidence_span'}
assert r['text']=='\n'.join(t['text'] for t in r['payload']['turns'])
assert len(re.findall('[\u3400-\u9fff]',r['text']))==53
assert all(r['text'].count(q['evidence_quote'])==1 for q in r['payload']['questions'])
spans={}
for o in r['annotation_overrides']:
 s=r
 for k in o['field_path']:s=s[k]
 found=[m.start() for m in re.finditer(re.escape(o['surface']),s)];assert 0<o['occurrence']<=len(found)
 st=found[o['occurrence']-1];en=st+len(o['surface']);p=tuple(o['field_path']);assert ''.join(o['pieces'])==o['surface'];assert not any(st<e and b<en for b,e in spans.setdefault(p,[]));spans[p].append((st,en))
 assert 'turns' not in o['field_path'] and 'evidence_quote' not in o['field_path']
assert chash(pre)=='4917703d4787b7d2cab4beb8ca593878dde96d0c54a5651a5ae3c6c0977c7729'
# Five exact carried lines, including their derived metadata and provenance.
out=[json.dumps(x,ensure_ascii=False,separators=(',',':')) if i==2 else lines[i] for i,x in enumerate(records)]
(D/'assets.jsonl').write_text('\n'.join(out)+'\n')
for i in [0,1,3,4,5]:assert out[i].encode()==lines[i].encode() and records[i]==old[i]
# Pinned inputs and all historical bytes remain unchanged.
for p,h in a['input_hashes'].items():assert sha(C/p)==h,p
handoff={'job_id':a['job_id'],'worker_identity':a['worker_identity'],'runtime_identity':'/root/v2_auth305_receptive','repair_round':2,'model_provenance':{'requested_model':a['model'],'requested_reasoning_effort':a['reasoning_effort'],'actual_model':None,'reason':'Runtime model identifier is not exposed; no inferred model attribution.'},'assignment_sha256':sha(D/'assignment.json'),'input_hash_verification':{'result':'all26_match_before_and_after','hashes':a['input_hashes']},'produced_ids':[x['id'] for x in records],'revisions':{x['id']:x['revision'] for x in records},'new_revision_ids':['a-000502-listening-003'],'exact_carried_ids':[x['id'] for i,x in enumerate(records) if i!=2],'output_sha256':{'assets.jsonl':sha(D/'assets.jsonl')},'source_sha256':sha(src),'predecessor':{'source':'content/'+str((D/'predecessor.jsonl').relative_to(C)),'source_sha256':sha(D/'predecessor.jsonl'),'content_sha256':chash(pre),'revision':1},'exact_context_changes':new,'other_changes':{'revision':'L0031→2 only','lineage':'Immediate exact one-record predecessor binding, current repair job and actual author identity.','status':'L003 workflow checks remain pending; no acceptance.','derived_fields_removed_for_coordinator_regeneration':removed+['payload.estimated_seconds','payload.questions[*].evidence_span']},'local_checks':{'result':'passed','exact_allocation_and_revisions':True,'five_carried_records_byte_equivalent_to_pinned_lines':True,'all_learner_strings_questions_keys_evidence_unchanged':True,'local_glosses_unchanged':True,'four_prior_overrides_preserved':True,'exactly_two_new_overrides_actual_nonoverlapping_occurrences':True,'no_mirrored_turn_or_evidence_overrides':True,'han_count_53_and_newline_turn_consistency':True,'predecessor_hash_matches_exact_record':True,'historical_and_input_files_unchanged':True,'mechanical_and_independent_review_not_run_by_author':True},'metadata_notes':['The carried R002@2 duplicate identical 目前 glosses remain exact and nonconflicting per coordinator instruction.','The task-specific one-new/five-carried requirement takes precedence over the copied generic required_outputs phrase describing three new revisions.','The prior context/discovery labels and artifacts remain untouched; this handoff makes no retrospective workflow claim.'],'unresolved_issues':[],'next_step':'Coordinator annotates L003 and regenerates its derived fields, runs pinned mechanical checks on the complete six-record set, then starts fresh independent blinded review. No author self-approval.','completed_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(D/'handoff.json').write_text(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'assets_sha256':sha(D/'assets.jsonl'),'handoff_sha256':sha(D/'handoff.json'),'local_checks':'passed','revisions':handoff['revisions']},ensure_ascii=False))
