import json,hashlib,sys,os
from pathlib import Path
sys.path.insert(0,'content/production/starter');import starter
p=Path('content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'); packet=json.loads((p/'packets/AUTH-624-625-v2.json').read_text()); out=Path(packet['owned_path'])
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
report={'job_id':packet['job_id'],'validation':'unchanged starter.assemble and starter.validate_bundle from saved semantic and frozen objective files; CLI validate also returned valid true for each saved dry bundle','entries':[],'known_semantic_or_annotation_flags':[],'actual_model':None,'requested_model':'gpt-6.1-sol','reasoning_effort':'medium','execution_release':packet['execution_release'],'profile':packet['profile'],'release_commit':packet['release_commit'],'publication':'draft; independent/human review pending; no approval claimed'}
contexts={
'e000624':{'introduction':'Two children individually draw the same tree during informal art.','shared_receptive':'An exhibition organizer explains how two judges evaluate one photograph.','speaking':'Adult siblings arrange individual birthday calls to their mother.','writing':'Project partners justify each saving a shared file before computer repair.'},
'e000625':{'introduction':'A community-garden member identifies the south side for volunteers growing vegetables.','shared_receptive':'A transport employee identifies the east-side waiting location before boarding.','speaking':'Two parents coordinate a lost-key search beside a playground slide.','writing':'A fair organizer proposes the window side of a multipurpose room for drawing and explains the daylight benefit.'}}
comparisons={
'e000624':[
['introduction','shared_receptive','Creating personal drawings versus decoding a procedure for evaluating an existing photograph; different actual actions and purposes.'],
['introduction','speaking','Describing creative activity versus coordinating family birthday communication.'],
['introduction','writing','Making artwork versus justifying recoverable digital-file preservation against equipment risk.'],
['shared_receptive','speaking','Understanding an assessment procedure versus producing a plan for personal phone calls.'],
['shared_receptive','writing','Evaluating a photograph versus preserving digital work through repair; no evaluation facts reused.'],
['speaking','writing','Birthday contact with a parent versus reasoned data-preservation planning; no common story or practical goal.']],
'e000625':[
['introduction','shared_receptive','Routine vegetable cultivation versus interpreting passenger waiting-location instructions.'],
['introduction','speaking','Established productive garden use versus immediate recovery search for a missing key.'],
['introduction','writing','Reporting current cultivation versus proposing a temporary fair drawing layout and justifying daylight suitability.'],
['shared_receptive','speaking','Transport waiting notice versus directing cooperative search attention to recover property.'],
['shared_receptive','writing','Current boarding arrangements versus a future indoor creative-activity layout; no waiting story reused.'],
['speaking','writing','Searching for an object with unknown exact position versus choosing and defending an activity location.']]}
checks={
'e000624':{'distinction':'Same two judges and same photograph: individual evaluation actions versus a joint evaluation, with only one judge evaluating as the third alternative.','target_removal':'Without 分别 the clause merely says the two judges evaluate this photograph; both individual and collective performance remain possible. The plural subject alone cannot choose between A and B.','shortcut_review':'No separate forms, scores, no-discussion rule, different rooms, independent-opinion claim, or timing-based answer distinction. Schedule facts do not settle participation distribution. All options retain the same judges, photograph and evaluation action.','scope':'No ordered correspondence, verbal parting, different outcomes, timing or destination entailment.','writing_prompt_equivalence':'Both languages explicitly require the plural subject + target + save-file form and a reason about retaining a recoverable copy.','correction':'Move postposed 分别 before the supported calling phrase in the selected plain construction.'},
'e000625':{'distinction':'Classify what spatial location the notice identifies: a zone, one exact fixed standing point, or a route to follow.','target_removal':'The sign identifies east side without defining spatial extent; removing 区域 leaves no zone/point/route classification. 在 alone cannot select between spatial alternatives.','shortcut_review':'No map, shaded region, whole-section paraphrase, fixed-point prohibition, route prohibition, or target-string matching in options. East Side supplies the referent without defining its spatial type.','point_compatibility':'The point option claims the notice IDENTIFIES one exact standing point. Merely standing at some point within the named zone is compatible and is never marked false. The key grants no permission to stand anywhere, no size or exact boundary.','writing_prompt_equivalence':'Both languages require subject + 在这个区域 + drawing arrangement and a 因为 reason for drawing suitability; daylight is contextual rather than a lexical entailment.','correction':'Restores the area noun after 那个 for the required full locative construction; explanation qualifies the selected task form.'}}
for i in packet['items']:
 e=i['entry_id'];obj=json.loads(Path(i['objective_path']).read_text());sem=json.loads(Path(i['semantic_output']).read_text());b=starter.assemble(obj,i['job'],sem);saved=json.loads((out/(e+'-dry-bundle.json')).read_text());assert b==saved;assert not starter.validate_bundle(saved)
 assert sha(i['objective_path'])==i['objective_file_sha256']
 target='分别' if e=='e000624' else '区域'; nfields=0
 for a in b['assets']:
  for f in [{'text':a['text'],'tokens':a['tokens']}]+a['field_annotations']:
   assert sum(t['entry_id']==e for t in f['tokens'])==f['text'].count(target),(e,a['type'],f['text'])
   nfields+=1
 report['entries'].append({'entry_id':e,'semantic_path':i['semantic_output'],'semantic_sha256':sha(i['semantic_output']),'dry_bundle_path':str(out/(e+'-dry-bundle.json')),'dry_bundle_sha256':sha(out/(e+'-dry-bundle.json')),'frozen_objective_sha256':sha(i['objective_path']),'five_asset_records':5,'shared_receptive_han':b['assets'][1]['difficulty']['han_characters'],'mechanical_errors':[],'annotated_text_and_fields_checked':nfields,'situations':contexts[e],'six_pairwise_material_comparisons':comparisons[e],'target_dependency_and_scope_checks':checks[e],'flags':[]})
report['support_policy']='Every canonical and discover_fields Chinese field has author-chosen contextual pinyin/gloss segments; only the exact frozen target is entry-mapped. Bounded phrase scaffolds are declared in usage notes and support_scaffold/construction_support. No new grammar IDs. Numbered target readings match frozen objectives. No dictionary auto-selection.'
report['owned_sources']=[{'path':str(f),'sha256':sha(f)} for f in sorted(out.iterdir()) if f.is_file()]
handoff=Path(packet['handoff_path']);assert not handoff.exists();handoff.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
for f in out.iterdir():
 if f.is_file():f.chmod(0o444)
handoff.chmod(0o444)
print(json.dumps({'handoff_path':str(handoff),'handoff_sha256':sha(handoff),'entries':[{k:i[k] for k in ['entry_id','semantic_sha256','dry_bundle_sha256','shared_receptive_han']} for i in report['entries']]},indent=2))
