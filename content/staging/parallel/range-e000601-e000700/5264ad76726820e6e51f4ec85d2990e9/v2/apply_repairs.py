"""Apply one stable high-reasoning repair handoff using released revision checks."""
import sys,shutil,datetime,json
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=R.parents[5]
sys.path.insert(0,str(ROOT/'content/production/starter'))
import starter as s
job=sys.argv[1];packet=s.read(R/'packets'/f'{job}.json');results=[]
s.require(packet['attempt']==1,'Only one first-pass repair attempt permitted')
for item in packet['items']:
 if len(sys.argv)>2 and item['entry_id']!=sys.argv[2]:continue
 p=ROOT/item['bundle_path'];s.require(s.file_hash(p)==item['bundle_sha256'],'Repair predecessor file changed')
 b=s.read(p);s.require(all(a['revision']==1 for a in b['assets']),'First-pass repair already consumed')
 semantic=ROOT/item['output'];new=s.revise(b,item['job'],s.read(semantic));s.require(not s.validate_bundle(new),'Repair mechanical validation failed')
 out=R/'bundles'/f'{item["entry_id"]}-r2.json';s.save(out,new);shutil.copyfile(out,R/'current'/f'{item["entry_id"]}.json')
 results.append({'entry_id':item['entry_id'],'bundle':str(out.relative_to(ROOT)),'file_sha256':s.file_hash(out),'semantic_sha256':s.file_hash(semantic),'bindings':s.bindings(new),'revision':2,'independent_recheck':'pending'})
s.save(R/'validation'/f'{job}{"-"+sys.argv[2] if len(sys.argv)>2 else ""}.json',{'valid':True,'results':results,'at':datetime.datetime.now(datetime.UTC).isoformat()})
print(json.dumps(results,ensure_ascii=False))
