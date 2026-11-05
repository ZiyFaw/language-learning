import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest
import claims
import publish_candidate as pc

class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.root=Path(self.t.name)
        self.repo=self.root/'repo';self.repo.mkdir();pc.git(self.repo,'init','--quiet')
        (self.repo/'content').mkdir();(self.repo/'content/base.txt').write_text('baseline\n')
        pc.git(self.repo,'add','.');pc.git(self.repo,'-c','user.name=Test','-c','user.email=test@invalid','commit','-qm','base')
        self.head=pc.git(self.repo,'rev-parse','HEAD');self.remote=self.root/'remote.git';self.remote.mkdir();pc.git(self.remote,'init','--bare','--quiet')
        pc.git(self.repo,'remote','add','origin',str(self.remote));pc.git(self.repo,'push','-q','origin','HEAD:refs/heads/content/test')
        self.run,self.token=claims.new_identity();claims.mutate(self.repo,'origin','init',expected_sha=None)
        sha,_=claims.read_snapshot(self.repo);claims.mutate(self.repo,'origin','lock',expected_sha=sha,release_id='release-v1',run_id=self.run,token=self.token)
    def candidate(self):
        c=self.root/'candidate';shutil.copytree(self.repo,c,ignore=shutil.ignore_patterns('.git'))
        (c/'content/new.txt').write_text('setup synthetic data\n')
        self.receipt='content/receipt.json';(c/self.receipt).write_text(json.dumps({'kind':'distributed_candidate','release_id':'release-v1','publication_approved':False,'candidate_hashes':{'content/new.txt':hashlib.sha256((c/'content/new.txt').read_bytes()).hexdigest()},'changes':{'content/new.txt':{'before_sha256':None,'after_sha256':hashlib.sha256((c/'content/new.txt').read_bytes()).hexdigest()}}}))
        pc.commit_candidate(c,self.repo,self.head,'candidate')
        return c
    def test_serialized_commit_and_push(self):
        c=self.candidate();sha=pc.publish(c,self.repo,'origin',self.head,'release-v1',self.run,self.token,'content/test',receipt_path=self.receipt)
        self.assertEqual(pc.remote_head(self.repo,'origin','content/test'),sha)
        self.assertEqual(claims.read_snapshot(self.repo)[1]['integration_lock']['status'],'released')
        with self.assertRaisesRegex(ValueError,'lock'):
            pc.publish(c,self.repo,'origin',self.head,'release-v1',self.run,self.token,'content/test',receipt_path=self.receipt)
    def test_lock_token_and_receipt_hash(self):
        c=self.candidate()
        with self.assertRaisesRegex(ValueError,'lock'):
            pc.publish(c,self.repo,'origin',self.head,'release-v1',self.run,'x'*64,'content/test',receipt_path=self.receipt)
        (c/'content/new.txt').write_text('different\n');pc.git(c,'add','.');pc.git(c,'-c','user.name=Test','-c','user.email=test@invalid','commit','--amend','--no-edit','--quiet')
        with self.assertRaisesRegex(ValueError,'tested receipt'):
            pc.publish(c,self.repo,'origin',self.head,'release-v1',self.run,self.token,'content/test',receipt_path=self.receipt)
    def test_receipt_cannot_omit_changed_file(self):
        c=self.candidate();(c/'content/untested.txt').write_text('not tested')
        pc.git(c,'add','.');pc.git(c,'-c','user.name=Test','-c','user.email=test@invalid','commit','--amend','--no-edit','--quiet')
        with self.assertRaisesRegex(ValueError,'exact changed path'):
            pc.publish(c,self.repo,'origin',self.head,'release-v1',self.run,self.token,'content/test',receipt_path=self.receipt)
    def test_lock_recovery_race_rejects_entire_atomic_push(self):
        from unittest.mock import patch
        c=self.candidate();original=pc.git
        def raced(root,*args):
            if args and args[0]=='push':
                sha,_=claims.read_snapshot(self.repo)
                claims.mutate(self.repo,'origin','unlock',expected_sha=sha,release_id='release-v1',run_id=self.run,token=self.token)
            return original(root,*args)
        with patch.object(pc,'git',side_effect=raced):
            with self.assertRaises(ValueError):
                pc.publish(c,self.repo,'origin',self.head,'release-v1',self.run,self.token,'content/test',receipt_path=self.receipt)
        self.assertEqual(pc.remote_head(self.repo,'origin','content/test'),self.head)
    def test_application_changes_rejected(self):
        c=self.root/'bad';shutil.copytree(self.repo,c,ignore=shutil.ignore_patterns('.git'));(c/'root.conf').write_text('bad')
        with self.assertRaisesRegex(ValueError,'application/root'):
            pc.commit_candidate(c,self.repo,self.head,'bad')
if __name__=='__main__':unittest.main()
