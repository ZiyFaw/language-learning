"""Run-local deterministic orchestration; never authors semantics or decisions."""
import json,sys,hashlib,datetime,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6]
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter as s
R=Path(__file__).resolve().parent
def save(name,data):s.save(R/name,data)
def ledger_event(event):
 p=R/'ledger.json';x=s.read(p);x.setdefault('events',[]).append({'at':datetime.datetime.now(datetime.UTC).isoformat(),**event});p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def assemble(start,end=None):
 end=min(start+4,700) if end is None else end;s.require(601<=start<=end<=700 and end-start<5,'invalid bounded batch');j=f'AUTH-{start}-{end}-v2';packet=s.read(R/'packets'/f'{j}.json');results=[]
 for item in packet['items']:
  sem=s.read(ROOT/item['semantic_output']);b=s.assemble(item['objective'],item['job'],sem);e=item['entry_id'];p=R/'bundles'/f'{e}-r1.json';s.save(p,b);shutil.copyfile(p,R/'current'/f'{e}.json')
  results.append({'entry_id':e,'bundle':str(p.relative_to(ROOT)),'file_sha256':s.file_hash(p),'bindings':s.bindings(b),'semantic_sha256':s.file_hash(ROOT/item['semantic_output'])})
 save('validation/'+j+'.json',{'valid':True,'assets':5*len(results),'results':results});ledger_event({'job_id':j,'state':'mechanical_validation_passed','results':results});report()
def assemble_one(entry,job=None,selected_source=None,selected_sha256=None):
 start=601+((int(entry[1:])-601)//5)*5;j=job or f'AUTH-{start}-{start+4}-v2';packet=s.read(R/'packets'/f'{j}.json')
 item=next(x for x in packet['items'] if x['entry_id']==entry)
 source=ROOT/(selected_source or item['semantic_output'])
 if selected_source:
  s.require(source.resolve().is_relative_to((ROOT/packet['owned_path']).resolve()),'selected author source outside owned path')
  s.require(selected_sha256 and s.file_hash(source)==selected_sha256,'selected saved-source hash mismatch')
 sem=s.read(source);b=s.assemble(item['objective'],item['job'],sem)
 dest=R/'bundles'/f'{entry}-r1.json';s.save(dest,b);shutil.copyfile(dest,R/'current'/f'{entry}.json')
 result={'entry_id':entry,'bundle':str(dest.relative_to(ROOT)),'file_sha256':s.file_hash(dest),'bindings':s.bindings(b),'semantic_source':str(source.relative_to(ROOT)),'semantic_sha256':s.file_hash(source)}
 save('validation/'+j+'-'+entry+'.json',{'valid':True,'assets':5,'result':result});ledger_event({'job_id':j,'state':'mechanical_validation_passed','result':result});report()

def report():
 bundles=[s.read(p) for p in sorted((R/'current').glob('*.json'))];x=s.delivery_report(bundles,s.read(R/'ledger.json')['audit_seed']);p=R/'report.json';p.write_bytes(s.encoded(x));print(json.dumps({k:x[k] for k in ['usable_starter_packs','authored_records','mechanically_valid_records','audited_records','audit_complete','audit_plan']},ensure_ascii=False))
def blind(ids,job):
 out=R/'audits'/job;out.mkdir(parents=True)
 files=[]
 for e in ids:
  b=s.read(R/'current'/f'{e}.json');p=out/f'{e}-blind.json';s.save(p,s.blind_packet(b,job));files.append({'entry_id':e,'path':str(p.relative_to(ROOT)),'sha256':s.file_hash(p)})
 packet={'job_id':job,'reviewer_identity':job,'requested_model':'gpt-6.1-sol','actual_model':None,'reasoning_effort':'high','role':'independent_starter_audit','phase':'blind','release_commit':'d9ee1b4167850a3ccab9809d8e53cb36379cc7dd','profile':s.PROFILE,'inputs':files,'owned_path':str(out.relative_to(ROOT)),'outputs':'For each input save ENTRY-answers.json with reviewer_identity, blind_sha256 using starter.digest(parsed ENTRY-blind.json), recorded_at actual ISO timestamp, answers list of asset_id,question_id,answer. Save your actual independent choices before any reveal.','exclusions':['No workers','Read no full bundles, keys, source semantic files or author handoffs before reveal','No ledger or current-state changes','No review claims before inspection']}
 s.save(out/'packet.json',packet);print(str(out/'packet.json'))
def reveal(ids,job):
 out=R/'audits'/job
 for e in ids:
  b=s.read(R/'current'/f'{e}.json');blind=s.read(out/f'{e}-blind.json');answers=s.read(out/f'{e}-answers.json');p=out/f'{e}-reveal.json';s.save(p,s.reveal_packet(b,blind,answers))
 print(str(out))
def record(ids,job):
 out=R/'audits'/job;res=[]
 for e in ids:
  b=s.read(R/'current'/f'{e}.json');audit={k:s.read(out/f'{e}-{k}.json') for k in ['blind','answers','reveal','report']}
  # Same released CLI behavior; preserve all actual reports including blocking ones.
  s.require(audit['report']['bindings']==s.bindings(b),'audit must bind current assets');b['audits'].append(audit);dest=out/f'{e}-audited.json'
  if dest.exists():s.require(s.read(dest)==b,'existing audited artifact differs from exact recorded audit')
  else:s.save(dest,b)
  shutil.copyfile(dest,R/'current'/f'{e}.json');res.append({'entry_id':e,'pass':s.audit_pass(b,audit)})
 ledger_event({'job_id':job,'state':'audit_recorded','results':res});print(json.dumps(res));report()
def lexical(start,end=None):
 end=min(start+4,700) if end is None else end;s.require(601<=start<=end<=700 and end-start<5,'invalid bounded batch');j=f'LEX-{start}-{end}-v2'
 entries=[e for e in s.inputs()['entries'] if start<=int(e['id'][1:])<=end]
 packet={'job_id':j,'batch_id':f'batch-{start}-{end}','role':'lexical_author','worker_identity':j,'requested_model':'gpt-6.1-sol','actual_model':None,'reasoning_effort':'high','release_commit':'d9ee1b4167850a3ccab9809d8e53cb36379cc7dd','dataset_version':'zh-Hans-en-3000-0.1.0','source_versions':['cedict-20261103','wordfreq-3.1.1'],'profile':s.PROFILE,'prompt_version':'starter-lexical-v2','validator_sha256':s.file_hash(s.HERE/'starter.py'),'input_hashes':{k:v for k,v in s.read(s.HERE/'release.json')['input_hashes'].items() if k.endswith('inputs/range-e000601-e000700.json') or k.endswith('starter/reservations.json')},'entries':entries,'allocations':[],'output_directory':str((R/'objectives'/j).relative_to(ROOT)),'handoff':str((R/'handoffs'/f'{j}.json').relative_to(ROOT)),'required_outputs':'One supported narrow contemporary objective per entry, with essential usage limits and outstanding_scope preserving additional meanings/constructions/readings; review omitted for independent screening. Exact starter.check_objective fields otherwise.','scaffolds':'Standard Mandarin, simplified; numbered target pinyin exact source; no HSK assumptions or unreviewed traditional equivalences; no automatic first-gloss selection','allowed_support':'Not applicable to lexical-only job; lesson support selected later','grammar_prerequisites':'State necessary construction limits; later asset IDs must use pinned foundation','development_examples':[],'exclusions':['No lesson assets','No workers','No outside allocations','No state/shared edits','No self-review','No full inventory finalization'],'unresolved_issue_format':{'entry_id':'exact ID','finding':'specific evidence gap','next_action':'bounded exception or defer'},'validation_commands':['JSON parse; exact source-row SHA256; pool membership; starter.objective_hash (no review yet)']}
 for e in entries:
  p=s.pool(e['id']);packet['allocations'].append({'entry_id':e['id'],'sense_id':p['sense_ids'][0],'pronunciation_id':p['pronunciation_ids'][0],'pattern_id':p['pattern_ids'][0]})
 save('packets/'+j+'.json',packet);print(str(R/'packets'/f'{j}.json'))
if __name__=='__main__':
 command=sys.argv[1]
 if command in ('assemble','lexical'):globals()[command](int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else None)
 elif command=='report':report()
 elif command=='assemble_one':assemble_one(sys.argv[2],sys.argv[3] if len(sys.argv)>3 else None,sys.argv[4] if len(sys.argv)>4 else None,sys.argv[5] if len(sys.argv)>5 else None)
 else:globals()[command](sys.argv[2].split(','),sys.argv[3])
