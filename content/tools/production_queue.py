#!/usr/bin/env python3
"""Small local queue. All writes are serialized through an advisory flock."""
import argparse
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import sys

ID_FIELDS = ('entry_ids', 'sense_ids', 'pattern_ids', 'pronunciation_ids', 'allocated_asset_ids')
TEXT_FIELDS = ('job_id','batch_id','role','model','reasoning_effort','dataset_version','source_manifest_version','schema_version','prompt_version','validator_version','lexical_packet','allowed_vocabulary_reference','scaffold_rules','handoff_path','task')
LIST_FIELDS = ID_FIELDS + ('evidence_excerpts','grammar_prerequisites','development_examples','owned_paths','validation_commands','explicit_exclusions')
HEX = re.compile(r'^[0-9a-f]{64}$')
TRANSITIONS = {
    'lexical_pending': {'lexical_review','blocked','quarantined'},
    'lexical_review': {'frozen','repair','blocked','quarantined'},
    'frozen': {'authoring','blocked','quarantined'},
    'authoring': {'mechanical_validation','blocked','quarantined'},
    'mechanical_validation': {'independent_review','repair','blocked','quarantined'},
    'independent_review': {'accepted_draft','repair','blocked','quarantined'},
    'repair': {'lexical_review','mechanical_validation','blocked','quarantined'},
    'accepted_draft': {'integrated','repair','blocked','quarantined'},
    'blocked': {'lexical_pending','lexical_review','authoring','mechanical_validation','independent_review','repair','quarantined'},
    'quarantined': {'repair','blocked'},
    # Legacy aliases for previously staged callers.
    'review_pending': {'authoring','ready','blocked'},
    'ready': {'integrated','authoring','blocked'},
}
TRANSITIONS['authoring'].add('review_pending')

def fail(message):
    raise ValueError(message)

def safe_path(root, value):
    if not isinstance(value, str) or not value or Path(value).is_absolute() or '..' in Path(value).parts:
        fail('unsafe path: ' + repr(value))
    path = (root / value).resolve()
    if not path.is_relative_to(root.resolve()):
        fail('path escapes root: ' + value)
    return path

def validate_envelope(e):
    if not isinstance(e, dict): fail('envelope must be an object')
    for k in TEXT_FIELDS:
        if not isinstance(e.get(k), str) or not e[k].strip(): fail('missing or invalid ' + k)
    for k in LIST_FIELDS:
        if not isinstance(e.get(k), list): fail('missing or invalid ' + k)
    for k in ID_FIELDS + ('owned_paths','validation_commands','explicit_exclusions'):
        if any(not isinstance(x,str) or not x for x in e[k]) or len(e[k]) != len(set(e[k])): fail('invalid or duplicate ' + k)
    if not e['owned_paths']: fail('owned_paths must not be empty')
    for p in e['owned_paths'] + [e['lexical_packet'],e['handoff_path']]: safe_path(Path('.'),p)
    if not isinstance(e.get('required_outputs'),dict) or not e['required_outputs']: fail('invalid required_outputs')
    if not isinstance(e.get('unresolved_issue_format'),dict) or not {'id','severity','affected_ids','evidence','next_action'} <= e['unresolved_issue_format'].keys(): fail('invalid unresolved_issue_format')
    hashes = e.get('input_hashes')
    if not isinstance(hashes,dict) or not hashes: fail('input_hashes required')
    for p,h in hashes.items():
        safe_path(Path('.'),p)
        if not isinstance(h,str) or not HEX.fullmatch(h): fail('invalid hash: ' + p)
    if e['lexical_packet'] not in hashes: fail('packet is not pinned')
    if not HEX.fullmatch(e['validator_version']): fail('invalid validator version')
    if 'tools/validate.py' in hashes and hashes['tools/validate.py'] != e['validator_version']: fail('validator hash mismatch')
    return e

def verify_hashes(root, hashes):
    if not isinstance(hashes,dict) or not hashes: fail('nonempty hashes required')
    for name, expected in sorted(hashes.items()):
        if not isinstance(expected,str) or not HEX.fullmatch(expected): fail('invalid hash: ' + name)
        p = safe_path(root,name)
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != expected: fail('stale or missing file: ' + name)

def reserved_fields(job):
    # Review jobs reference IDs; they do not reserve the material they inspect.
    explicit=job.get('reserved_id_fields')
    if explicit is not None:
        if not isinstance(explicit,list) or any(x not in ID_FIELDS for x in explicit): fail('invalid reserved_id_fields')
        return set(explicit)
    role=job['role'].lower()
    if 'review' in role: return set()
    if role == 'lexical_research': return set(ID_FIELDS)
    return {'allocated_asset_ids'}

def check_overlap(jobs):
    jobs = list(jobs)
    for i, a in enumerate(jobs):
        validate_envelope(a)
        for b in jobs[:i]:
            if a['job_id'] == b['job_id']: fail('duplicate job ID')
            for k in reserved_fields(a) & reserved_fields(b):
                if set(a[k]) & set(b[k]): fail('overlapping ' + k)
            for x in a['owned_paths']:
                for y in b['owned_paths']:
                    px, py = safe_path(Path('.'),x), safe_path(Path('.'),y)
                    if px == py or px in py.parents or py in px.parents: fail('overlapping paths')

def content_hash(asset):
    data = {k:v for k,v in asset.items() if k not in ('status','review_refs')}
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def blind(assets):
    if not isinstance(assets,list) or not 1 <= len(assets) <= 6: fail('blind batch must contain 1–6 assets')
    result=[]
    for a in assets:
        if not isinstance(a,dict) or a.get('type') not in ('reading','listening') or not isinstance(a.get('id'),str) or type(a.get('revision')) is not int or a['revision'] < 1: fail('invalid receptive asset')
        payload=a.get('payload',{})
        questions=payload.get('questions') if isinstance(payload,dict) else None
        if not isinstance(questions,list) or len(questions)!=3: fail('expected three questions')
        # Allowlist only learner-facing fields; never copy arbitrary source metadata.
        qs=[]
        for q in questions:
            if not isinstance(q,dict) or not isinstance(q.get('id'),str) or not isinstance(q.get('prompt'),dict) or not isinstance(q.get('options'),list): fail('invalid question')
            def bilingual(v):
                if not isinstance(v,dict) or any(not isinstance(v.get(k),str) for k in ('en','zh')): fail('invalid bilingual text')
                return {k:v[k] for k in ('en','zh')}
            opts=[]
            for o in q['options']:
                if not isinstance(o,dict) or o.get('id') not in ('A','B','C'): fail('invalid option')
                opts.append({'id':o['id'],'text':bilingual(o.get('text'))})
            if sorted(o['id'] for o in opts)!=['A','B','C']: fail('expected options A, B, C')
            qs.append({'id':q['id'],'prompt':bilingual(q['prompt']),'options':opts})
        if not isinstance(a.get('text'),str): fail('missing passage')
        result.append({'asset_id':a['id'],'input_revision':a['revision'],'input_content_sha256':content_hash(a),'type':a['type'],'text':a['text'],'instructions':bilingual(a.get('instructions')),'scenario':bilingual(payload.get('scenario')),'questions':qs})
        if a['type'] == 'listening':
            result[-1]['speakers'] = [{k:s[k] for k in ('id','role')} for s in payload.get('speakers',[])]
            result[-1]['turns'] = [{k:t[k] for k in ('speaker','text')} for t in payload.get('turns',[])]
    if len({r['asset_id'] for r in result}) != len(result): fail('duplicate asset ID')
    return {'phase':'blind_solve','assets':result}

def now(): return dt.datetime.now(dt.timezone.utc)
def parse_time(s):
    try: t=dt.datetime.fromisoformat(s)
    except (TypeError,ValueError): fail('invalid timestamp')
    if t.tzinfo is None: fail('timestamp must have timezone')
    return t

def load_ledger(path):
    jobs={}
    if not path.exists(): return jobs
    for n,line in enumerate(path.read_text(encoding='utf8').splitlines(),1):
        if not line.strip(): continue
        row=json.loads(line)
        if row.get('event_version') == 1:
            jid=row['job_id']
            if jid not in jobs: fail('event before seed at line ' + str(n))
            jobs[jid].update(row['changes'])
        else:
            validate_envelope(row)
            if row['job_id'] in jobs: fail('duplicate ledger seed')
            jobs[row['job_id']]=row
    return jobs

def verify_status(root, job, kind, status, hashes):
    if not isinstance(status,dict) or status.get('decision') != 'passed': fail('all independent statuses required')
    path=safe_path(root,status.get('reference'))
    try: record=json.loads(path.read_text(encoding='utf8'))
    except (OSError,ValueError): fail('missing or invalid status record')
    if (record.get('job_id') != job['job_id'] or record.get('kind') != kind or
        record.get('decision') != 'passed' or record.get('input_hashes') != job['input_hashes'] or
        record.get('output_hashes') != hashes): fail('status record does not bind current hashes')
    if kind != 'mechanical' and ((kind != 'adjudication' and record.get('independent') is not True) or record.get('nonblocking') is not True or not record.get('reviewer_identity')):
        fail('independent nonblocking review required')
    if not record.get('evidence'): fail('status evidence required')

def verify_asset_acceptance(root, job, statuses, hashes):
    # Allocated assets identify authoring jobs; lexical and tooling jobs have no assets.
    if not job['allocated_asset_ids']:
        return
    asset_files=[name for name in hashes if Path(name).name == 'assets.jsonl']
    if not asset_files: fail('authoring output must include assets.jsonl')
    assets=[]
    for name in asset_files:
        with safe_path(root,name).open(encoding='utf8') as stream:
            assets.extend(json.loads(line) for line in stream if line.strip())
    if not assets: fail('authoring assets are empty')
    ids=[a.get('id') for a in assets if isinstance(a,dict)]
    if len(ids)!=len(assets) or len(ids)!=len(set(ids)) or set(ids)!=set(job['allocated_asset_ids']): fail('missing, unallocated or duplicate asset')
    model_status=statuses.get('model_review',{})
    record=json.loads(safe_path(root,model_status.get('reference')).read_text(encoding='utf8'))
    ref=record.get('asset_review_records')
    if not isinstance(ref,str) or not ref.startswith('production/reviews/') or not ref.endswith('.jsonl') or ref == 'production/reviews/model.jsonl': fail('independent asset acceptance ledger required')
    with safe_path(root,ref).open(encoding='utf8') as stream:
        reviews=[json.loads(line) for line in stream if line.strip()]
    for asset in assets:
        status=asset.get('status',{})
        if not isinstance(status,dict) or status.get('mechanical')!='passed' or status.get('publication') in ('quarantined','withdrawn'): fail('asset is not mechanically passed or is quarantined')
        if type(asset.get('revision')) is not int or asset['revision'] < 1: fail('invalid asset revision')
        if not any(r.get('asset_id')==asset['id'] and r.get('revision')==asset['revision'] and r.get('content_sha256')==content_hash(asset) and r.get('review_type')=='independent_model_review' and r.get('decision')=='accepted_draft' and r.get('independent') is True and r.get('reviewer_identity') and r.get('reviewed_at') and r.get('review_report') for r in reviews if isinstance(r,dict)):
            fail('missing independent accepted_draft asset review: '+asset['id'])

def mutate(root, ledger, jid, action, actor, owner=None, seconds=None, target=None, kind=None, decision=None, reference=None, output_hashes=None):
    if actor != 'root': fail('only root may mutate queue')
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with open(str(ledger)+'.lock','a+',encoding='utf8') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        jobs=load_ledger(ledger)
        if jid not in jobs: fail('unknown job')
        job=jobs[jid]; check_overlap(jobs.values())
        clock=now(); stamp=clock.isoformat(); lease=job.get('lease') or {}
        expiry=lease.get('expires_at')
        active=bool(lease.get('owner')) and (expiry is None or parse_time(expiry)>clock)
        changes={}
        if action=='claim':
            if not owner or not isinstance(seconds,int) or seconds<=0 or seconds>86400: fail('owner and duration 1–86400 required')
            if active: fail('lease collision')
            changes['lease']={'owner':owner,'status':'claimed','acquired_at':stamp,'expires_at':(clock+dt.timedelta(seconds=seconds)).isoformat()}
        elif action=='recover':
            if not lease.get('owner') or expiry is None or active: fail('no expired lease')
            changes['lease']=None
        elif action=='release':
            if not owner or not active or lease.get('owner')!=owner: fail('active lease owner required')
            changes['lease']=None
        elif action in ('transition','status'):
            if not owner or not active or lease.get('owner')!=owner: fail('active lease owner required')
            if action=='status':
                if kind not in ('mechanical','model_review','human_review','lexical_review','adjudication') or decision not in ('passed','failed','pending') or not reference: fail('explicit status and reference required')
                statuses=dict(job.get('queue_statuses',{})); statuses[kind]={'decision':decision,'reference':reference}; changes['queue_statuses']=statuses
            else:
                if target not in TRANSITIONS.get(job.get('state'),set()): fail('invalid transition')
                if target in ('frozen','accepted_draft','ready','integrated'):
                    statuses=job.get('queue_statuses',{})
                    verify_hashes(root,job['input_hashes'])
                    hashes=output_hashes or job.get('output_hashes')
                    verify_hashes(root,hashes)
                    if target == 'frozen':
                        kind = 'lexical_review' if statuses.get('lexical_review',{}).get('decision') == 'passed' else 'adjudication'
                        verify_status(root,job,kind,statuses.get(kind),hashes)
                    else:
                        for k in ('mechanical','model_review'): verify_status(root,job,k,statuses.get(k),hashes)
                        verify_asset_acceptance(root,job,statuses,hashes)
                    changes['output_hashes']=hashes
                changes['state']=target
        else: fail('unknown action')
        event={'event_version':1,'job_id':jid,'action':action,'actor':actor,'at':stamp,'changes':changes}
        created = not ledger.exists()
        with open(ledger,'a',encoding='utf8') as stream:
            stream.write(json.dumps(event,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'); stream.flush(); os.fsync(stream.fileno())
        if created:
            directory_fd = os.open(ledger.parent, os.O_RDONLY)
            try: os.fsync(directory_fd)
            finally: os.close(directory_fd)
        return event

def main():
    p=argparse.ArgumentParser(); p.add_argument('--root',type=Path,default=Path('.')); p.add_argument('--ledger',type=Path,default=Path('production/ledger.jsonl'))
    sub=p.add_subparsers(dest='command',required=True)
    v=sub.add_parser('validate'); v.add_argument('envelopes',nargs='+'); v.add_argument('--verify-inputs',action='store_true')
    b=sub.add_parser('blind'); b.add_argument('assets',type=Path); b.add_argument('--phase',choices=('solve','review'),default='solve'); b.add_argument('--responses',type=Path)
    m=sub.add_parser('mutate'); m.add_argument('job_id'); m.add_argument('action',choices=('claim','release','recover','transition','status')); m.add_argument('--actor',required=True); m.add_argument('--owner'); m.add_argument('--seconds',type=int); m.add_argument('--target'); m.add_argument('--kind'); m.add_argument('--decision'); m.add_argument('--reference'); m.add_argument('--output-hashes',type=Path)
    args=p.parse_args(); root=args.root.resolve()
    if args.command=='validate':
        jobs=[json.loads(Path(x).read_text(encoding='utf8')) for x in args.envelopes]; check_overlap(jobs)
        if args.verify_inputs:
            for job in jobs: verify_hashes(root,job['input_hashes'])
        result={'valid':len(jobs)}
    elif args.command=='blind':
        result=blind(json.loads(args.assets.read_text(encoding='utf8')))
        if args.phase=='review':
            if not args.responses: fail('independent responses required for review phase')
            responses=json.loads(args.responses.read_text(encoding='utf8'))
            if not isinstance(responses,list) or not responses: fail('responses must be a nonempty list')
            result={'phase':'review','blind_packet':result,'independent_responses':responses,'instruction':'Compare independently supplied responses against the original source separately; record findings and evidence. No decision is implied.'}
    else:
        hashes=json.loads(args.output_hashes.read_text(encoding='utf8')) if args.output_hashes else None
        ledger=args.ledger if args.ledger.is_absolute() else root / args.ledger
        result=mutate(root,ledger,args.job_id,args.action,args.actor,args.owner,args.seconds,args.target,args.kind,args.decision,args.reference,hashes)
    print(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2))

if __name__=='__main__':
    try: main()
    except (ValueError,OSError,KeyError,json.JSONDecodeError) as exc:
        print(str(exc),file=sys.stderr); sys.exit(1)
