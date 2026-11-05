import datetime,hashlib,json,pathlib,runpy
C=pathlib.Path('/workspace/mandarin-e000511-e000515-v2-work/content');B=C/'staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b';D=B/'V2-COORDINATOR-26f023aa'
def read(p):return json.loads(p.read_text())
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def repo(p):return p.relative_to(C.parent).as_posix()
state=runpy.run_path('/tmp/reconcile_511_v2.py');latest=state['latest'];l=read(B/'v2-ledger.json')
rp=B/'V2-REVIEW-s000505-REC-26f023aa/review.json';r=read(rp)
assert l['jobs'][r['job_id']]['review_sha256']==h(rp)
failed=[a for a,x in latest.items() if not x['accepted_draft']]
assert set(failed)=={x['asset_id'] for x in r['assets'] if x['decision']!='accepted_draft'}
assert all(x['mechanical_passed'] and x['review_decisions'] for x in latest.values())
s=read(D/'scope-v2-007-draft.json')
for p in [D/'family-s505-001.json',D/'current-compatibility-v2-007.json']:
    s['extra_evidence'].append(repo(p))
if failed:
    s['blocked'].append({'id':'S505-RECEPTIVE-REPAIR','severity':'major','finding':'Six current receptive assets are authored and mechanically valid but fail independent assessment review: the sole target question can be answered from the supported parallel positive propositions without knowing 亦. L002 q3 also has overlapping service-desk/front-desk options. These revisions are not accepted and cannot count toward family readiness.','next_action':'On a later authorized resume, repair all six assessments in bounded author jobs with actual target-meaning dependence and exclusive choices; preserve r1, increment revisions and obtain fresh blinded review where the assessment premise changes. Do not reuse correct key agreement as approval.'})
s['remaining']=[f"User requested stop after this review round. Current assets: {l['progress']['authored']} authored, {l['progress']['mechanically_valid']} mechanically valid, {l['progress']['independently_asset_reviewed']} independently asset-reviewed, {l['progress']['accepted_draft']} accepted drafts; human/integrated/published/audio all zero.", 'e000511 书: three complete initial objectives (book s485, letter s486, document s487),39 accepted assets. Write s488 has independently approved joint lexical scope (core p966 plus supplemental p967) but no assets; all13 remain. Create its new immutable objective and updated family plan before authoring.', 'e000512 亦: six authored receptive r1 assets require semantic repair and renewed independent review; three speaking, three writing and one introduction have not been authored. All13 accepted-coverage slots remain.', 'e000513 别: six selected supported senses require78 initial assets. The separate bie4 s534 inventory disposition remains blocked on sense-matching usage/register evidence; do not infer it from 别扭 or count it as a justified deferral.', 'e000514 努力 and e000515 只要: lexical research and review are unstarted in the next cohort; final sense inventories and asset quantities remain undetermined.', 'Known selected requirement143 assets;39 accepted and104 missing accepted-coverage slots. Six of the104 have authored/mechanically valid rejected r1 evidence. This lower bound excludes any new taught objectives needed after resolving s534 or researching e514/e515.', 'Initial-primary family availability passes all15 subsets for each of the three completed objectives. Full-reserve gate fails any subset with a receptive modality; all other selected objectives remain incomplete. No whole assigned entry, complete assignment or learner publication is claimed.']
assert len(failed)==6 and l['progress']['accepted_draft']==39,'Update explicit checkpoint wording if review outcome differs'
out=D/'scope-v2-007.json';assert not out.exists();out.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
l['blockers']=s['blocked'];l['execution_boundary']={'instruction':'Finish current round, push completed work, record progress and remaining work in PR, then stop.','production_round_finished_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'remaining_authorized_action':'Validate/package and submit checkpoint, push branch and update draft PR; no new author or repair batch.','unfinished_asset_ids':failed,'active_author_workers':0,'active_reviewer_workers':0,'no_background_work':True}
for jid,j in l['jobs'].items():
    j['worker_active']=False;j['lease_state']='released_local_worker'
    if jid=='V2-AUTH-s000505-REC-26f023aa':j.update(state='quarantined',next_action='Retain exact rejected r1; new authorized revision and fresh review required for all six; see V2-REVIEW-s000505-REC-26f023aa/review.json.')
    if jid=='V2-REVIEW-s000505-REC-26f023aa':j['next_action']='Review round complete. Findings remain unaddressed; no active worker. Resume with bounded repairs only after user requests resumption.'
(B/'v2-ledger.json').write_text(json.dumps(l,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'scope':str(out),'failed_assets':failed,'progress':l['progress']}))
