import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
def load(name, file):
    spec = importlib.util.spec_from_file_location(name, file)
    obj = importlib.util.module_from_spec(spec); spec.loader.exec_module(obj); return obj
r = load('revision_proposal', HERE / 'revision_integrate.py')

class RevisionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.put('tools/integrate_drafts.py', (ROOT / 'tools/integrate_drafts.py').read_bytes())
        self.put('tools/validate.py', b'validator')
        self.put('frozen.json', b'frozen')
        self.base = r.load(self.root)
        self.old = {'id':'a1', 'revision':1, 'text':'old', 'status':{'generation':'authored','mechanical':'passed','model_review':'passed','human_review':'pending','publication':'draft'}, 'lineage':{'supersedes':None}, 'review_refs':['old-review.json']}
        self.other = {'id':'a2', 'revision':1, 'text':'unchanged', 'status':{'generation':'authored'}}
        self.old_bytes = (json.dumps(self.other, indent=None) + '\n' + json.dumps(self.old, indent=None) + '\n').encode()
        self.put('batches/canonical/assets.jsonl', self.old_bytes)
        self.prior = [{'asset_id':'a1','revision':1,'content_sha256':self.base.content_hash(self.old),'decision':'accepted_draft','independent':True,'reviewer_identity':'old reviewer'}, {'asset_id':'a2','revision':1,'decision':'accepted_draft'}]
        self.prior_bytes = self.base.encode(self.prior); self.put(self.base.LEDGER, self.prior_bytes)
        self.new = copy.deepcopy(self.old); self.new.update(revision=2,text='new'); self.new['lineage'].update(supersedes='a1@1', predecessor_content_sha256=self.base.content_hash(self.old))
        self.put('source.jsonl', self.base.encode([self.new]))
        self.author = {'worker_identity':'author','allocated_asset_ids':['a1'],'input_hashes':{'frozen.json':self.sha('frozen.json')}}
        self.put('author.json', json.dumps(self.author))
        self.assignment = {'job_id':'review','role':'independent_review','worker_identity':'reviewer','allocated_asset_ids':['a1'],'validator_version':self.sha('tools/validate.py'),'input_hashes':{n:self.sha(n) for n in ('frozen.json','source.jsonl','author.json','batches/canonical/assets.jsonl','tools/integrate_drafts.py')}}
        self.put('assignment.json',json.dumps(self.assignment))
        self.report = {'job_id':'review','assignment_sha256':self.sha('assignment.json'),'reviewer_identity':'reviewer','author_identity':'author','review_type':'independent_model_review','reviewed_at':'2026-01-01T00:00:00Z','assets':[{'asset_id':'a1','revision':2,'content_sha256':self.base.content_hash(self.new),'decision':'accepted_draft'}]}
        self.save_report()
        self.p = patch.object(r, 'load', return_value=self.base); self.p.start(); self.addCleanup(self.p.stop)
        self.mock = patch.object(self.base, 'mechanics'); self.mechanics = self.mock.start(); self.addCleanup(self.mock.stop)
    def put(self, name, data):
        p=self.root/name; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(data.encode() if isinstance(data,str) else data)
    def sha(self,name): return hashlib.sha256((self.root/name).read_bytes()).hexdigest()
    def save_report(self): self.put('report.json', json.dumps(self.report))
    def refresh_source(self):
        self.put('source.jsonl',self.base.encode([self.new])); self.assignment['input_hashes']['source.jsonl']=self.sha('source.jsonl'); self.put('assignment.json',json.dumps(self.assignment)); self.report['assignment_sha256']=self.sha('assignment.json'); self.report['assets'][0]['revision']=self.new['revision']; self.report['assets'][0]['content_sha256']=self.base.content_hash(self.new); self.save_report()
    def run_it(self, write=False, dest='batches/canonical/assets.jsonl'): return r.run(self.root,'report.json','assignment.json',['source.jsonl'],dest,['author.json'],write)
    def reject(self, message):
        with self.assertRaisesRegex(ValueError, message): self.run_it(True)
        self.assertEqual((self.root/'batches/canonical/assets.jsonl').read_bytes(),self.old_bytes)
        self.assertEqual((self.root/self.base.LEDGER).read_bytes(),self.prior_bytes)
    def test_dry_run_and_history_and_evidence(self):
        self.run_it(); self.assertEqual((self.root/'batches/canonical/assets.jsonl').read_bytes(),self.old_bytes)
        result=self.run_it(True); self.assertEqual((self.root/result['history']).read_bytes(),self.old_bytes)
        lines=(self.root/'batches/canonical/assets.jsonl').read_bytes().splitlines(keepends=True)
        self.assertEqual(lines[0],self.old_bytes.splitlines(keepends=True)[0]); self.assertEqual(json.loads(lines[1])['revision'],2)
        ledger=(self.root/self.base.LEDGER).read_bytes(); self.assertTrue(ledger.startswith(self.prior_bytes)); new=json.loads(ledger[len(self.prior_bytes):]); self.assertEqual(new['revision'],2); self.assertFalse(new['human_approved']); self.assertFalse(new['publication_approved']); self.assertEqual(self.mechanics.call_count,2)
    def test_predecessor_lineage_and_revision(self):
        for key,value,expected in [('revision',3,'stale lineage')]:
            with self.subTest(key=key):
                old=self.new[key]; self.new[key]=value; self.refresh_source(); self.reject(expected); self.new[key]=old
        self.new['lineage']['supersedes']='a1@0'; self.refresh_source(); self.reject('stale lineage')
        self.new['lineage']['supersedes']='a1@1'; self.new['lineage']['predecessor_content_sha256']='0'*64; self.refresh_source(); self.reject('stale predecessor')
        self.new['lineage']['predecessor_content_sha256']=self.base.content_hash(self.old); self.new['predecessor_content_sha256']='0'*64; self.refresh_source(); self.reject('lineage only')
    def test_stale_input_and_wrong_review(self):
        self.put('frozen.json','changed'); self.reject('stale or missing'); self.put('frozen.json','frozen')
        self.report['assets'][0]['content_sha256']='0'*64; self.save_report(); self.reject('revision/content mismatch')
    def test_self_review_and_unbound_author(self):
        self.assignment['worker_identity']='author'; self.put('assignment.json',json.dumps(self.assignment)); self.report['assignment_sha256']=self.sha('assignment.json'); self.report['reviewer_identity']='author'; self.save_report(); self.reject('distinct')
    def test_duplicate_source_and_wrong_destination(self):
        self.put('source.jsonl',self.base.encode([self.new,self.new])); self.assignment['input_hashes']['source.jsonl']=self.sha('source.jsonl'); self.put('assignment.json',json.dumps(self.assignment)); self.report['assignment_sha256']=self.sha('assignment.json'); self.save_report(); self.reject('duplicate source')
        self.refresh_source(); self.put('batches/other/assets.jsonl', b''); self.assignment['input_hashes']['batches/other/assets.jsonl']=self.sha('batches/other/assets.jsonl'); self.put('assignment.json',json.dumps(self.assignment)); self.report['assignment_sha256']=self.sha('assignment.json'); self.save_report()
        with self.assertRaisesRegex(ValueError,'unrelated destination'): self.run_it(True,'batches/other/assets.jsonl')
    def chain_fixture(self):
        intermediate = copy.deepcopy(self.new)
        self.put('staging/intermediate.jsonl', self.base.encode([intermediate]))
        self.assignment['input_hashes']['staging/intermediate.jsonl'] = self.sha('staging/intermediate.jsonl')
        self.new['revision'] = 3; self.new['text'] = 'newer'
        self.new['lineage'].update(supersedes='a1@2', predecessor_content_sha256=self.base.content_hash(intermediate), predecessor_source='staging/intermediate.jsonl')
        self.refresh_source()
        return intermediate

    def test_pinned_staged_chain_records_but_does_not_accept_intermediate(self):
        intermediate = self.chain_fixture()
        result = self.run_it(True)
        self.assertEqual([x['revision'] for x in result['chains']['a1']], [2, 1])
        receipt = json.loads((self.root / result['chain_receipt']).read_bytes())
        self.assertEqual(receipt['chains']['a1'][0]['record'], intermediate)
        ledger = self.base.jsonl(self.root / self.base.LEDGER)
        self.assertEqual([x['revision'] for x in ledger if x['asset_id'] == 'a1'], [1, 3])
        self.assertEqual(self.base.jsonl(self.root / 'batches/canonical/assets.jsonl')[1]['revision'], 3)
        self.assertEqual((self.root / result['history']).read_bytes(), self.old_bytes)

    def test_skip_without_chain_refused(self):
        self.new['revision'] = 3; self.new['lineage']['supersedes'] = 'a1@2'; self.refresh_source()
        self.reject('missing predecessor source')

    def test_unpinned_or_unsafe_predecessor_source_refused(self):
        self.chain_fixture(); self.assignment['input_hashes'].pop('staging/intermediate.jsonl'); self.refresh_source()
        self.reject('unpinned predecessor source')
        self.new['lineage']['predecessor_source'] = '../outside'; self.refresh_source(); self.reject('unsafe path')

    def test_broken_intermediate_records_refused(self):
        intermediate = self.chain_fixture()
        for mutation, expected in [('wrong_id', 'missing or duplicate predecessor'), ('wrong_revision', 'predecessor revision mismatch'), ('wrong_hash', 'stale predecessor'), ('duplicate', 'missing or duplicate predecessor')]:
            with self.subTest(mutation=mutation):
                record = copy.deepcopy(intermediate)
                if mutation == 'wrong_id': record['id'] = 'other'
                if mutation == 'wrong_revision': record['revision'] = 1
                if mutation == 'wrong_hash': record['text'] = 'tampered'
                records = [record, record] if mutation == 'duplicate' else [record]
                self.put('staging/intermediate.jsonl', self.base.encode(records))
                self.assignment['input_hashes']['staging/intermediate.jsonl'] = self.sha('staging/intermediate.jsonl'); self.refresh_source()
                self.reject(expected)

    def test_chain_ending_at_other_content_refused(self):
        intermediate = self.chain_fixture()
        other = copy.deepcopy(self.old); other['text'] = 'different predecessor'
        self.put('staging/alternate.jsonl', self.base.encode([other]))
        self.assignment['input_hashes']['staging/alternate.jsonl'] = self.sha('staging/alternate.jsonl')
        intermediate['lineage'].update(predecessor_source='staging/alternate.jsonl', predecessor_content_sha256=self.base.content_hash(other))
        self.put('staging/intermediate.jsonl', self.base.encode([intermediate]))
        self.assignment['input_hashes']['staging/intermediate.jsonl'] = self.sha('staging/intermediate.jsonl')
        self.new['lineage']['predecessor_content_sha256'] = self.base.content_hash(intermediate); self.refresh_source()
        self.reject('chain does not end at canonical')

    def test_unrelated_directories_are_not_copied(self):
        self.put('research/unrelated/sentinel', 'private')
        self.put('staging/unrelated/sentinel', 'private')
        real_copytree = shutil.copytree
        copied = []
        def guarded(source, destination, *args, **kwargs):
            source = Path(source)
            copied.append(source)
            if source == self.root or source in (self.root / 'research', self.root / 'staging'):
                raise AssertionError('unrelated tree copied')
            return real_copytree(source, destination, *args, **kwargs)
        with patch.object(r.shutil, 'copytree', side_effect=guarded):
            self.run_it()
        self.assertIn(self.root / 'batches', copied)
        self.assertNotIn(self.root / 'research', copied)
        self.assertNotIn(self.root / 'staging', copied)
        self.assertEqual((self.root / 'research/unrelated/sentinel').read_text(), 'private')

    def test_actual_validator_rejects_invalid_replacement(self):
        for name in ('data', 'manifests', 'schemas', 'reviews'):
            shutil.copytree(ROOT / name, self.root / name)
        self.put('tools/validate.py', (ROOT / 'tools/validate.py').read_bytes())
        self.assignment['validator_version'] = self.sha('tools/validate.py')
        self.put('assignment.json', json.dumps(self.assignment))
        self.report['assignment_sha256'] = self.sha('assignment.json'); self.save_report()
        self.mock.stop()
        self.reject('mechanical validation failed')

    def test_failed_ledger_write_restores_originals(self):
        real=self.base.replace; state={'failed':False}
        def fail_once(path,data):
            if path == self.root/self.base.LEDGER and not state['failed']:
                state['failed']=True; raise OSError('injected')
            return real(path,data)
        with patch.object(self.base,'replace',side_effect=fail_once):
            with self.assertRaisesRegex(OSError,'injected'): self.run_it(True)
        self.assertEqual((self.root/'batches/canonical/assets.jsonl').read_bytes(),self.old_bytes); self.assertEqual((self.root/self.base.LEDGER).read_bytes(),self.prior_bytes)

if __name__ == '__main__': unittest.main()
