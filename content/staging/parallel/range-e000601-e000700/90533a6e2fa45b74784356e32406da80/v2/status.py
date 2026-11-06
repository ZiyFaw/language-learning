"""Deterministic run-local evidence reconciliation; no semantic decisions."""
import json,sys,datetime
from pathlib import Path
R=Path(__file__).resolve().parent
ROOT=R.parents[5]
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter as s
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def main():
 ledger=s.read(R/'ledger.json');bundles=[s.read(p) for p in sorted((R/'current').glob('*.json'))]
 report=s.delivery_report(bundles,ledger['audit_seed']);write(R/'report.json',report)
 current={b['objective']['entry_id']:b for b in bundles}
 unique=set();passing=set();findings=[]
 all_reports={s.digest(a['report']):a['report'] for b in bundles for a in b['audits']}
 review_decisions=sum(len(rv['decisions']) for rv in all_reports.values())
 report_paths={}
 for path in sorted((R/'audits').glob('**/*report*.json')):
  obj=s.read(path)
  if isinstance(obj,dict) and 'reviewer_identity' in obj and 'decisions' in obj:report_paths[s.digest(obj)]=path
 for rv in all_reports.values():
  for decision in rv['decisions']:
   bd=rv['bindings'][decision['asset_id']];key=(decision['asset_id'],bd['revision'],bd['content_sha256']);unique.add(key)
   if decision['decision']=='pass' and not decision['blocking_findings']:passing.add(key)
 def current_blocking(bundle):
  return any(a.get('report',{}).get('bindings')==s.bindings(bundle) and any(d.get('decision')!='pass' or d.get('blocking_findings') for d in a.get('report',{}).get('decisions',[])) for a in bundle['audits'])
 current_passing_packs=[b for b in bundles if any(s.audit_pass(b,a) for a in b['audits']) and not current_blocking(b)]
 recorded={(a['report']['reviewer_identity'],b['objective']['entry_id']):a['report'] for b in bundles for a in b['audits']}
 for (reviewer,eid),review in sorted(recorded.items()):
  p=report_paths[s.digest(review)]
  for d in review['decisions']:
   binding=review['bindings'][d['asset_id']];key=(d['asset_id'],binding['revision'],binding['content_sha256']);unique.add(key)
   if d['decision']=='pass' and not d['blocking_findings']:passing.add(key)
   for i,f in enumerate(d['blocking_findings']):
    entry='e'+d['asset_id'].split('-')[1];b=current.get(entry);newpass=bool(b and s.bindings(b).get(d['asset_id'])!=binding and any(s.audit_pass(b,a) for a in b['audits']))
    issue_id=f'BLOCK-{review["reviewer_identity"]}-{d["asset_id"]}-{i+1}'
    issue={'issue_id':issue_id,'priority':0,'status':'resolved_by_revision_recheck' if newpass else 'blocking','asset_id':d['asset_id'],**binding,'source_report':str(p.relative_to(ROOT)),'evidence':f}
    resolution=ledger.get('issue_resolutions',{}).get(issue_id)
    if resolution:
     assert resolution['asset_id']==d['asset_id'] and resolution['binding']==binding
     for path_key,hash_key in [('source_report','source_report_sha256'),('adjudication_path','adjudication_sha256'),('recheck_path','recheck_sha256'),('recheck_bundle_path','recheck_bundle_sha256')]:assert s.file_hash(ROOT/resolution[path_key])==resolution[hash_key]
     adjudication=s.read(ROOT/resolution['adjudication_path'])
     assert adjudication['decision']=='block_not_supported' and adjudication['bindings'][d['asset_id']]==binding
     rechecked=s.read(ROOT/resolution['recheck_bundle_path'])
     assert s.bindings(rechecked)[d['asset_id']]==binding
     assert any(a['report']['reviewer_identity']==resolution['recheck_identity'] and s.audit_pass(rechecked,a) for a in rechecked['audits'])
     issue.update(status=resolution['status'],resolution=resolution)
    findings.append(issue)
  for f in review.get('minor_findings',[]):
   findings.append({'issue_id':f.get('finding_id',f.get('issue_id','MIN-'+s.digest(f)[:12])),'priority':2,'status':'open_for_later_editorial_pass','source_report':str(p.relative_to(ROOT)),'evidence':f})
 for e,b in current.items():
  for flag in b['flags']:
   flag_status='resolved_by_current_audit' if any(s.audit_pass(b,a) for a in b['audits']) else ('reviewed_current_audit_not_passing' if any(a.get('report',{}).get('bindings')==s.bindings(b) and (flag['id'] in a.get('report',{}).get('resolved_flag_ids',[]) or flag['id'] in {d.get('flag_id') for d in a.get('report',{}).get('flag_decisions',[])}) for a in b['audits']) else 'pending_independent_case_review')
   findings.append({'issue_id':flag['id'],'priority':1,'status':flag_status,'entry_id':e,'evidence':flag})
  findings.append({'issue_id':'SCOPE-'+e,'priority':3,'status':'outstanding','entry_id':e,'objective_sha256':s.objective_hash(b['objective']),'remaining_inventory':'unresolved','outstanding_scope':b['objective'].get('outstanding_scope',[]),'next_action':'Expand and independently review remaining senses/constructions before whole-entry completion.'})
  if current_blocking(b) or not any(s.audit_pass(b,a) for a in b['audits']):
   queued={'issue_id':'REVIEW-'+e,'priority':1 if e in report['audit_plan']['required_audit'] else 2,'status':'pending','entry_id':e,'bindings':s.bindings(b),'next_action':'Fresh independent blind-before-reveal starter audit.'}
   if ledger['entries'].get(e)=='quarantined':
    queued.update(status='quarantined_first_pass_repair_exhausted',next_action='Retain failure; defer further repair to a separately authorized later editorial pass and obtain a fresh bound recheck after revision. No further first-pass repair.')
   elif current_blocking(b) and any(s.audit_pass(b,a) for a in b['audits']) and any(x.get('asset_id') in s.bindings(b) and x.get('resolution') for x in findings):
    queued.update(status='pending_central_review_precedence',next_action='Preserve exact adjudication and passing recheck. Await central audit-report precedence interface; do not rewrite content or repeat audits merely to bypass retained blocking evidence.')
   findings.append(queued)
 now=datetime.datetime.now(datetime.UTC);elapsed_end=datetime.datetime.fromisoformat(ledger['stopped_at']) if ledger.get('stopped_at') else now;categories={'starter_complete':[],'in_progress':[],'blocked_or_deferred':[],'not_started':[]}
 for e,state in report['states'].items():
  if e not in current:
   findings.append({'issue_id':'MISSING-'+e,'priority':1,'status':'outstanding','entry_id':e,'reason':'missing_starter_assets','missing_types':list(s.TYPES),'next_action':'Screen objective, author five records, validate, then run any required independent audit.'})
   if not (R/'objectives/frozen'/f'{e}.json').exists() and not (R.parent/'objectives/frozen'/f'{e}.json').exists():
    findings.append({'issue_id':'LEXICAL-'+e,'priority':1,'status':'outstanding','entry_id':e,'reason':'unresolved_lexical_objective','next_action':'Source-supported high-reasoning proposal and fresh independent high-reasoning screen.'})
  if e in report['usable_entry_ids']:category='starter_complete'
  elif ledger['entries'].get(e) in ('quarantined','blocked','deferred'):category='blocked_or_deferred'
  elif e in current or ledger['entries'].get(e)!='unstarted':category='in_progress'
  else:category='not_started'
  categories[category].append(e)
 counts={k:len(v) for k,v in categories.items()};assert sum(counts.values())==100
 write(R/'assignment-forms.json',[{'entry_id':e['id'],'form':e['canonical_form'],'current_state':next(k for k,v in categories.items() if e['id'] in v)} for e in s.inputs()['entries']])
 current_revisions={(asset,binding['revision'],binding['content_sha256']) for b in bundles for asset,binding in s.bindings(b).items()}
 all_revisions=set(current_revisions)
 for b in bundles:
  for h in b['history']:
   for a in h['assets']:all_revisions.add((a['id'],a['revision'],s.common.content_hash(a)))
 stat={'as_of':now.isoformat(),'elapsed_seconds':(elapsed_end-datetime.datetime.fromisoformat(ledger['started_at'].replace('Z','+00:00'))).total_seconds(),'run_state':ledger.get('run_state','active'),'counts':counts,'entry_ids':categories,'current_assets_authored':report['authored_records'],'current_assets_mechanically_valid':report['mechanically_valid_records'],'actual_audited_asset_revisions':len(unique),'passing_audited_asset_revisions':len(passing),'current_passing_audited_records':sum(len(b['assets']) for b in current_passing_packs),'current_passing_audited_packs':len(current_passing_packs),'released_audit_coverage_records':report['audited_records'],'full_independent_approvals':0,'human_approvals':0,'initial_primary_ready':False,'full_reserve_ready':False,'whole_entry_inventory_complete':False,'ownership_state':ledger['ownership_state']}
 stat.update(authored_asset_revisions_including_predecessors=len(all_revisions),retained_predecessor_asset_revisions=len(all_revisions-current_revisions),current_assets_actually_audited=len(unique & current_revisions),actual_recorded_review_decisions=review_decisions)
 # Objective-screen findings remain traceable alongside later asset findings.
 for path in sorted((R/'objectives').glob('LEX-SCREEN-*/*.json')):
  review=s.read(path)
  if not isinstance(review,dict) or 'decision' not in review or 'objective_sha256' not in review:continue
  entry=path.name[:7];frozen=R/'objectives/frozen'/f'{entry}.json'
  revised=s.read(frozen) if frozen.exists() else None
  resolved=bool(revised and s.objective_hash(revised)!=review['objective_sha256'] and revised.get('review',{}).get('decision')=='screened_for_starter')
  for field,priority in [('blocking_findings',0),('minor_findings',2)]:
   for index,evidence in enumerate(review.get(field,[]),1):
    findings.append({'issue_id':f'OBJECTIVE-{path.parent.name}-{entry}-{field}-{index}','priority':priority,'status':'resolved_by_revised_objective_recheck' if field=='blocking_findings' and resolved else ('blocking' if field=='blocking_findings' else 'retained_for_editorial_followup'),'entry_id':entry,'objective_sha256':review['objective_sha256'],'source_report':str(path.relative_to(ROOT)),'source_report_sha256':s.file_hash(path),'evidence':evidence})
 findings.extend(ledger.get('central_proposals',[]))
 write(R/'status.json',stat);write(R/'improvement-queue.json',{'as_of':now.isoformat(),'items':sorted(findings,key=lambda f:(f['priority'],f['issue_id']))})
 print(json.dumps({k:v for k,v in stat.items() if k!='entry_ids'},ensure_ascii=False))
if __name__=='__main__':main()
