import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap_git as b


class BootstrapTests(unittest.TestCase):
    def setup_snapshot(self,root,offset='+0000'):
        src=root/'source';src.mkdir()
        date='2026-11-06T08:00:00+0800' if offset=='+0800' else '2026-11-06T00:00:00+0000'
        def git(*args):return subprocess.check_output(['git','-C',str(src),*args],env=dict(os.environ,GIT_AUTHOR_NAME='Fixture',GIT_AUTHOR_EMAIL='fixture@invalid',GIT_COMMITTER_NAME='Fixture',GIT_COMMITTER_EMAIL='fixture@invalid',GIT_AUTHOR_DATE=date,GIT_COMMITTER_DATE=date)).decode().strip()
        git('init','--quiet');(src/'content/production/starter').mkdir(parents=True)
        (src/'input.json').write_text('{"fixture":true}\n')
        release={'input_hashes':{'input.json':hashlib.sha256((src/'input.json').read_bytes()).hexdigest()}}
        (src/'content/production/starter/release.json').write_text(json.dumps(release)+'\n')
        (src/'not-materialized.txt').write_text('Historical file preserved in tree but not needed locally\n')
        git('add','.');git('commit','--quiet','-m','Fixture commit')
        sha=git('rev-parse','HEAD');tree_sha=git('rev-parse','HEAD^{tree}')
        person={'name':'Fixture','email':'fixture@invalid','date':'2026-11-06T00:00:00Z'}
        commit={'sha':sha,'tree':{'sha':tree_sha},'parents':[],'author':person,'committer':person,'message':'Fixture commit','verification':{'payload':None,'signature':None}}
        entries=[]
        for line in git('ls-tree','-r','-t','HEAD').splitlines():
            metadata,path=line.split('\t',1);mode,kind,oid=metadata.split()
            entries.append({'path':path,'type':kind,'sha':oid,'mode':mode})
        tree={'sha':tree_sha,'tree':entries,'truncated':False}
        dest=root/'dest';dest.mkdir()
        for name in ['input.json','content/production/starter/release.json']:
            target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src/name,target)
        return dest,commit,tree

    def test_exact_commit_sparse_reconstruction(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest,commit,tree=self.setup_snapshot(Path(tmp));result=b.restore(dest,commit,tree)
            self.assertEqual(commit['sha'],result['commit'])
            self.assertEqual((dest/'content/production/starter/release.json').read_bytes(),b.git(dest,'show',commit['sha']+':content/production/starter/release.json'))
            self.assertEqual(b'',b.git(dest,'status','--porcelain'))
            self.assertFalse((dest/'not-materialized.txt').exists())

    def test_reject_tampered_blob_before_git_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest,commit,tree=self.setup_snapshot(Path(tmp));(dest/'input.json').write_text('tampered')
            with self.assertRaisesRegex(ValueError,'blob hash'):b.restore(dest,commit,tree)
            self.assertFalse((dest/'.git').exists())

    def test_normalized_github_timezone_recovers_exact_object(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest,commit,tree=self.setup_snapshot(Path(tmp),offset='+0800')
            self.assertEqual(commit['sha'],b.restore(dest,commit,tree)['commit'])

    def test_reject_wrong_commit_and_truncated_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest,commit,tree=self.setup_snapshot(Path(tmp));tree['truncated']=True
            with self.assertRaisesRegex(ValueError,'truncated'):b.restore(dest,commit,tree)
            tree['truncated']=False;commit['message']='changed'
            with self.assertRaisesRegex(ValueError,'serialization'):b.restore(dest,commit,tree)


if __name__=='__main__':unittest.main()
