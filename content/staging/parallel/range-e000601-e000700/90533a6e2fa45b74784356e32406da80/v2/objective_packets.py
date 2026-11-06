"""Prepare exact bounded objective screen packets and preserve reviewed freezes."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6]
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter as s
R=Path(__file__).resolve().parent
def prepare(start,end=None):
 end=min(start+4,700) if end is None else end;s.require(601<=start<=end<=700 and end-start<5,'invalid bounded batch');author=f'LEX-{start}-{end}-v2';job=f'LEX-SCREEN-{start}-{end}-v2'
 p={'job_id':job,'batch_id':f'batch-{start}-{end}','role':'independent_objective_screen','reviewer_identity':job,'requested_model':'gpt-6.1-sol','actual_model':None,'reasoning_effort':'high','release_commit':'d9ee1b4167850a3ccab9809d8e53cb36379cc7dd','profile':s.PROFILE,'author_identity':author,'lexical_packet':s.read(R/'packets'/f'{author}.json'),'objectives':[],'owned_path':str((R/'objectives'/job).relative_to(ROOT)),'handoff_path':str((R/'handoffs'/f'{job}.json').relative_to(ROOT)),'required_outputs':'Per-entry screen report: objective_sha256, reviewer_identity, decision screened_for_starter or changes_required, requested_model gpt-6.1-sol, actual_model null if unknown, reasoning_effort high, reviewed_at actual ISO timestamp, blocking_findings (empty iff actually passing), optional minor_findings. No content editing.','exclusions':['No workers','No lesson assets','No shared edits or ledger changes','No whole-entry approval','No source substitution','No commits/pushes'],'validation_commands':['Exact source hashes, reserved IDs, source-supported usage/pronunciation, s.check_objective with review in memory'],'unresolved_issue_format':{'entry_id':'exact ID','severity':'blocking or minor','field':'exact field','evidence':'specific source or grammatical issue','next_action':'repair or defer'}}
 for n in range(start,end+1):
  e=f'e{n:06}';f=R/'objectives'/author/f'{e}.json'
  if f.exists():p['objectives'].append({'entry_id':e,'path':str(f.relative_to(ROOT)),'file_sha256':s.file_hash(f),'objective_sha256':s.objective_hash(s.read(f)),'objective':s.read(f)})
 s.save(R/'packets'/f'{job}.json',p);print(str(R/'packets'/f'{job}.json'))
def freeze(start,end=None):
 end=min(start+4,700) if end is None else end;s.require(601<=start<=end<=700 and end-start<5,'invalid bounded batch');results=[]
 for n in range(start,end+1):
  e=f'e{n:06}';f=R/'objectives'/f'LEX-{start}-{end}-v2'/f'{e}.json';rv=R/'objectives'/f'LEX-SCREEN-{start}-{end}-v2'/f'{e}.json'
  if not rv.exists():rv=rv.with_name(f'{e}-screen.json')
  if not rv.exists():rv=rv.with_name(f'{e}-report.json')
  s.require(f.exists() and rv.exists(),f'missing objective or independent screen for {e}')
  obj=s.read(f);obj['review']=s.read(rv)
  if obj['review']['decision']!='screened_for_starter':continue
  s.check_objective(obj);dest=R/'objectives/frozen'/f'{e}.json';s.save(dest,obj);results.append({'entry_id':e,'path':str(dest.relative_to(ROOT)),'sha256':s.file_hash(dest),'objective_sha256':s.objective_hash(obj)})
 receipt=R/'validation'/f'objective-{start}-{end}.json'
 if receipt.exists():receipt=R/'validation'/f'objective-{start}-{end}-freeze-{len(list((R/"validation").glob(f"objective-{start}-{end}-freeze-*.json")))+1:03}.json'
 s.save(receipt,{'screened':len(results),'results':results});print(json.dumps(results))
if __name__=='__main__':globals()[sys.argv[1]](int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else None)
