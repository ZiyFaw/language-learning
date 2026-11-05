"""Lead's local acceptance recorder; consumes actual reviews, never creates them."""
import argparse,datetime,hashlib,json,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('author_job');p.add_argument('review_job');p.add_argument('--report',default='review.json');args=p.parse_args();co=Path(__file__).resolve().parent;b=co.parent;c=co.parents[4];repo=c.parent;v=Path('/workspace/mandarin-release-v2-506/content');sys.path.insert(0,str(v/'tools'));from validate import content_hash
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def resolve(path):
 if path.startswith('content/'):path=path[8:]
 return c/path if path.startswith('staging/') else v/path
ad=b/args.author_job;rp=b/args.review_job/args.report;report=json.load(open(rp));author=json.load(open(ad/'assignment.json'));source=ad/'assembled/assets.jsonl';rows={a['id']:a for a in map(json.loads,source.read_text().splitlines())};mech=json.load(open(ad/'assembled/mechanical.json'));assert mech['source_sha256']==h(source)
assert all(h(resolve(path))==digest for path,digest in author['input_hashes'].items());rassignment=resolve(report['assignment_path']);assert h(rassignment)==report['assignment_sha256'];rj=json.load(open(rassignment));assert report['reviewer_identity']==rj['worker_identity'] and report['reviewer_model']==rj['model'] and report['reasoning_effort']==rj['reasoning_effort'];assert all(h(resolve(path))==digest for path,digest in rj['input_hashes'].items());assert report['reviewer_identity'] not in [author['worker_identity'],b.name+'/lead']
ledger=co/'local-acceptances.jsonl';prior=[json.loads(x) for x in ledger.read_text().splitlines()] if ledger.exists() else [];seen={(x['asset_id'],x['revision'],x['content_sha256']) for x in prior};accepted=[]
for d in report['assets']:
 if d['decision']!='accepted_draft':continue
 assert d.get('reviewer_identity',report['reviewer_identity'])==report['reviewer_identity']
 a=rows[d['asset_id']];digest=content_hash(a);assert d.get('revision',d.get('input_revision'))==a['revision'] and d.get('input_content_sha256',d.get('content_sha256'))==digest
 assert not any(f.get('severity') in ['blocking','major','error','critical'] for f in d.get('findings',[]));assert any(x['asset_id']==a['id'] and x['content_sha256']==digest and x['passed'] is True and not x['issues'] for x in mech['records'])
 if a['type'] in ['listening','reading']:
  assert report['phase_A_unchanged'] is True
  for field in ['phase_A','keys_B','phase_B_assignment']:assert h(resolve(report[field+'_path']))==report[field+'_sha256']
 key=(a['id'],a['revision'],digest)
 if key in seen:continue
 accepted.append({'asset_id':a['id'],'revision':a['revision'],'content_sha256':digest,'state':'accepted_draft','source':'content/'+str(source.relative_to(c)),'source_sha256':h(source),'review_path':'content/'+str(rp.relative_to(c)),'review_sha256':h(rp),'reviewer_identity':report['reviewer_identity'],'author_assignment':'content/'+str((ad/'assignment.json').relative_to(c)),'author_assignment_sha256':h(ad/'assignment.json'),'accepted_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'human_approved':False,'publication':False,'canonical_coverage':0})
with ledger.open('a') as f:
 for a in accepted:f.write(json.dumps(a,ensure_ascii=False)+'\n')
with (co/'ledger.jsonl').open('a') as f:f.write(json.dumps({'event':'accept_exact_revisions','timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),'state':'accepted_draft','review_job':args.review_job,'review_sha256':h(rp),'asset_ids':[x['asset_id'] for x in accepted],'human_approved':False})+'\n')
print('Accepted exact current reviewed revisions:',[x['asset_id'] for x in accepted])
