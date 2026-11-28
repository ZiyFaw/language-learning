#!/usr/bin/env python3
"""Coordinator-only candidate commit and CAS push. Never merges or publishes lessons."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import claims


def git(root,*args):
    p=subprocess.run(['git','-C',str(root),*args],text=True,capture_output=True)
    if p.returncode:raise ValueError(p.stderr.strip() or p.stdout.strip())
    return p.stdout.strip()


def remote_head(repo,remote,branch):
    rows=git(repo,'ls-remote','--refs',remote,'refs/heads/'+branch).splitlines()
    if len(rows)!=1:raise ValueError('integration branch missing or ambiguous')
    return rows[0].split()[0]


def lock_owned(repo,remote,release_id,run_id,token):
    sha,ledger=claims.read_snapshot(repo,remote)
    lock=ledger['integration_lock']
    import hmac
    if not lock or lock['status']!='active' or lock['release_id']!=release_id or lock['run_id']!=run_id or not hmac.compare_digest(lock['token_sha256'],claims.token_hash(token)):
        raise ValueError('coordinator does not hold remote integration lock')
    return sha


def materialized_paths(candidate):
    path=Path(candidate)/'content/materialization.json'
    return {'content/'+x['path'] for x in json.loads(path.read_text())} if path.exists() else set()


def commit_candidate(candidate,source,expected_head,message):
    """Attach overlay to exact current parent, allow only content changes, commit."""
    candidate,source=Path(candidate).resolve(),Path(source).resolve()
    if (candidate/'.git').exists():raise ValueError('candidate already has Git metadata; inspect, do not overwrite')
    git(candidate,'init','--quiet')
    git(candidate,'fetch','--no-tags',str(source),expected_head)
    git(candidate,'symbolic-ref','HEAD','refs/heads/parallel-candidate')
    # Mixed reset changes only this new index and branch, retaining prepared files.
    git(candidate,'reset','--mixed',expected_head)
    changed=git(candidate,'diff','--name-only').splitlines()
    untracked=git(candidate,'ls-files','--others','--exclude-standard').splitlines()
    if any(not p.startswith('content/') for p in changed+untracked):
        raise ValueError('candidate changes application/root files')
    tracked=set(git(candidate,'ls-files').splitlines())
    excluded=materialized_paths(candidate)-tracked
    git(candidate,'add','--','content/',*[':(exclude)'+p for p in sorted(excluded)])
    deleted=git(candidate,'diff','--cached','--name-only','--diff-filter=D').splitlines()
    if deleted:raise ValueError('candidate deletes historical files')
    git(candidate,'-c','user.name=Mandarin integration coordinator','-c','user.email=coordinator@invalid','commit','-m',message)
    return git(candidate,'rev-parse','HEAD')


def publish(candidate,source,remote,expected_head,release_id,run_id,token,branch,*,receipt_path):
    """Publish one reviewed candidate under a held remote lock and exact head lease.

    A crash after successful push is recovered by comparing candidate SHA to the
    remote branch. Never replay a package just because a terminal lost output.
    """
    lock_before=lock_owned(source,remote,release_id,run_id,token)
    if remote_head(source,remote,branch)!=expected_head:raise ValueError('stale integration branch')
    head=git(candidate,'rev-parse','HEAD')
    if git(candidate,'rev-parse','HEAD^')!=expected_head:raise ValueError('candidate parent is not exact remote head')
    if git(candidate,'status','--porcelain','--untracked-files=no'):raise ValueError('candidate is dirty')
    unexpected=set(git(candidate,'ls-files','--others','--exclude-standard').splitlines())-materialized_paths(candidate)
    if unexpected:raise ValueError('candidate has unexpected untracked files')
    changed=git(candidate,'diff','--name-only',expected_head,head).splitlines()
    if not changed or any(not p.startswith('content/') for p in changed):raise ValueError('candidate scope violation')
    if git(candidate,'diff','--name-only','--diff-filter=D',expected_head,head):raise ValueError('historical file deletion')
    receipt_file=Path(candidate)/receipt_path
    receipt=json.loads(receipt_file.read_text())
    if receipt.get('kind')!='distributed_candidate' or receipt.get('release_id')!=release_id or receipt.get('publication_approved') is not False:
        raise ValueError('invalid integration receipt')
    if receipt_path not in changed:raise ValueError('receipt not part of candidate revision')
    expected_paths=set(changed)-{receipt_path}
    recorded=receipt.get('changes',{})
    materialized=materialized_paths(candidate)-set(git(candidate,'ls-files').splitlines())
    extra=set(recorded)-expected_paths
    if set(recorded)-materialized!=expected_paths or not extra<=materialized:
        raise ValueError('receipt changes must bind exact changed path set')
    if extra:
        after_manifest={x['path']:x for x in json.loads(git(candidate,'show',head+':content/materialization.json'))}
        before_manifest={x['path']:x for x in json.loads(git(candidate,'show',expected_head+':content/materialization.json'))}
        for name in extra:
            relative=name.removeprefix('content/')
            change=recorded[name]
            if (change['after_sha256']!=after_manifest[relative]['sha256'] or
                    change['before_sha256']!=before_manifest[relative]['sha256'] or
                    hashlib.sha256((Path(candidate)/name).read_bytes()).hexdigest()!=change['after_sha256']):
                raise ValueError('materialized aggregate does not match committed shards')
            restored=b''.join(subprocess.check_output(['git','-C',str(candidate),'show',head+':content/'+part]) for part in after_manifest[relative]['parts'])
            if hashlib.sha256(restored).hexdigest()!=change['after_sha256']:
                raise ValueError('committed shards do not reconstruct tested aggregate')
    for name in expected_paths:
        blob=subprocess.check_output(['git','-C',str(candidate),'show',head+':'+name])
        if hashlib.sha256(blob).hexdigest()!=recorded[name]['after_sha256']:
            raise ValueError('candidate differs from tested receipt: '+name)
        before=subprocess.run(['git','-C',str(candidate),'show',expected_head+':'+name],capture_output=True)
        actual_before=hashlib.sha256(before.stdout).hexdigest() if before.returncode==0 else None
        if recorded[name]['before_sha256']!=actual_before:
            raise ValueError('receipt predecessor mismatch: '+name)
    lock_after=lock_owned(source,remote,release_id,run_id,token)
    if lock_before!=lock_after:raise ValueError('ownership ledger changed; recheck before push')
    url=git(source,'remote','get-url',remote)
    if '://' not in url and not url.startswith('/') and ':' not in url:url=str((Path(source)/url).resolve())
    # Git's atomic multi-ref transaction makes the lock lease and branch lease
    # one server-side decision. A lock recovery racing this push rejects both.
    git(candidate,'fetch','--no-tags',url,claims.REF)
    if git(candidate,'rev-parse','FETCH_HEAD')!=lock_after:
        raise ValueError('ownership changed before atomic publish')
    ledger=json.loads(git(candidate,'show',lock_after+':ledger.json'))
    claims.apply(ledger,'unlock',release_id=release_id,run_id=run_id,token=token)
    def git_input(args,data):
        p=subprocess.run(['git','-C',str(candidate),*args],input=data,text=True,capture_output=True)
        if p.returncode:raise ValueError(p.stderr)
        return p.stdout.strip()
    blob=git_input(['hash-object','-w','--stdin'],json.dumps(ledger,sort_keys=True,separators=(',',':'))+'\n')
    tree=git_input(['mktree'],'100644 blob '+blob+'\tledger.json\n')
    lock_commit=git_input(['-c','user.name=Mandarin integration coordinator','-c','user.email=coordinator@invalid','commit-tree',tree,'-p',lock_after],'Integrate '+head+' and release coordinator lock\n')
    git(candidate,'push','--atomic','--porcelain',
        '--force-with-lease=refs/heads/'+branch+':'+expected_head,
        '--force-with-lease='+claims.REF+':'+lock_after,
        url,head+':refs/heads/'+branch,lock_commit+':'+claims.REF)
    return head


def main():
    p=argparse.ArgumentParser(description=__doc__)
    s=p.add_subparsers(dest='command',required=True)
    c=s.add_parser('commit');c.add_argument('--candidate',required=True);c.add_argument('--source',required=True);c.add_argument('--expected-head',required=True);c.add_argument('--message',required=True)
    q=s.add_parser('push');q.add_argument('--candidate',required=True);q.add_argument('--source',required=True);q.add_argument('--expected-head',required=True);q.add_argument('--remote',default='origin');q.add_argument('--branch',required=True);q.add_argument('--release-id',required=True);q.add_argument('--identity',required=True);q.add_argument('--receipt',required=True)
    a=p.parse_args()
    if a.command=='commit':head=commit_candidate(a.candidate,a.source,a.expected_head,a.message)
    else:
        identity=json.loads(Path(a.identity).read_text())
        head=publish(a.candidate,a.source,a.remote,a.expected_head,a.release_id,identity['run_id'],identity['token'],a.branch,receipt_path=a.receipt)
    print(json.dumps({'commit':head}))

if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError) as exc:print(str(exc),file=sys.stderr);sys.exit(1)
