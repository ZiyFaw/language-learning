"""Lead-only deterministic job/lease bookkeeping."""
import argparse,json,datetime,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=R.parents[5]
def main():
 p=argparse.ArgumentParser();p.add_argument('action',choices=['start','finish','phase']);p.add_argument('job');p.add_argument('--worker');p.add_argument('--role');p.add_argument('--effort',default='high');p.add_argument('--packet');p.add_argument('--handoff');p.add_argument('--entries');p.add_argument('--state');a=p.parse_args()
 file=R/'ledger.json';x=json.loads(file.read_text());now=datetime.datetime.now(datetime.UTC).isoformat();jobs=[j for j in x['jobs'] if j['job_id']==a.job]
 if a.action=='start':
  if jobs:raise ValueError('Job already exists')
  j={'job_id':a.job,'worker':a.worker,'role':a.role,'requested_model':'gpt-6.1-sol','actual_model':None,'reasoning_effort':a.effort,'state':a.state or a.role,'lease':'active','attempt':1,'repairs':1 if a.role=='semantic_repair' else 0,'started_at':now};x['jobs'].append(j)
  if a.packet:
   q=ROOT/a.packet;j.update(packet=a.packet,packet_sha256=hashlib.sha256(q.read_bytes()).hexdigest())
 else:
  if len(jobs)!=1:raise ValueError('Unknown or duplicated job')
  j=jobs[0]
  if a.action=='finish':
   j.update(state=a.state or 'handoff_complete',lease='released',ended_at=now)
   if a.handoff:
    q=ROOT/a.handoff;j.update(handoff=a.handoff,handoff_sha256=hashlib.sha256(q.read_bytes()).hexdigest())
  else:j['state']=a.state
 j.setdefault('phase_records',[]).append({'action':a.action,'state':j['state'],'at':now})
 if a.entries:
  first,last=map(int,a.entries.split('-'))
  for n in range(first,last+1):x['entries'][f'e{n:06}']=a.state or a.role
 file.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');print(json.dumps(j,ensure_ascii=False))
if __name__=='__main__':main()
