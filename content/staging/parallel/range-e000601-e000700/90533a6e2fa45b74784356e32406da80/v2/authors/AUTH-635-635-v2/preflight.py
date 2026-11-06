from pathlib import Path
import json,sys,datetime,hashlib
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41'); BASE=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2'; OWN=BASE/'authors/AUTH-635-635-v2'
sys.path.insert(0,str(ROOT/'content/production/starter')); import starter
packet_path=BASE/'packets/AUTH-635-635-v2.json'; packet=starter.read(packet_path); p=packet['items'][0]
semantic_path=OWN/'e000635-semantic.json'; semantic=starter.read(semantic_path)
checks={'recorded_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'semantic_path':str(semantic_path.relative_to(ROOT)),'semantic_sha256':starter.file_hash(semantic_path),'scope':'Saved-byte mechanical preflight only. No independent semantic approval.','prior_builder_attempts':[{'attempt':1,'result':'stopped before semantic save by explicit assertion','finding':'An unused annotation-map entry contained the target inside a longer support chunk. Removed it, enforcing exact target mapping. No semantic/preflight artifact was overwritten.'}],'input_hash_mismatches':[]}
for path,expected in packet['input_hashes'].items():
    if starter.file_hash(ROOT/path)!=expected: checks['input_hash_mismatches'].append(path)
obj_path=ROOT/p['objective_path']; obj=starter.read(obj_path)
checks['objective_file_sha256']=starter.file_hash(obj_path)
assert checks['objective_file_sha256']==p['objective_file_sha256']
assert obj==p['objective']
assert starter.objective_hash(obj)==p['job']['objective_sha256']
checks['frozen_objective_matches_packet']=True
try:
    bundle=starter.assemble(obj,p['job'],semantic)
    checks['errors']=starter.validate_bundle(bundle)
    starter.save(OWN/'e000635-dry-bundle.json',bundle)
    # Reload the saved dry assembly too; this is not a canonical current bundle.
    checks['saved_dry_bundle_errors']=starter.validate_bundle(starter.read(OWN/'e000635-dry-bundle.json'))
    checks['shared_receptive_han']=sum('\u3400'<=c<='\u9fff' for c in semantic['reading']['text'])
    checks['all_five_records']=len(bundle['assets'])==5
    checks['field_coverage_count']={a['type']:len(a['field_annotations']) for a in bundle['assets']}
    checks['result']='passed'
except Exception as e:
    checks['result']='failed';checks['error']=str(e)
starter.save(OWN/'preflight-001.json',checks)
print(json.dumps(checks,ensure_ascii=False))
