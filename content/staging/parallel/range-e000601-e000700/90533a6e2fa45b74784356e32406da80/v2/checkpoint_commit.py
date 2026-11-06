"""Build a commit from an immutable owned-file snapshot; performs no network write."""
import hashlib,json,os,subprocess,sys
from pathlib import Path

R=Path(__file__).resolve().parent
def main():
    number=int(sys.argv[1]); folder=Path(f'/tmp/starter-v2-push-{number:03}')
    plan=json.loads((folder/'snapshot.json').read_text())
    ledger=json.loads((R/'ledger.json').read_text())
    parent=ledger['last_push']['commit']; bare=ledger['git_transport']['bare_repo']
    prefix=str(R.parent.relative_to(R.parents[5]))+'/'
    def git(*args,data=None,env=None):
        return subprocess.run(['git','--git-dir='+bare,*args],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,env=env).stdout.decode().strip()
    for blob in plan['upload_blobs']:
        raw=Path(blob['path']).read_bytes()
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==blob['sha']
        assert git('hash-object','-w','--stdin',data=raw)==blob['sha']
    entries=plan['tree_elements']; paths=[e['path'] for e in entries]
    assert entries and len(paths)==len(set(paths))
    assert all(p.startswith(prefix) and '\n' not in p and '\t' not in p for p in paths)
    index=folder/'transport.index'; assert not index.exists()
    env=dict(os.environ,GIT_INDEX_FILE=str(index))
    git('read-tree',parent+'^{tree}',env=env)
    payload=''.join('100644 '+e['sha']+'\t'+e['path']+'\n' for e in entries)
    git('update-index','--index-info',data=payload.encode(),env=env)
    tree=git('write-tree',env=env)
    changed=git('diff-tree','--no-commit-id','--name-only','-r',parent+'^{tree}',tree).splitlines()
    assert set(changed)==set(paths)
    commit=git('commit-tree',tree,'-p',parent,'-m',f'Checkpoint starter e000601-e000700 run 90533a6e v2 ({number:03})')
    result={'commit':commit,'tree':tree,'parent':parent,'bare_repo':bare,'branch':ledger['branch'],'changed_files':len(changed)}
    with (folder/'git-commit.json').open('x') as f: json.dump(result,f,indent=2);f.write('\n')
    git('update-ref',f'refs/heads/pending-checkpoint-{number:03}',commit)
    print(json.dumps(result))
if __name__=='__main__':main()
