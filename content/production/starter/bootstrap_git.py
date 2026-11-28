#!/usr/bin/env python3
"""Restore a verified sparse Git snapshot from connector-fetched Git objects.

Download release.json plus every pinned file first. Fetch GitHub git/commits/SHA
and git/trees/SHA?recursive=1 as JSON. No credentials, network calls or ref pushes.
GitHub normalizes date offsets in its JSON. For unsigned commits, recover standard
quarter-hour offsets only when the entire reconstructed object matches its SHA.
An unrecognized serialization fails closed rather than inventing history.
"""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess


def git(root,*args,data=None):
    return subprocess.check_output(['git','-C',str(root),*args],input=data)


def object_sha(kind,raw):
    return hashlib.sha1(kind.encode()+b' '+str(len(raw)).encode()+b'\0'+raw).hexdigest()


def restore(root,commit,tree):
    root=Path(root).resolve()
    if (root/'.git').exists():raise ValueError('use a new isolated snapshot; .git already exists')
    if tree.get('truncated'):raise ValueError('Git tree was truncated')
    commit_sha=commit['sha'];tree_sha=commit['tree']['sha']
    if tree['sha']!=tree_sha:raise ValueError('tree does not match commit')
    entries=tree['tree'];bydir={'':[]};expected={'':tree_sha}
    for item in entries:
        path=item['path'];p=Path(path)
        if p.is_absolute() or '..' in p.parts or '\\' in path:raise ValueError('unsafe tree path')
        parent=str(p.parent);parent='' if parent=='.' else parent
        bydir.setdefault(parent,[]).append(item)
        if item['type']=='tree':bydir.setdefault(path,[]);expected[path]=item['sha']
    objects=[]
    for directory,items in bydir.items():
        ordered=sorted(items,key=lambda x:Path(x['path']).name.encode()+ (b'/' if x['type']=='tree' else b''))
        raw=b''.join((('40000' if i['type']=='tree' else i['mode'])+' '+Path(i['path']).name).encode()+b'\0'+bytes.fromhex(i['sha']) for i in ordered)
        if object_sha('tree',raw)!=expected[directory]:raise ValueError('tree hash mismatch: '+directory)
        objects.append(('tree',raw))
    payload=commit.get('verification',{}).get('payload')
    if payload and not commit.get('verification',{}).get('signature'):
        raw_commit=payload.encode()
    else:
        def identity(person,offset):
            stamp=int(datetime.fromisoformat(person['date'].replace('Z','+00:00')).timestamp())
            return f"{person['name']} <{person['email']}> {stamp} {offset}"
        offsets=['+0000']+[f"{'-' if m<0 else '+'}{abs(m)//60:02}{abs(m)%60:02}" for m in range(-720,841,15) if m]
        pairs=[(o,o) for o in offsets]+[(a,c) for a in offsets for c in offsets if a!=c]
        raw_commit=b''
        for author_offset,committer_offset in pairs:
            headers=['tree '+tree_sha]+['parent '+p['sha'] for p in commit['parents']]+['author '+identity(commit['author'],author_offset),'committer '+identity(commit['committer'],committer_offset)]
            candidate=('\n'.join(headers)+'\n\n'+commit['message']).encode()
            for raw in (candidate,candidate+b'\n'):
                if object_sha('commit',raw)==commit_sha:
                    raw_commit=raw;break
            if raw_commit:break
    if object_sha('commit',raw_commit)!=commit_sha:raise ValueError('unsupported commit serialization; obtain exact raw commit or use working Git transport')
    paths={x['path']:x for x in entries if x['type']=='blob'}
    release_path='content/production/starter/release.json'
    release=json.loads((root/release_path).read_text())
    selected=[release_path]+list(release['input_hashes'])
    for path in selected:
        p=root/path
        if p.is_symlink() or not p.resolve().is_relative_to(root):raise ValueError('unsafe pinned path')
        raw=p.read_bytes()
        if object_sha('blob',raw)!=paths[path]['sha']:raise ValueError('Git blob hash mismatch: '+path)
        if path!=release_path and hashlib.sha256(raw).hexdigest()!=release['input_hashes'][path]:raise ValueError('release hash mismatch: '+path)
        objects.append(('blob',raw))
    git(root,'init','--quiet')
    for kind,raw in objects+[('commit',raw_commit)]:git(root,'hash-object','-w','-t',kind,'--stdin',data=raw)
    (root/'.git/shallow').write_text(commit_sha+'\n')
    git(root,'update-ref','--no-deref','HEAD',commit_sha)
    git(root,'read-tree',commit_sha)
    git(root,'update-index','--skip-worktree','--stdin',data='\n'.join(paths).encode()+b'\n')
    git(root,'update-index','--no-skip-worktree','--stdin',data='\n'.join(selected).encode()+b'\n')
    git(root,'remote','add','origin','https://github.com/ZiyFaw/language-learning.git')
    return {'commit':commit_sha,'materialized_files':len(selected),'snapshot':'verified shallow sparse snapshot; not full checkout'}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--commit-json',type=Path,required=True);parser.add_argument('--tree-json',type=Path,required=True);args=parser.parse_args()
    print(json.dumps(restore(args.repo,json.loads(args.commit_json.read_text()),json.loads(args.tree_json.read_text())),indent=2))
