import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('claims', Path(__file__).with_name('claims.py'))
claims = importlib.util.module_from_spec(spec)
spec.loader.exec_module(claims)

class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        root = Path(tmp.name); remote = root / 'remote.git'
        subprocess.run(['git', 'init', '--bare', '--quiet', str(remote)], check=True)
        self.repos = [root / 'a', root / 'b']
        for repo in self.repos:
            subprocess.run(['git', 'init', '--quiet', str(repo)], check=True)
            subprocess.run(['git', '-C', str(repo), 'remote', 'add', 'origin', str(remote)], check=True)
        for repo in self.repos:
            (repo / 'evidence.txt').write_text('handoff reviewed')
        self.owner = dict(release_id='release-1', run_id='run-1', token='a'*64)
        self.other = dict(release_id='release-2', run_id='run-2', token='b'*64)

    def update(self, repo, op, sha, **kw):
        if op == 'claim':
            name = kw.get('assignments', 'test-manifest.json')
            if name == 'test-manifest.json':
                (repo / name).write_text(json.dumps({'release_id': kw['release_id'], 'assignments': [{'assignment_id': kw['assignment_id'], 'entry_ids': kw['entry_ids']}]}))
            kw['assignments'] = name
        if op in ('recover', 'recover-lock'): kw.setdefault('recovery_evidence', 'evidence.txt')
        return claims.mutate(repo, 'origin', op, expected_sha=sha, **kw)

    def test_claim_overlap_state_and_recovery(self):
        a, b = self.repos
        self.assertIsNone(claims.read_snapshot(a)[0])
        sha, ledger = self.update(a, 'claim', None, assignment_id='one', entry_ids=['e2','e1'], **self.owner)
        claims.verify_claim(ledger, 'one', 'release-1', 'run-1', 'a'*64, 'claimed', ['e1','e2'])
        with self.assertRaises(ValueError): claims.verify_claim(ledger, 'one', 'release-1', 'run-1', 'b'*64, 'claimed', ['e1','e2'])
        with self.assertRaisesRegex(ValueError, 'overlap'): self.update(b, 'claim', sha, assignment_id='two', entry_ids=['e2'], **self.other)
        with self.assertRaisesRegex(ValueError, 'state'): self.update(a, 'transition', sha, assignment_id='one', expected_state='working', target_state='delivered', **self.owner)
        with self.assertRaisesRegex(ValueError, 'token'): self.update(a, 'release', sha, assignment_id='one', expected_state='claimed', **dict(self.owner, token='c'*64))
        sha, ledger = self.update(a, 'transition', sha, assignment_id='one', expected_state='claimed', target_state='working', **self.owner)
        with self.assertRaisesRegex(ValueError, 'stale'): self.update(b, 'claim', None, assignment_id='two', entry_ids=['e3'], **self.other)
        with self.assertRaisesRegex(ValueError, 'reason'): self.update(b, 'recover', sha, assignment_id='one', expected_state='working', reason='', **self.owner)
        sha, ledger = self.update(b, 'recover', sha, assignment_id='one', expected_state='working', reason='Owner stopped; handoff checked', **self.owner)
        self.assertEqual(ledger['claims']['one']['status'], 'released')
        sha, ledger = self.update(b, 'claim', sha, assignment_id='two', entry_ids=['e2'], **self.other)
        sha, ledger = self.update(b, 'release', sha, assignment_id='two', expected_state='claimed', **self.other)
        self.assertEqual(ledger['claims']['two']['status'], 'released')
        self.assertNotIn('a'*64, str(ledger))

    def test_concurrent_ref_updates_rejected(self):
        a, b = self.repos; original = claims._git; intervened = False
        def race(repo, *args, **kwargs):
            nonlocal intervened
            if args[0] == 'push' and not intervened:
                intervened = True
                self.update(b, 'claim', None, assignment_id='two', entry_ids=['e2'], **self.other)
            return original(repo, *args, **kwargs)
        with patch.object(claims, '_git', side_effect=race):
            with self.assertRaises(RuntimeError): self.update(a, 'claim', None, assignment_id='one', entry_ids=['e1'], **self.owner)
        self.assertEqual(list(claims.read_snapshot(a)[1]['claims']), ['two'])

    def test_init_manifest_and_limits(self):
        a, _ = self.repos
        sha, ledger = self.update(a, 'init', None)
        with self.assertRaises(ValueError): self.update(a, 'init', sha)
        (a / 'frozen.json').write_text(json.dumps({'release_id':'release-1', 'assignments':[{'assignment_id':'one', 'entry_ids':['e1','e2']}]}))
        with self.assertRaisesRegex(ValueError, 'frozen'): self.update(a, 'claim', sha, assignment_id='one', entry_ids=['e1'], assignments='frozen.json', **self.owner)
        for i in range(6):
            owner = dict(self.owner, run_id='run-'+str(i))
            sha, ledger = self.update(a, 'claim', sha, assignment_id='a'+str(i), entry_ids=['e'+str(i)], **owner)
        with self.assertRaisesRegex(ValueError, 'run already'): self.update(a, 'claim', sha, assignment_id='extra', entry_ids=['extra'], **dict(self.owner, run_id='run-0'))
        with self.assertRaisesRegex(ValueError, 'six'): self.update(a, 'claim', sha, assignment_id='extra', entry_ids=['extra'], **dict(self.owner, run_id='run-7'))

    def test_delivery_hash_authentication(self):
        a, _ = self.repos
        sha, ledger = self.update(a, 'claim', None, assignment_id='one', entry_ids=['e1'], **self.owner)
        with self.assertRaisesRegex(ValueError, 'delivery SHA'):
            self.update(a, 'transition', sha, assignment_id='one', expected_state='claimed', target_state='delivered', **self.owner)
        with self.assertRaises(ValueError):
            claims.verify_claim(ledger, 'one', 'release-1', 'run-1', None, 'claimed', ['e1'])
        sha, ledger = self.update(a, 'transition', sha, assignment_id='one', expected_state='claimed', target_state='delivered', delivery_sha256='f'*64, **self.owner)
        claims.verify_claim(ledger, 'one', 'release-1', 'run-1', None, 'delivered', ['e1'], expected_delivery_sha256='f'*64)
        with self.assertRaisesRegex(ValueError, 'delivery hash'):
            claims.verify_claim(ledger, 'one', 'release-1', 'run-1', None, 'delivered', ['e1'], expected_delivery_sha256='e'*64)
        with self.assertRaises(ValueError):
            self.update(a, 'release', sha, assignment_id='one', expected_state='delivered', **dict(self.owner, token=None))
        sha, ledger = self.update(a, 'transition', sha, assignment_id='one', expected_state='delivered', target_state='working', **self.owner)
        self.assertIsNone(ledger['claims']['one']['delivery_sha256'])
        sha, ledger = self.update(a, 'transition', sha, assignment_id='one', expected_state='working', target_state='delivered', delivery_sha256='e'*64, **self.owner)
        sha, ledger = self.update(a, 'transition', sha, assignment_id='one', expected_state='delivered', target_state='integrated', **self.owner)
        claims.verify_claim(ledger, 'one', 'release-1', 'run-1', None, 'integrated', ['e1'], expected_delivery_sha256='e'*64)

    def test_lock(self):
        a, b = self.repos
        sha, ledger = self.update(a, 'lock', None, **self.owner)
        with self.assertRaisesRegex(ValueError, 'held'): self.update(b, 'lock', sha, **self.other)
        with self.assertRaisesRegex(ValueError, 'token'): self.update(b, 'unlock', sha, **dict(self.owner, token='c'*64))
        sha, ledger = self.update(a, 'unlock', sha, **self.owner)
        self.assertEqual(ledger['integration_lock']['status'], 'released')
        sha, ledger = self.update(a, 'lock', sha, **self.owner)
        with self.assertRaisesRegex(ValueError, 'reason'): self.update(b, 'recover-lock', sha, reason='', **self.owner)
        sha, ledger = self.update(b, 'recover-lock', sha, reason='Coordinator stopped and integration verified', **self.owner)
        self.assertEqual(ledger['integration_lock']['status'], 'released')
        self.assertTrue(ledger['integration_lock']['recovery_reason'])

if __name__ == '__main__': unittest.main()
