import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import production_queue as q

ROOT=Path(__file__).resolve().parents[1]

def sha(b): return hashlib.sha256(b).hexdigest()

class QueueTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.root=Path(self.tmp.name)
        self.job=json.loads((ROOT/'production/jobs/TOOL-QUEUE-001.json').read_text())
        (self.root/'input').write_text('pinned'); (self.root/'tools').mkdir(); (self.root/'tools/validate.py').write_text('validator')
        self.job['lexical_packet']='input'; self.job['input_hashes']={'input':sha(b'pinned'),'tools/validate.py':sha(b'validator')}; self.job['validator_version']=sha(b'validator')
        self.job.update(state='authoring',lease=None,output_hashes={})
        self.ledger=self.root/'ledger.jsonl'; self.ledger.write_text(json.dumps(self.job)+'\n')
    def mutate(self,action,**kw): return q.mutate(self.root,self.ledger,self.job['job_id'],action,'root',**kw)
    def claim(self): self.mutate('claim',owner='worker',seconds=60)
    def test_complete_seed_and_input_hashes(self):
        seeded=q.load_ledger(ROOT/'production/ledger.jsonl'); q.check_overlap(seeded.values())
        self.assertIn('TOOL-QUEUE-001',seeded)
        q.verify_hashes(self.root,self.job['input_hashes'])
        broken=copy.deepcopy(self.job); del broken['task']
        with self.assertRaises(ValueError): q.validate_envelope(broken)
    def test_overlap_paths_and_ids(self):
        b=copy.deepcopy(self.job); b['job_id']='other'; b['owned_paths']=[self.job['owned_paths'][0]+'child/']
        with self.assertRaisesRegex(ValueError,'paths'): q.check_overlap([self.job,b])
        b['owned_paths']=['staging/other/']; b['entry_ids']=['e1']; self.job['entry_ids']=['e1']; self.job['role']=b['role']='lexical_research'
        with self.assertRaisesRegex(ValueError,'entry_ids'): q.check_overlap([self.job,b])
        b['role']='independent_review'; q.check_overlap([self.job,b])
    def test_leases_collision_expiry_recovery(self):
        self.claim()
        with self.assertRaisesRegex(ValueError,'collision'): self.mutate('claim',owner='second',seconds=60)
        with self.assertRaises(ValueError): self.mutate('release',owner='second')
        job=q.load_ledger(self.ledger)[self.job['job_id']]; job['lease']['expires_at']='2000-01-01T00:00:00+00:00'
        self.ledger.write_text(json.dumps(job)+'\n')
        self.mutate('recover'); self.mutate('claim',owner='second',seconds=60)
        self.assertEqual(q.load_ledger(self.ledger)[self.job['job_id']]['lease']['owner'],'second')
    def test_review_gate_and_stale_input(self):
        self.claim(); self.mutate('transition',owner='worker',target='mechanical_validation'); self.mutate('transition',owner='worker',target='independent_review')
        (self.root/'output').write_text('result'); hashes={'output':sha(b'result')}
        record={'job_id':self.job['job_id'],'decision':'passed','input_hashes':self.job['input_hashes'],'output_hashes':hashes,'evidence':'test evidence','independent':True,'nonblocking':True,'reviewer_identity':'reviewer'}
        for kind in ('mechanical','model_review'):
            record['kind']=kind; (self.root/(kind+'.json')).write_text(json.dumps(record))
        self.mutate('status',owner='worker',kind='mechanical',decision='passed',reference='mechanical.json')
        with self.assertRaisesRegex(ValueError,'independent statuses'): self.mutate('transition',owner='worker',target='accepted_draft',output_hashes=hashes)
        self.mutate('status',owner='worker',kind='model_review',decision='passed',reference='model_review.json')
        (self.root/'input').write_text('changed')
        with self.assertRaisesRegex(ValueError,'stale'): self.mutate('transition',owner='worker',target='accepted_draft',output_hashes=hashes)
        (self.root/'input').write_text('pinned')
        record['nonblocking']=False; (self.root/'model_review.json').write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError,'nonblocking'): self.mutate('transition',owner='worker',target='accepted_draft',output_hashes=hashes)
        record['nonblocking']=True; (self.root/'model_review.json').write_text(json.dumps(record))
        self.mutate('transition',owner='worker',target='accepted_draft',output_hashes=hashes)
        self.assertNotIn('human_review',q.load_ledger(self.ledger)[self.job['job_id']]['queue_statuses'])
        (self.root/'output').write_text('changed')
        with self.assertRaisesRegex(ValueError,'stale'): self.mutate('transition',owner='worker',target='integrated')
    def test_lexical_freeze_requires_bound_review_or_adjudication(self):
        self.job['state']='lexical_pending'; self.ledger.write_text(json.dumps(self.job)+'\n'); self.claim()
        self.mutate('transition',owner='worker',target='lexical_review')
        (self.root/'output').write_text('lexicon'); hashes={'output':sha(b'lexicon')}
        with self.assertRaisesRegex(ValueError,'independent statuses'): self.mutate('transition',owner='worker',target='frozen',output_hashes=hashes)
        record={'job_id':self.job['job_id'],'kind':'adjudication','decision':'passed','input_hashes':self.job['input_hashes'],'output_hashes':hashes,'evidence':'decision','nonblocking':True,'reviewer_identity':'root'}
        (self.root/'adjudication.json').write_text(json.dumps(record)); self.mutate('status',owner='worker',kind='adjudication',decision='passed',reference='adjudication.json')
        self.mutate('transition',owner='worker',target='frozen',output_hashes=hashes)
    def test_asset_acceptance_is_revision_and_content_bound(self):
        self.job['allocated_asset_ids']=['a1']
        asset={'id':'a1','revision':1,'text':'one','status':{'mechanical':'passed','publication':'draft'}}
        (self.root/'assets.jsonl').write_text(json.dumps(asset)+'\n')
        hashes={'assets.jsonl':sha((self.root/'assets.jsonl').read_bytes())}
        folder=self.root/'production/reviews'; folder.mkdir(parents=True)
        review={'asset_id':'a1','revision':1,'content_sha256':q.content_hash(asset),'review_type':'independent_model_review','decision':'accepted_draft','independent':True,'reviewer_identity':'reviewer','reviewed_at':'2026-11-04T00:00:00Z','review_report':'report'}
        path=folder/'model-acceptance.jsonl'; path.write_text(json.dumps(review)+'\n')
        (self.root/'model.json').write_text(json.dumps({'asset_review_records':'production/reviews/model-acceptance.jsonl'}))
        statuses={'model_review':{'reference':'model.json'}}
        q.verify_asset_acceptance(self.root,self.job,statuses,hashes)
        self.job['allocated_asset_ids'].append('a2')
        with self.assertRaisesRegex(ValueError,'missing'): q.verify_asset_acceptance(self.root,self.job,statuses,hashes)
        self.job['allocated_asset_ids'].pop()
        review['decision']='changes_required'; path.write_text(json.dumps(review)+'\n')
        with self.assertRaisesRegex(ValueError,'accepted_draft'): q.verify_asset_acceptance(self.root,self.job,statuses,hashes)
        review['decision']='accepted_draft'; path.write_text(json.dumps(review)+'\n')
        asset['text']='changed'; (self.root/'assets.jsonl').write_text(json.dumps(asset)+'\n')
        with self.assertRaisesRegex(ValueError,'accepted_draft'): q.verify_asset_acceptance(self.root,self.job,statuses,hashes)
        asset['text']='one'; asset['status']['publication']='quarantined'; (self.root/'assets.jsonl').write_text(json.dumps(asset)+'\n')
        with self.assertRaisesRegex(ValueError,'quarantined'): q.verify_asset_acceptance(self.root,self.job,statuses,hashes)
    def test_blind_allowlist(self):
        text={'en':'prompt','zh':'提示'}; question={'id':'q','prompt':text,'options':[{'id':x,'text':text,'answer':'LEAK'} for x in 'ABC'],'answer':'LEAK','explanation':'LEAK','evidence_quote':'LEAK','target_dependent':True,'other':'LEAK'}
        asset={'id':'one','revision':1,'type':'reading','text':'passage','instructions':text,'payload':{'scenario':text,'questions':[question]*3,'evidence':'LEAK'},'review_refs':['LEAK'],'status':{'model_review':'LEAK'}}
        assets=[dict(asset,id=str(i)) for i in range(3)]; packet=q.blind(assets)
        self.assertNotIn('LEAK',json.dumps(packet)); self.assertEqual(packet['assets'][0]['input_content_sha256'],q.content_hash(assets[0]))
        for a in assets:
            a['type']='listening'; a['payload']['speakers']=[{'id':'S1','role':'customer','answer':'LEAK'}]; a['payload']['turns']=[{'speaker':'S1','text':'passage','answer':'LEAK'}]
        packet=q.blind(assets)
        self.assertEqual(packet['assets'][0]['turns'],[{'speaker':'S1','text':'passage'}]); self.assertNotIn('LEAK',json.dumps(packet))
        single=q.blind(assets[:1]); self.assertEqual(len(single['assets']),1); self.assertNotIn('LEAK',json.dumps(single))
        self.assertEqual(len(q.blind(assets[:2])['assets']),2)
        with self.assertRaises(ValueError): q.blind([])
        with self.assertRaises(ValueError): q.blind(assets*3)

if __name__=='__main__': unittest.main()
