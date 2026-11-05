"""Range-owned immutable checkpoint assembler. Consumes actual review and validator records.
No shared data or standards are modified; authored sources are never rebuilt.
"""
import argparse,copy,datetime,hashlib,json,shutil,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('checkpoint');p.add_argument('config');args=p.parse_args()
co=Path(__file__).resolve().parent;b=co.parent;c=co.parents[4];repo=c.parent;v=Path('/workspace/mandarin-release-v2-506');ov=Path('/workspace/mandarin-overlay-v2-506');sys.path.insert(0,str(v/'content/tools'));from validate import content_hash;from validate_sequences import check
cfg=json.loads(Path(args.config).read_text());d=b/('V2-DELIVERY-'+args.checkpoint+'-5dbb0394');pkg=b/('package-v2-'+args.checkpoint);d.mkdir();pkg.mkdir();(pkg/'files').mkdir()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):
 with p.open('x') as f:f.write(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def rows(p):return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
def path(p):return p.relative_to(repo).as_posix()
def embedded(s):return s if s.startswith('content/') else 'content/'+s
def jsonl(p,rs):
 with p.open('x') as f:
  for r in rs:f.write(json.dumps(r,ensure_ascii=False)+'\n')
versions={};sources={};producer={};current={};frozen_jobs=set();history=set()
for job in cfg['asset_jobs']:
 source=b/job/'assembled/assets.jsonl';assignment=b/job/'assignment.json';env=json.loads(assignment.read_text());mech=json.loads((source.parent/'mechanical.json').read_text());assert mech['source_sha256']==h(source)
 for a in rows(source):
  key=(a['id'],a['revision']);assert key not in versions or content_hash(versions[key])==content_hash(a)
  versions[key]=a;sources[key]=source;producer[key]=assignment
  assert a['id'] in env['allocated_asset_ids']
  if a['revision']==1:frozen_jobs.add(path(assignment))
  if a['id'] not in current or current[a['id']]['revision']<a['revision']:current[a['id']]=a
for a in current.values():
 for rev in range(1,a['revision']):history.add(path(sources[(a['id'],rev)]))
reports=[b/r for r in cfg['reviews']];reviewed=set();accepted=set()
for rp in reports:
 r=json.loads(rp.read_text());assert r.get('reviewer_identity') and r.get('reviewer_model')
 for item in r.get('assets',[]):
  a=current.get(item['asset_id']);rev=item.get('revision',item.get('input_revision'));digest=item.get('content_sha256',item.get('input_content_sha256'))
  if not a or rev!=a['revision'] or digest!=content_hash(a):continue
  assert r['reviewer_identity'] not in [json.loads(producer[(a['id'],n)].read_text())['worker_identity'] for n in range(1,rev+1)]
  reviewed.add(a['id'])
  if item['decision']=='accepted_draft':
   assert not any(x.get('severity') in ['blocking','major'] for x in item.get('findings',[]));accepted.add(a['id'])
assets=[]
for aid,a in sorted(current.items()):
 a=copy.deepcopy(a);a['status']['mechanical']='passed';a['status']['model_review']='passed' if aid in accepted else 'pending';a['status']['human_review']='pending';a['status']['publication']='draft';assets.append(a)
assetfile=d/'assets.jsonl';jsonl(assetfile,assets);family=d/'family-links.json';dump(family,{'edges':[]})
lexjobs=[b/x for x in cfg['lexical_jobs']];lex={}
for table in ['lexicon','senses','patterns','pronunciations']:
 rs=[r for j in lexjobs for r in rows(j/(table+'.jsonl'))];assert len({r['id'] for r in rs})==len(rs);lex[table]=d/(table+'.jsonl');jsonl(lex[table],sorted(rs,key=lambda r:r['id']))
# Full fresh mechanical invocation binds this exact combined current-source file.
ovasset=ov/assetfile.relative_to(repo);ovasset.parent.mkdir(parents=True,exist_ok=False);shutil.copy2(assetfile,ovasset)
cmd=[sys.executable,str(v/'content/tools/batch_check.py'),'--root',str(ov/'content'),'--batch',str(ovasset)]
result=subprocess.run(cmd,capture_output=True,text=True);raw=d/'mechanical-raw.json';raw.write_text(result.stdout);(d/'mechanical-stderr.txt').write_text(result.stderr);assert result.returncode==0,result.stderr
mr=json.loads(result.stdout);assert mr['validator']['mechanical_checks_passed'] and not mr['validator']['issues'] and not mr['field_issues'] and not mr['contextual_findings'];assert mr['batch_files'][str(ovasset)]==h(assetfile)
mechanical=d/'mechanical.json';dump(mechanical,{'validator_sha256':mr['validator_sha256'],'command':' '.join(cmd),'source':path(assetfile),'source_sha256':h(assetfile),'records':[{'asset_id':a['id'],'revision':a['revision'],'content_sha256':a['content_sha256'],'passed':True,'issues':[]} for a in mr['assets']]})
# These diagnose accepted local drafts only, with empty learner-history assumption.
selected=[a for a in assets if a['id'] in accepted];sense_rows=rows(lex['senses'])
for flag,label in [(True,'initial-primary'),(False,'full-reserve')]:dump(d/('families-'+label+'.json'),check(sense_rows,selected,{'edges':[]},[],primary_only=flag))
base=json.loads((b/'package-v2-migration/delivery.json').read_text());m={k:copy.deepcopy(base[k]) for k in ['version','assignment_id','author_identity','ownership','dependencies']};m.update(status='incomplete',files=[],lexical_deltas={k:path(p) for k,p in lex.items()},assets=path(assetfile),annotations=[],family_links=path(family),reviews=[path(p) for p in reports],lineage=sorted(history),mechanical_checks=[path(mechanical)],frozen_author_assignments=sorted(frozen_jobs),canonical_coverage=0,asset_provenance=[],lexical_provenance=[],quantities=[],blocked=cfg['blocked'],remaining=cfg['remaining'],restart=cfg['restart'],sense_inventory=cfg['sense_inventory'],family_readiness={'initial_primary':{'structurally_ready':False,'ready':False},'full_reserve':{'structurally_ready':False,'ready':False}})
for a in assets:
 for rev in range(1,a['revision']+1):
  key=(a['id'],rev);s=sources[key];ap=producer[key];m['asset_provenance'].append({'asset_id':a['id'],'revision':rev,'content_sha256':content_hash(versions[key]),'assignment_path':path(ap),'assignment_sha256':h(ap),'source_path':path(s),'source_sha256':h(s)})
for item in cfg['lexical_reviews']:
 rp=b/item['review'];ap=b/item['assignment'];m['lexical_provenance'].append({'review_path':path(rp),'assignment_path':path(ap),'assignment_sha256':h(ap)})
for inv in m['sense_inventory']:
 for sid in inv['taught_sense_ids']:
  for typ,num in [('listening',3),('reading',3),('speaking',3),('writing',3),('introduction',1)]:
   ids={a['id'] for a in assets if a['sense_id']==sid and a['type']==typ};m['quantities'].append({'entry_id':inv['entry_id'],'sense_id':sid,'type':typ,'required':num,'authored':len(ids),'mechanically_valid':len(ids),'model_reviewed':len(ids&reviewed),'accepted_draft':len(ids&accepted),'remaining':max(0,num-len(ids&accepted))})
m['progress']={'required':sum(x['required'] for x in m['quantities']),'authored':len(assets),'mechanically_valid':len(assets),'model_reviewed':len(reviewed),'accepted_draft':len(accepted),'initial_primary_ready':False,'full_reserve_ready':False}
dump(d/'checkpoint.json',{'created_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'release_commit':m['ownership']['release_commit'],'progress':m['progress'],'human_approved':0,'canonical_coverage':0,'out_of_scope_changes':[],'configuration':cfg,'actual_family_inspection':cfg['family_inspection'],'model_usage':None,'monetary_cost':None})
# Owned payload closure, preserving every original path. Historical envelopes stay historical.
kind={};pending=[];seen=set()
def add(name,typ='evidence',digest=None):
 name=embedded(name);src=repo/name if name.startswith(path(b)+'/') else v/name
 if digest:assert h(src)==digest,('pin mismatch',name)
 if not name.startswith(path(b)+'/'):
  assert name not in m['dependencies'] or m['dependencies'][name]==h(src);m['dependencies'][name]=h(src);return
 assert src.is_file(),name
 if name in kind:assert kind[name]==typ or typ=='evidence' or kind[name]=='evidence'
 if name not in kind:pending.append(name)
 if name not in kind or typ!='evidence':kind[name]=typ
for table,pth in lex.items():add(path(pth),'lexical')
add(path(assetfile),'asset');add(path(family),'family');add(path(mechanical),'mechanical');add(path(raw));add(path(d/'mechanical-stderr.txt'));add(path(d/'checkpoint.json'))
for label in ['initial-primary','full-reserve']:add(path(d/('families-'+label+'.json')))
for name in m['lineage']:add(name,'lineage')
for name in m['reviews']:add(name,'review')
for name in cfg.get('extra_evidence',[]):add(path(b/name))
for item in m['asset_provenance']:
 add(item['assignment_path'],digest=item['assignment_sha256']);add(item['source_path'],digest=item['source_sha256'])
 # Actual author raw files, handoff and assembly provenance are retained as evidence.
 ad=(repo/item['assignment_path']).parent
 for file in ['assets.jsonl','handoff.json','assembled/assembly-provenance.json','assembled/mechanical.json','assembled/mechanical-raw.json']:
  if (ad/file).is_file():add(path(ad/file))
for item in m['lexical_provenance']:add(item['review_path']);add(item['assignment_path'],digest=item['assignment_sha256'])
for inv in m['sense_inventory']:
 for x in inv['source_evidence']+inv['review_evidence']:add(x['path'],digest=x['sha256'])
# Process only current v2 records recursively. Old byte-pinned envelopes are evidence,
# and their historical shared dependencies remain in the preserved migration package.
def references(x, origin):
 def addref(name, digest):
  if name.startswith("/"):return
  candidate=embedded(name)
  if (repo/candidate).is_file() or (v/candidate).is_file():add(name,digest=digest)
  elif (origin.parent/name).is_file():add(path(origin.parent/name),digest=digest)
  else:raise FileNotFoundError((str(origin),name))
 if isinstance(x,dict):
  for key in ['input_hashes','source_hashes','author_jobs','reviewed_output_hashes']:
   if isinstance(x.get(key),dict):
    for k,sha in x[key].items():
     if isinstance(k,str) and isinstance(sha,str) and len(sha)==64:addref(k,sha)
  if isinstance(x.get('path'),str) and isinstance(x.get('sha256'),str) and len(x['sha256'])==64 and not x['path'].startswith('/'):
   if (x['path'], x['sha256'], origin.parent.name, origin.name) == ('content/data/lexicon.jsonl', '213622539856810f1d02e98664221cc1bf2d061287e366fb37167f948f489e8f', 'V2-REVIEW-507-000406-SPEAK-INTRO-5dbb0394', 'review.json'):
    # Exact reviewed physical-overlay lookup: package its verified reconstruction,
    # preserving original report bytes and the immutable base dependency.
    recipe=co/'overlay-lexicon-reconstruction-001.json'; rr=json.loads(recipe.read_text())
    assert rr['result_sha256']==x['sha256'] and h(ov/x['path'])==x['sha256']
    delta_lines={row['id']:(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode() for job in cfg['lexical_jobs'] for row in rows(b/job/'lexicon.jsonl')}
    reconstructed=b''.join(delta_lines.get(json.loads(line)['id'],line) for line in (v/x['path']).read_bytes().splitlines(keepends=True))
    assert hashlib.sha256(reconstructed).hexdigest()==x['sha256']
    add(path(recipe))
   elif (repo/embedded(x['path'])).is_file() or (v/embedded(x['path'])).is_file():add(x['path'],digest=x['sha256'])
  for key,value in x.items():
   if key.endswith('_path') and isinstance(value,str) and not value.startswith('/'):
    digest=x.get(key[:-5]+'_sha256')
    if isinstance(digest,str) and len(digest)==64 and ((repo/embedded(value)).is_file() or (v/embedded(value)).is_file()):add(value,digest=digest)
   if key=='review_report' and isinstance(value,str):addref(value,x.get('review_sha256'))
   if key not in ['input_hashes','source_hashes','author_jobs','reviewed_output_hashes']:references(value,origin)
 elif isinstance(x,list):
  for value in x:references(value,origin)
while pending:
 name=pending.pop()
 if name in seen:continue
 seen.add(name);src=repo/name;relative=src.relative_to(b).as_posix()
 if src.suffix=='.json' and (relative.startswith('V2-') or relative.startswith('frozen/V2-')):
  references(json.loads(src.read_text()),src)
for name,typ in sorted(kind.items()):
 src=repo/name;dst=pkg/'files'/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);m['files'].append({'path':name,'sha256':h(src),'kind':typ})
dump(pkg/'delivery.json',m)
print(json.dumps({'package':str(pkg),'delivery_sha256':h(pkg/'delivery.json'),'progress':m['progress'],'files':len(m['files']),'dependencies':len(m['dependencies'])},indent=2))
