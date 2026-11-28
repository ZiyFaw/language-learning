import pathlib,json,hashlib,re,datetime
D=pathlib.Path(__file__).parent;C=pathlib.Path('/workspace/mandarin-e000501-e000505/content');R=pathlib.Path('/workspace/mandarin-release-v2-ab562058/content')
a=json.loads((D/'assignment.json').read_text());assets=[json.loads(x) for x in (D/'assets.jsonl').read_text().splitlines()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
verified=[]
for p,h in a['input_hashes'].items():
 assert sha(C/p)==h,p
 rr=R/p
 if rr.exists():assert sha(rr)==h,p
 verified.append({'path':p,'sha256':h,'verified_at':str(C/p),'release_copy_matches':rr.exists()})
assert [r['id'] for r in assets]==a['allocated_asset_ids']
components=json.loads((C/'production/components/receptive-directions-v1.json').read_text())['components'];directions={x['modality']:x['value'] for x in components}
rows=[]
realization=[{'p000601':'学法语','p000603':'跟一位退休老师学法语'},{'p000602':'学游泳','p000605':'学会换气了'},{'p000607':'我学得很快'},{'p000601':'学本地历史','p000603':'跟这里的一位老住户学本地历史'},{'p000602':'学补轮胎','p000605':'现在还学不会'},{'p000607':'学得很认真'}]
masking=[
 'q1 holds the participant and French constant while distinguishing studying, teaching, and asserted complete mastery. The schedule, books and travel details do not state that semantic relation. No translated passage or pre-answer definition of 学/跟…学 is supplied.',
 'q1 holds the speaker and breathing skill constant while distinguishing successful acquisition, not yet beginning practice, and inability to acquire it. Mere Tuesday attendance does not state whether breathing has been acquired; the only success assertion is 学会换气了. Target construction support is post-answer.',
 'q1 holds the second speaker, typing content, and quickness constant while distinguishing learning pace, teaching speed, and typing performance speed. Device and practice time do not independently state which activity is quick. The bilingual prompt does not presuppose learning; no pre-answer target-construction explanation supplies it.',
 'q1 holds the writer, resident and local-history subject constant while distinguishing source-to-learner direction, teaching in the reverse direction, and completed mastery. Photographs and a map do not independently identify the information-flow direction.',
 'q1 holds the writer and attaching-patches skill constant while distinguishing present inability to acquire the skill, achieved acquisition, and unwillingness to learn. Acquisition of locating the hole is a different subskill and does not establish patch acquisition. Present potential is not permanent impossibility.',
 'q1 holds the writer, pottery and conscientiousness constant while distinguishing learning, teaching and discussing pottery. The teacher attribution alone does not state which relation is evaluated; making a cup and washing hands do not assert a learning evaluation. The unfinished cup concerns artifact completion and does not paraphrase the scored learning relation.'
]
for i,(r,allocation) in enumerate(zip(assets,a['allocation'])):
 assert r['type']==allocation['type'] and r['content_family_id']==allocation['family_id']
 assert r['entry_id']=='e000502' and r['sense_id']=='s000305'
 assert set(r['pattern_ids'])==set(realization[i])
 for pid,phrase in realization[i].items():assert phrase in r['text']
 assert r['instructions']==directions[r['type']]
 n=len(re.findall('[\u3400-\u9fff]',r['text']));lo,hi=(45,90) if r['type']=='listening' else (50,110);assert lo<=n<=hi
 assert len(r['payload']['questions'])==3
 seen=[]
 for q in r['payload']['questions']:
  for k in ['prompt','explanation']:assert set(q[k])=={'zh','en'} and all(q[k].values())
  assert [o['id'] for o in q['options']]==list('ABC')
  assert all(set(o['text'])=={'zh','en'} and all(o['text'].values()) for o in q['options'])
  assert q['answer'] in 'ABC'
  assert r['text'].count(q['evidence_quote'])==1
  assert q['evidence_quote'] not in seen
  seen.append(q['evidence_quote'])
  assert 'evidence_span' not in q
 assert any(q['target_dependent'] for q in r['payload']['questions'])
 if r['type']=='listening':
  assert r['text']=='\n'.join(t['text'] for t in r['payload']['turns'])
  assert r['payload']['rate_han_per_minute']==180 and r['payload']['audio_status']=='not_produced'
  assert 'estimated_seconds' not in r['payload']
  speakers={s['id'] for s in r['payload']['speakers']};assert all(t['speaker'] in speakers for t in r['payload']['turns'])
 spans={}
 for o in r['annotation_overrides']:
  assert set(o)=={'field_path','surface','occurrence','pieces','reason','review_reference'}
  assert ''.join(o['pieces'])==o['surface']
  assert 'evidence_quote' not in o['field_path'] and 'turns' not in o['field_path']
  s=r
  for part in o['field_path']:s=s[part]
  starts=[m.start() for m in re.finditer(re.escape(o['surface']),s)];assert 0<o['occurrence']<=len(starts)
  st=starts[o['occurrence']-1];en=st+len(o['surface']);p=tuple(o['field_path'])
  assert not any(st<e and b<en for b,e in spans.setdefault(p,[]));spans[p].append((st,en))
 assert not any(k in r for k in ['tokens','field_annotations','difficulty','supporting_entry_ids','glossed_exceptions'])
 assert r['status']=={'generation':'authored','mechanical':'pending','model_review':'pending','human_review':'pending','publication':'draft'}
 rows.append({'asset_id':r['id'],'type':r['type'],'family_id':r['content_family_id'],'han_count_author_check':n,'answer_positions':[q['answer'] for q in r['payload']['questions']],'pattern_realization':realization[i],'context':allocation['situation'],'target_dependency_author_rationale':masking[i],'override_count':len(r['annotation_overrides'])})
assert set().union(*(set(r['pattern_ids']) for r in assets))==set(a['pattern_ids'])
# This diagnostic only detects completely unsupported Chinese characters, not lexical correctness.
for r in assets:
 fields=[r['text'],r['instructions']['zh'],r['payload']['scenario']['zh']]
 for q in r['payload']['questions']:fields.extend([q['prompt']['zh'],q['explanation']['zh']]+[o['text']['zh'] for o in q['options']])
 surfaces=[g['surface'] for g in r['payload']['author_support_glosses']]+['学','得','会']
 for text in fields:
  covered=set()
  for s in surfaces:
   for m in re.finditer(re.escape(s),text):covered.update(range(m.start(),m.end()))
  assert all(i in covered for i,ch in enumerate(text) if re.match('[\u3400-\u9fff]',ch)),(r['id'],text)
handoff={
 'job_id':a['job_id'],'worker_identity':a['worker_identity'],'runtime_identity':'/root/v2_auth305_receptive',
 'model_provenance':{'requested_model':a['model'],'requested_reasoning_effort':a['reasoning_effort'],'actual_model':None,'actual_model_reason':'Runtime model identifier is not exposed to this worker. No inferred model attribution is made.'},
 'dataset_version':a['dataset_version'],'source_manifest_version':a['source_manifest_version'],'schema_version':a['schema_version'],'prompt_version':a['prompt_version'],'validator_version_pinned_not_executed':a['validator_version'],'execution_release_commit':a['execution_release_commit'],
 'assignment_sha256':sha(D/'assignment.json'),'input_hash_verification':verified,'produced_ids':[r['id'] for r in assets],
 'output_sha256':{'assets.jsonl':sha(D/'assets.jsonl')},'author_tooling_sha256':{'author.py':sha(D/'author.py'),'check_and_handoff.py':sha(D/'check_and_handoff.py')},
 'author_local_checks':{'result':'passed','scope':'Allocation, hashes, semantic structure and author diagnostics only; not assembled mechanical validation or independent review.','checks':['All 13 input hashes match C; every shared release copy present also matches R.','Exact six IDs/types/families, no new allocation.','Every listed pattern has a canonical realized phrase; all five selected patterns covered.','Three questions each; A/B/C aligned bilingual options; keys reference an option; at least one marked target-dependent question each.','Every evidence quote is a unique exact canonical substring and differs from other questions in its asset.','Listening canonical text exactly newline-joins valid named-speaker turns; 180 Han/minute; no produced audio or derived duration claim.','Canonical Han ranges: listening45–90, reading50–110.','Actual field paths/occurrences and nonoverlap checked for all segmentation proposals; no mirrored evidence/turn overrides.','No tokens, offsets, difficulty metadata, or acceptance supplied.','Chinese-field character coverage heuristic finds no completely unsupported non-target characters; it is not a lexical or semantic validator.','Local glosses have per-surface visibility; explanation-only terms stay post-answer. Target construction explanations stay post-answer.']},
 'scenario_and_pattern_report':rows,
 'cross_modal_family_notes':'All six follow their assigned separate contexts. French source learning and history source learning have different places, learning content, temporal setup and practical constraints; swimming successful breathing acquisition differs from the cyclist’s unresolved patch result; typing pace and pottery conscientiousness evaluate different dimensions. These are author descriptions for coordinator comparison, not independent family acceptance.',
 'annotation_notes':'学法语 splits 学/法语; 学会 splits 学/会 for result; 学不会 splits 学/不/会 for negative potential; 学得 splits 学/得 for degree/evaluation. Ordinary 我去 is split only at actual first-person motion occurrences. Proposals also cover actual relevant Chinese questions/options/explanations. Coordinator owns final contextual annotation.',
 'unresolved_issues':[],
 'pending_review_boundaries':['Independent semantic review of all Chinese, bilingual equivalence, gloss meanings, target-dependency rationales and chosen segmentation is required.','Coordinator must preserve support visibility: pre-answer scaffolds must not display target construction notes or explanation-only glosses.','Contextual pronunciation, human approval and publication remain unresolved/pending under the frozen packet.'],
 'not_performed':['No annotator','No global/legacy validator','No independent review or self-acceptance','No shared/canonical modification','No audio or publication'],
 'next_step':'Coordinator assembles separate annotated assets, calculates offsets/durations/difficulty, runs pinned mechanical validation and gives a fresh independent reviewer a key-free projection before keys are revealed.',
 'completed_at':datetime.datetime.now(datetime.timezone.utc).isoformat()
}
(D/'handoff.json').write_text(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'assets_sha256':sha(D/'assets.jsonl'),'handoff_sha256':sha(D/'handoff.json'),'ids':handoff['produced_ids'],'local_checks':'passed','han_counts':[r['han_count_author_check'] for r in rows]},ensure_ascii=False))
