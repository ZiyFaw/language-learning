import pathlib,json,hashlib,copy,datetime,sys
D=pathlib.Path(__file__).resolve().parent
C=D.parents[4]
R=pathlib.Path('/workspace/mandarin-release-v2-511/content')
sys.path.insert(0,str(R/'tools'));import production_queue as q
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
e=json.loads((D/'assignment.json').read_text());q.validate_envelope(e);q.verify_hashes(C,e['input_hashes']);i=json.loads((D/'inputs.json').read_text());p=C/i['source'];assert h(p)==i['source_sha256']
old=[json.loads(x) for x in p.read_text().splitlines() if json.loads(x)['id'] in e['allocated_asset_ids']];new=copy.deepcopy(old);assert set(x['id'] for x in old)==set(e['allocated_asset_ids'])
for a in new:
 before=next(x for x in old if x['id']==a['id'])
 for edit in [x for x in i['exact_edits'] if x['asset_id']==a['id']]:
  text=a
  for part in edit['field_path']:text=text[part]
  assert text.count(edit['surface'])==1 and ''.join(edit['pieces'])==edit['surface']
  a.setdefault('annotation_overrides',[]).append({k:edit[k] for k in ['field_path','surface','occurrence','pieces']}|{'reason':'Exact field-scoped repair prescribed by independent finding '+edit['finding']+'; no global replacement.','review_reference':i['review_report']+'#'+edit['finding']})
 a['revision']=before['revision']+1;a['lineage'].update(supersedes=a['id']+'@'+str(before['revision']),predecessor_source='content/'+i['source'],predecessor_content_sha256=q.content_hash(before),repair_job_id=e['job_id'],generator=e['model'])
 a['status'].update(mechanical='pending',model_review='pending',human_review='pending',publication='draft')
 assert {k:v for k,v in a.items() if k not in ['revision','lineage','status','annotation_overrides']}=={k:v for k,v in before.items() if k not in ['revision','lineage','status','annotation_overrides']}
assert len(i['exact_edits'])==3
out=D/'assets.jsonl';out.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in new))
assert h(p)==i['source_sha256']
(D/'handoff.json').write_text(json.dumps({'job_id':e['job_id'],'worker_identity':e['worker_identity'],'producing_method':'deterministic Python; no model inference','model_requested':None,'model_actual':None,'assets_sha256':h(out),'asset_ids':[x['id'] for x in new],'revision':2,'checks':['all input pins match','exact three field/occurrence replacements','all other semantic and derived fields unchanged before reassembly','predecessor bytes unchanged','IDs and allocation exact','lineage immediate predecessor bound'],'independent_review':'pending','human_review':'pending','completed_at':datetime.datetime.now(datetime.timezone.utc).isoformat()},ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'job':e['job_id'],'assets_sha256':h(out),'repairs':3}))
