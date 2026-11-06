from pathlib import Path
import sys,json,hashlib,datetime
R=Path('/workspace/mandarin-starter-v2-d9ee1b41');sys.path.insert(0,str(R/'content/production/starter'));import starter
B=R/'content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80/v2';O=B/'authors/AUTH-640-641-v2';P=json.loads((B/'packets/AUTH-640-641-v2.json').read_bytes());iteration=sys.argv[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
results=[]
for item in P['items']:
 eid=item['entry_id'];f=O/(eid+'-semantic-'+iteration+'.json');s=json.loads(f.read_bytes());obj=json.loads((R/item['objective_path']).read_bytes());result={'entry_id':eid,'source_path':str(f.relative_to(R)),'source_sha256':sha(f),'objective_path':item['objective_path'],'objective_file_sha256':sha(R/item['objective_path']),'job_sha256':starter.digest(item['job'])}
 try:
  assert obj==item['objective'];assert result['objective_file_sha256']==item['objective_file_sha256']
  b=starter.assemble(obj,item['job'],s);errors=starter.validate_bundle(b)
  result.update({'passed':not errors,'errors':errors,'asset_count':len(b['assets']),'han_characters':next(a['difficulty']['han_characters'] for a in b['assets'] if a['type']=='reading'),'assets':[{'id':a['id'],'type':a['type'],'revision':a['revision'],'family_id':a['content_family_id'],'content_sha256':starter.common.content_hash(a),'field_annotations':len(a['field_annotations'])} for a in b['assets']]})
 except Exception as e:result.update({'passed':False,'errors':[str(e)]})
 results.append(result)
report={'worker_identity':P['worker_identity'],'iteration':iteration,'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00','Z'),'method':'Read frozen objective and semantic JSON from saved source bytes, assemble in memory, validate resulting five assets; no persisted final bundles or approval.','results':results}
starter.save(O/('preflight-'+iteration+'.json'),report)
print(json.dumps(report,ensure_ascii=False,indent=2))
