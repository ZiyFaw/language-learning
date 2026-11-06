import json,sys,hashlib,subprocess
from pathlib import Path
ROOT=Path('/workspace/mandarin-starter-v2-d9ee1b41');BASE=ROOT/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2';OWN=BASE/'authors/AUTH-649-650-v2'
sys.path.insert(0,str(ROOT/'content/production/starter'));import starter as s
packet_path=BASE/'packets/AUTH-649-650-v2.json';packet=s.read(packet_path)
report={'packet_sha256':s.file_hash(packet_path),'release_commit':packet['release_commit'],'entries':[],'release_input_checks':{}}
for rel,expected in packet['input_hashes'].items():
 actual=s.file_hash(ROOT/rel);assert actual==expected,(rel,actual,expected)
 blob=subprocess.check_output(['git','show',packet['release_commit']+':'+rel],cwd=ROOT)
 assert hashlib.sha256(blob).hexdigest()==expected,rel
 report['release_input_checks'][rel]='passed exact bytes and pinned release'
for item in packet['items']:
 eid=item['entry_id'];obj=s.read(ROOT/item['objective_path']);sem_path=OWN/(eid+'-semantic-002.json');semantic=s.read(sem_path)
 assert obj==item['objective'];assert s.file_hash(ROOT/item['objective_path'])==item['objective_file_sha256'];assert s.objective_hash(obj)==item['job']['objective_sha256']
 bundle=s.assemble(obj,item['job'],semantic);errs=s.validate_bundle(bundle);assert not errs,errs
 s.save(OWN/(eid+'-dry-bundle-002.json'),bundle)
 entry={'entry_id':eid,'semantic_path':str(sem_path.relative_to(ROOT)),'semantic_sha256':s.file_hash(sem_path),'objective_path':item['objective_path'],'objective_file_sha256':item['objective_file_sha256'],'objective_sha256':s.objective_hash(obj),'job_sha256':s.digest(item['job']),'mechanical_errors':errs,'records':[]}
 for a in bundle['assets']:
  entry['records'].append({'asset_id':a['id'],'type':a['type'],'content_sha256':s.common.content_hash(a),'family_id':a['content_family_id'],'han_characters':a['difficulty']['han_characters'],'field_annotation_count':len(a['field_annotations']),'target_citation_reading':obj['pronunciation']['pinyin_numbered'],'mechanical_status':a['status']['mechanical']})
 report['entries'].append(entry)
s.save(OWN/'preflight-002.json',report)
print(json.dumps({'passed':True,'entries':[(x['entry_id'],x['semantic_sha256'],len(x['records'])) for x in report['entries']]},ensure_ascii=False))
