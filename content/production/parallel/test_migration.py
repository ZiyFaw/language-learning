import copy
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

import claims
import migrate_delivery
import release_compat as compat


def encode(value):
    return (json.dumps(value, sort_keys=True) + '\n').encode()


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name); self.repo = self.root / 'repo'; self.repo.mkdir()
        self.C = compat.CONTROL
        assignment = {'assignment_id': 'a', 'entry_ids': ['e1'], 'frozen_assignment': self.C+'frozen/a.json', 'input_packet': self.C+'inputs/a.json'}
        self.assignments = {'protocol_version': '1.0.0', 'release_id': 'v1', 'assignments': [assignment]}
        self.reservations = {'protocol_version': '1.0.0', 'release_id': 'v1', 'reservations': []}
        for name, value in [('assignments.json', self.assignments), ('reservations.json', self.reservations), ('frozen/a.json', assignment), ('inputs/a.json', {'original': True})]:
            self.write(self.C+name, value)
        pins = {self.C+p: self.sha(self.C+p) for p in ('assignments.json','reservations.json','frozen/a.json','inputs/a.json')}
        old = {'protocol_version': '1.0.0', 'release_id': 'v1', 'input_hashes': pins}
        self.write(self.C+'releases/v1/release.json', old)
        migration = {'version': '1.0', 'source_release_id': 'v1', 'source_release_commit': '1'*40, 'source_release_manifest': self.C+'releases/v1/release.json', 'source_release_manifest_sha256': self.sha(self.C+'releases/v1/release.json'), 'target_release_id': 'v2', 'assignment_ids': ['a'], 'preserved_input_hashes': pins}
        self.write(self.C+'migration.json', migration)
        self.release = {'protocol_version': '1.1.0', 'release_id': 'v2', 'previous_release_commit': '1'*40, 'allocation_release_id': 'v1', 'migration': self.C+'migration.json', 'input_hashes': {self.C+'migration.json': self.sha(self.C+'migration.json')}}
        self.write(self.C+'release.json', self.release)
        for name in ('delivery.py','delivery.schema.json','production_packets.py','release_compat.py'):
            self.write(self.C+name, {})
        self.remote = self.root/'remote.git'
        for args in (['git','init','--quiet',str(self.repo)], ['git','init','--bare','--quiet',str(self.remote)], ['git','-C',str(self.repo),'remote','add','origin',str(self.remote)], ['git','-C',str(self.repo),'add','.'], ['git','-C',str(self.repo),'-c','user.name=Test','-c','user.email=test@invalid','commit','-qm','fixture']):
            subprocess.run(args, check=True, capture_output=True)
        self.owner = {'release_id':'v1','run_id':'run','token':'x'*64,'assignment_id':'a','entry_ids':['e1']}

    def write(self, name, value):
        p=self.repo/name; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(encode(value))

    def sha(self, name):
        return hashlib.sha256((self.repo/name).read_bytes()).hexdigest()

    def test_explicit_controls_and_unchanged_active_claim(self):
        sha, ledger = claims.mutate(self.repo,'origin','claim',expected_sha=None,**self.owner)
        before = copy.deepcopy(ledger)
        self.assertEqual(compat.load_controls(self.repo)[-1], {'v1','v2'})
        manifest = {'assignment_id':'a','ownership':{'release_id':'v2','claim_release_id':'v1'}}
        self.assertEqual(compat.claim_release(self.repo,manifest), 'v1')
        self.assertEqual(claims.read_snapshot(self.repo), (sha,before))
        with self.assertRaisesRegex(ValueError,'already claimed'):
            claims.mutate(self.repo,'origin','claim',expected_sha=sha,**dict(self.owner,release_id='v2',run_id='other'))
        manifest['ownership']['claim_release_id']='unapproved'
        with self.assertRaisesRegex(ValueError,'unauthorized'):
            compat.claim_release(self.repo,manifest)

    def test_new_claim_uses_original_allocation_and_global_CAS(self):
        sha, ledger = claims.mutate(self.repo,'origin','claim',expected_sha=None,**dict(self.owner,release_id='v2'))
        self.assertEqual(ledger['claims']['a']['release_id'],'v2')
        with self.assertRaisesRegex(ValueError,'stale'):
            claims.mutate(self.repo,'origin','claim',expected_sha=None,**self.owner)
        with self.assertRaisesRegex(ValueError,'frozen'):
            claims.mutate(self.repo,'origin','claim',expected_sha=sha,**dict(self.owner,release_id='v2',entry_ids=['e2']))

    def test_changed_allocation_and_fabricated_succession_rejected(self):
        doc=copy.deepcopy(self.assignments);doc['assignments'][0]['entry_ids']=['e2']
        self.write(self.C+'assignments.json',doc)
        with self.assertRaisesRegex(ValueError,'hash mismatch'):
            compat.load_controls(self.repo)
        self.write(self.C+'assignments.json',self.assignments)
        migration=json.loads((self.repo/self.C/'migration.json').read_bytes())
        migration['preserved_input_hashes'][self.C+'assignments.json']='0'*64
        self.write(self.C+'migration.json',migration)
        self.release['input_hashes'][self.C+'migration.json']=self.sha(self.C+'migration.json')
        self.write(self.C+'release.json',self.release)
        with self.assertRaisesRegex(ValueError,'historical input hash'):
            compat.load_controls(self.repo)

    def test_wrapper_preserves_original_bytes_and_never_takes_ownership(self):
        sha, ledger = claims.mutate(self.repo,'origin','claim',expected_sha=None,**self.owner)
        source=self.root/'old';source.mkdir();(source/'files').mkdir()
        old={'version':'1.0','assignment_id':'a','ownership':{'release_id':'v1','release_commit':'1'*40,'run_id':'run','token_sha256':claims.token_hash('x'*64),'claim_commit':sha},'files':[],'dependencies':{self.C+'release.json':self.sha(self.C+'releases/v1/release.json')}}
        raw=encode(old);(source/'delivery.json').write_bytes(raw)
        out=self.root/'new'
        migrate_delivery.prepare(source,out,self.repo,ledger=ledger)
        new=json.loads((out/'delivery.json').read_bytes())
        self.assertEqual(new['ownership']['claim_release_id'],'v1')
        self.assertEqual(new['version'],'1.1')
        self.assertEqual(new['asset_provenance'],[])
        self.assertEqual((out/'files'/new['files'][-1]['path']).read_bytes(),raw)
        self.assertEqual((source/'delivery.json').read_bytes(),raw)
        self.assertEqual(claims.read_snapshot(self.repo),(sha,ledger))
        wrong=copy.deepcopy(ledger);wrong['claims']['a']['run_id']='other'
        with self.assertRaisesRegex(ValueError,'same active owner'):
            migrate_delivery.prepare(source,self.root/'wrong',self.repo,ledger=wrong)
        ledger['claims']['a']['status']='released'
        with self.assertRaisesRegex(ValueError,'same active owner'):
            migrate_delivery.prepare(source,self.root/'released',self.repo,ledger=ledger)


if __name__=='__main__':
    unittest.main()
