from pathlib import Path
import sys,json,hashlib,datetime
r=Path('/workspace/mandarin-starter-v2-d9ee1b41');sys.path.insert(0,str(r/'content/production/starter'));import starter
b=r/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2';p=json.loads((b/'packets/AUTH-636-637-v2.json').read_bytes());o=b/'authors/AUTH-636-637-v2'
results=[]
for entry in p['items']:
 path=o/(entry['entry_id']+'-semantic-002.json');raw=path.read_bytes();objraw=(r/entry['objective_path']).read_bytes();obj=json.loads(objraw);s=json.loads(raw)
 row={'entry_id':entry['entry_id'],'source_path':str(path.relative_to(r)),'source_sha256':hashlib.sha256(raw).hexdigest(),'objective_path':entry['objective_path'],'objective_file_sha256':hashlib.sha256(objraw).hexdigest(),'objective_hash':starter.objective_hash(obj),'job_hash':starter.digest(entry['job'])}
 try:
  assert row['objective_file_sha256']==entry['objective_file_sha256']
  bundle=starter.assemble(obj,entry['job'],s);row.update(result='passed',validation_errors=starter.validate_bundle(bundle),han_count=bundle['assets'][0]['difficulty']['han_characters'],asset_bindings=[{'asset_id':a['id'],'revision':a['revision'],'content_sha256':starter.common.content_hash(a),'family_id':a['content_family_id'],'field_annotation_count':len(a['field_annotations'])} for a in bundle['assets']])
 except Exception as exc:row.update(result='failed',error=str(exc))
 results.append(row)
report={'identity':'AUTH-636-637-v2','recorded_at':datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00','Z'),'validation_basis':'Exact saved UTF-8 source bytes, frozen objective bytes and packet job. Dry in-memory assembly only.','results':results}
starter.save(o/'preflight-002.json',report)
print(json.dumps(report,ensure_ascii=False,indent=2))
