import json
import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('parallel_integrate', Path(__file__).with_name('integrate.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def enc(*records):
    return b''.join(m.encode(r) for r in records)


class MergeTests(unittest.TestCase):
    def test_append_preserves_unrelated_bytes_and_records_reconciliation(self):
        frozen = b'{ "id": "a", "v": 1 }\n'
        current = frozen + b'{"id":"other","v":2}\n'
        merged, receipt = m.merge_jsonl(frozen, current, enc({'id': 'new', 'v': 3}), ['new'])
        self.assertTrue(merged.startswith(current))
        self.assertEqual([r['id'] for r in m.rows(merged)], ['a', 'other', 'new'])
        self.assertEqual(receipt['unrelated_added_ids'], ['other'])

    def test_collision_and_unreserved_rejected(self):
        with self.assertRaisesRegex(ValueError, 'collision'):
            m.merge_jsonl(b'', enc({'id':'x'}), enc({'id':'x'}), ['x'])
        with self.assertRaisesRegex(ValueError, 'unreserved'):
            m.merge_jsonl(b'', b'', enc({'id':'x'}), ['y'])

    def test_stale_replacement_and_duplicate_ids_rejected(self):
        old = {'id':'a', 'revision':1}
        changed = {'id':'a', 'revision':2}
        with self.assertRaisesRegex(ValueError, 'stale'):
            m.merge_jsonl(enc(old), enc(changed), enc(changed), ['a'], replacements=True)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            m.merge_jsonl(b'', b'', enc(old, old), ['a'])

    def test_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(ValueError):
                m.safe_path(root, 'content/../outside')


if __name__ == '__main__':
    unittest.main()

class LexiconTests(unittest.TestCase):
    def test_owned_lexicon_merge_and_conflict(self):
        a = {'id': 'a', 'canonical_form': 'a', 'frequency': 1}
        b = {'id': 'b', 'canonical_form': 'b', 'frequency': 2}
        new = dict(a, sense_inventory_status='unresolved')
        result, receipt = m.merge_lexicon(enc(a,b), enc(a,b), enc(new), ['a'])
        self.assertEqual(m.rows(result), [new,b])
        self.assertEqual(receipt['unrelated_changed_ids'], [])
        with self.assertRaisesRegex(ValueError, 'stale'):
            m.merge_lexicon(enc(a,b), enc(dict(a, frequency=9),b), enc(new), ['a'])
        with self.assertRaisesRegex(ValueError, 'identity'):
            m.merge_lexicon(enc(a,b), enc(a,b), enc(dict(new, frequency=3)), ['a'])

class EvidenceTests(unittest.TestCase):
    def test_preserve_evidence_and_refuse_collision_and_shared_rewrites(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            pkg, out = root / 'package', root / 'out'
            name = 'content/staging/job/review.json'
            src = pkg / 'files' / name
            src.parent.mkdir(parents=True)
            src.write_bytes(b'original')
            entry = {'path': name, 'sha256': m.digest(b'original')}
            m.copy_evidence(pkg, out, [entry])
            self.assertEqual((out / name).read_bytes(), b'original')
            (out / name).write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'collision'):
                m.copy_evidence(pkg, out, [entry])
            shared = pkg / 'files/content/data/lexicon.jsonl'
            shared.parent.mkdir(parents=True)
            shared.write_bytes(b'bad')
            with self.assertRaisesRegex(ValueError, 'outside staging'):
                m.copy_evidence(pkg, out, [{'path': 'content/data/lexicon.jsonl', 'sha256': m.digest(b'bad')}])

class CandidateTests(unittest.TestCase):
    def test_lexical_candidate_uses_canonical_overlay_for_coverage(self):
        # A tiny synthetic checkpoint isolates the overlay behavior; it is not
        # a test of the real production checkpoint or editorial acceptance.
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            frozen, current, package, output = (base / x for x in ('frozen', 'current', 'package', 'out'))
            for root in (frozen, current):
                for sub in ('content/data', 'content/production/parallel', 'content/tools', 'content/reports', 'content/manifests', 'content/batches'):
                    (root / sub).mkdir(parents=True, exist_ok=True)
                (root / 'content/data/senses.jsonl').write_bytes(b'')
                (root / 'content/manifests/scope.json').write_text(json.dumps({'active_taught_entry_ids': [], 'active_taught_sense_ids': []}))
                (root / 'content/tools/field_coverage.py').write_text('def check_assets(assets): return []\n')
                for table in ('lexicon', 'patterns', 'pronunciations'):
                    (root / ('content/data/' + table + '.jsonl')).write_bytes(b'')
                release = {'release_id':'r', 'input_hashes': {'content/data/senses.jsonl': m.digest(b'')}}
                (root / 'content/production/parallel/release.json').write_text(json.dumps(release))
                reservations = {'reservations': [{'assignment_id':'a', 'entry_ids':['e'], 'sense_ids':['s'], 'pattern_ids':[], 'pronunciation_ids':[], 'asset_ids':[]}]}
                (root / 'content/production/parallel/reservations.json').write_text(json.dumps(reservations))
                (root / 'content/tools/checkpoint.py').write_text("""import json, pathlib, sys\nr=pathlib.Path(sys.argv[sys.argv.index('--root')+1])\nrows=[json.loads(x) for x in (r/'data/senses.jsonl').read_text().splitlines() if x]\n(r/'reports/checkpoint.json').write_text(json.dumps({'canonical_senses':len(rows)}))\n(r/'reports/mechanical.json').write_text(json.dumps({'issues':[]}))\nfor n in ('sequence-coverage','initial-cycle-coverage'):(r/'reports'/f'{n}.json').write_text(json.dumps({'checks':[],'family_resolution_issues':[]}))\n""")
                (root / 'content/tools/refresh_shards.py').write_text('pass\n')
            name = 'content/staging/a/senses.jsonl'
            payload = package / 'files' / name
            payload.parent.mkdir(parents=True)
            payload.write_bytes(enc({'id':'s', 'entry_id':'e'}))
            manifest = {'assignment_id':'a', 'status':'incomplete', 'dependencies':{},
                        'assets':None, 'family_links':None, 'reviews':[], 'lineage':[], 'annotations':[], 'sense_inventory':[{'entry_id':'e','taught_sense_ids':['s']}],
                        'files':[{'path':name, 'sha256':m.digest(payload.read_bytes())}],
                        'lexical_deltas': {'lexicon':None, 'senses':name, 'patterns':None, 'pronunciations':None}}
            freeze_name='content/staging/a/frozen.json'
            job_name='content/staging/a/author.json'
            freeze={'ready_sense_ids':['s'],'senses.jsonl':[{'id':'s','entry_id':'e'}], 'review_report':'content/staging/a/review.json','review_sha256':'f'*64}
            (package/'files'/freeze_name).write_text(json.dumps(freeze))
            job={'input_hashes':{freeze_name:m.digest((package/'files'/freeze_name).read_bytes())}}
            (package/'files'/job_name).write_text(json.dumps(job))
            manifest['frozen_author_assignments']=[job_name]
            (package / 'delivery.json').write_text(json.dumps(manifest))
            ledger = {'integration_lock': {'release_id':'r', 'run_id':'lock', 'token_sha256':'lock-token', 'status':'active'}}
            claims = SimpleNamespace(read_snapshot=lambda *_: ('sha', ledger), validate_snapshot=lambda _: None,
                                     token_hash=lambda token: token,
                                     verify_claim=lambda *args, **kw: None)
            delivery = SimpleNamespace(validate=lambda *_: [])
            receipt = m.prepare(frozen, current, package, output, claims=claims, delivery=delivery,
                                remote='origin', release_id='r', lock_run_id='lock', lock_token='lock-token',
                                claim_run_id='owner', claim_token='secret')
            self.assertEqual(json.loads((output / 'content/reports/checkpoint.json').read_text())['canonical_senses'], 1)
            self.assertEqual((current / 'content/data/senses.jsonl').read_bytes(), b'')
            self.assertEqual((output / name).read_bytes(), payload.read_bytes())
            self.assertEqual(receipt['kind'], 'distributed_candidate')
            # A file that exists only as retained staging evidence must not be
            # counted as part of the canonical corpus.
            manifest['lexical_deltas']['senses'] = None
            manifest['sense_inventory'][0]['taught_sense_ids'] = []
            (package / 'delivery.json').write_text(json.dumps(manifest))
            second = base / 'staging-only-out'
            m.prepare(frozen, current, package, second, claims=claims, delivery=delivery,
                      remote='origin', release_id='r', lock_run_id='lock', lock_token='lock-token',
                      claim_run_id='owner', claim_token='secret')
            self.assertEqual(json.loads((second / 'content/reports/checkpoint.json').read_text())['canonical_senses'], 0)

class AssetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.overlay, self.package = self.root / 'overlay', self.root / 'package'
        (self.overlay / 'content/batches').mkdir(parents=True)
        (self.overlay / 'content/production/reviews').mkdir(parents=True)
        (self.overlay / 'content/manifests').mkdir(parents=True)
        (self.overlay / 'content/production/reviews/model-acceptance.jsonl').write_bytes(b'')
        (self.overlay / 'content/manifests/family-links.json').write_text('{"version":"v","edges":[]}')
        self.asset = {'id':'a1', 'revision':1, 'type':'writing', 'entry_id':'e1', 'sense_id':'s1',
                      'content_family_id':'f1', 'status':{'generation':'authored'}, 'review_refs':[]}
        self.assets = 'content/staging/a/assets.jsonl'
        self.review = 'content/staging/a/review.json'
        self.write(self.assets, enc(self.asset))
        self.decision = {'asset_id':'a1', 'revision':1, 'input_content_sha256':m.content_hash(self.asset), 'decision':'accepted_draft', 'findings':[]}
        self.report = {'reviewer_identity':'reviewer', 'reviewed_at':'2026-01-01T00:00:00Z', 'assets':[self.decision]}
        self.write(self.review, json.dumps(self.report).encode())
        self.manifest = {'assignment_id':'a', 'author_identity':'author', 'assets':self.assets, 'reviews':[self.review], 'family_links':None}
        self.reservation = {'asset_ids':['a1']}

    def tearDown(self): self.temp.cleanup()

    def write(self, name, data):
        path = self.package / 'files' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def test_accepted_asset_and_evidence_preserve_history(self):
        ledger = self.overlay / 'content/production/reviews/model-acceptance.jsonl'
        ledger.write_bytes(b'{"asset_id":"historic","revision":1}\n')
        added = m.integrate_assets(self.overlay, self.package, self.manifest, self.reservation)
        self.assertEqual(set(added), {'a1'})
        self.assertEqual(added['a1']['status']['human_review'], 'pending')
        self.assertTrue(ledger.read_bytes().startswith(b'{"asset_id":"historic","revision":1}\n'))
        evidence = json.loads(ledger.read_bytes().splitlines()[-1])
        self.assertEqual(evidence['review_report'], 'staging/a/review.json')
        self.assertFalse(evidence['publication_approved'])
        with self.assertRaisesRegex(ValueError, 'colliding'):
            m.integrate_assets(self.overlay, self.package, self.manifest, self.reservation)

    def test_unaccepted_stays_staged_and_stale_review_rejected(self):
        self.decision['decision'] = 'changes_required'
        self.write(self.review, json.dumps(self.report).encode())
        self.assertEqual(m.integrate_assets(self.overlay, self.package, self.manifest, self.reservation), {})
        self.assertFalse((self.overlay / 'content/batches/parallel-a/assets.jsonl').exists())
        self.decision['decision'] = 'accepted_draft'
        self.decision['input_content_sha256'] = 'bad'
        self.write(self.review, json.dumps(self.report).encode())
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            m.integrate_assets(self.overlay, self.package, self.manifest, self.reservation)

    def test_family_requires_bound_evidence_and_canonical_members(self):
        added = m.integrate_assets(self.overlay, self.package, self.manifest, self.reservation)
        other = self.overlay / 'content/batches/other/assets.jsonl'
        other.parent.mkdir(parents=True)
        other.write_bytes(enc({'id':'a2'}))
        evidence = self.overlay / 'content/staging/a/family-review.json'
        evidence.parent.mkdir(parents=True)
        evidence.write_bytes(b'family review')
        delta = 'content/staging/a/families.json'
        edge = {'id':'edge-1', 'asset_ids':['a1','a2'], 'evidence':[{'path':'staging/a/family-review.json','report_sha256':m.digest(b'family review')}]}
        self.write(delta, json.dumps({'edges':[edge]}).encode())
        self.manifest['family_links'] = delta
        self.assertEqual(m.integrate_families(self.overlay, self.package, self.manifest, added), ['edge-1'])
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            m.integrate_families(self.overlay, self.package, self.manifest, added)

class ReconciliationTests(unittest.TestCase):
    def test_exact_receipt_chain_and_owned_conflict(self):
        receipts = [{'changes': {'content/data/senses.jsonl': {'before_sha256':'a', 'after_sha256':'b'}}},
                    {'changes': {'content/data/senses.jsonl': {'before_sha256':'b', 'after_sha256':'c'}}}]
        m.verify_reconciliation_chain('content/data/senses.jsonl', 'a', 'c', receipts)
        with self.assertRaisesRegex(ValueError, 'broken'):
            m.verify_reconciliation_chain('content/data/senses.jsonl', 'a', 'c', list(reversed(receipts)))
        with self.assertRaisesRegex(ValueError, 'missing'):
            m.verify_reconciliation_chain('content/data/senses.jsonl', 'a', 'c', receipts[:1])
        old = enc({'id':'s1','entry_id':'owned'})
        now = enc({'id':'s1','entry_id':'owned','changed':True})
        with self.assertRaisesRegex(ValueError, 'owned'):
            m.reconcile_dependency('content/data/senses.jsonl', old, now,
                {'entry_ids':['owned'], 'sense_ids':['s1']}, {'content/data/senses.jsonl'})

    def test_family_regression_and_unready_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root/'reports').mkdir()
            good = {'checks':[{'sense_id':'s','modules':['reading'],'passed':True}], 'family_resolution_issues':[]}
            bad = {'checks':[{'sense_id':'s','modules':['reading'],'passed':False}], 'family_resolution_issues':[]}
            for name in ('sequence-coverage','initial-cycle-coverage'):
                (root/'reports'/(name+'.json')).write_text(json.dumps(bad))
            with self.assertRaisesRegex(ValueError, 'regressed'):
                m.verify_family_results(root, {'sequence-coverage':good,'initial-cycle-coverage':good}, {'sense_inventory':[],'status':'incomplete'})
            with self.assertRaisesRegex(ValueError, 'lacks initial'):
                m.verify_family_results(root, {'sequence-coverage':bad,'initial-cycle-coverage':bad}, {'sense_inventory':[{'taught_sense_ids':['s']}],'status':'complete'})
