import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('integrate_drafts', HERE / 'integrate_drafts.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.put('tools/validate.py', 'validator bytes')
        self.put('frozen.json', 'frozen bytes')
        self.asset = {'id': 'a-1', 'revision': 1, 'status': {'generation': 'authored'}, 'text': 'one'}
        self.put('staging/source.jsonl', m.encode([self.asset]))
        self.assignment = {'job_id': 'review-1', 'role': 'independent_linguistic_review', 'worker_identity': 'reviewer', 'allocated_asset_ids': ['a-1'], 'input_hashes': {'frozen.json': self.sha('frozen.json')}, 'validator_version': self.sha('tools/validate.py')}
        self.put('assignment.json', json.dumps(self.assignment))
        self.put('author.json', json.dumps({'worker_identity': 'author', 'allocated_asset_ids': ['a-1'], 'input_hashes': {'frozen.json': self.sha('frozen.json')}}))
        self.report = {'job_id': 'review-1', 'assignment_sha256': self.sha('assignment.json'), 'reviewer_identity': 'reviewer', 'review_type': 'independent_linguistic_model_review', 'author_identity': 'author', 'independent': True, 'reviewed_at': '2026-01-01T00:00:00Z', 'source_hashes': {'staging/source.jsonl': self.sha('staging/source.jsonl')}, 'assets': [{'asset_id': 'a-1', 'revision': 1, 'content_sha256': m.content_hash(self.asset), 'decision': 'accepted_draft'}]}
        self.save_report()
        self.mechanical = patch.object(m, 'mechanics'); self.check = self.mechanical.start(); self.addCleanup(self.mechanical.stop)

    def put(self, name, data):
        p = self.root / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data if isinstance(data, bytes) else data.encode())
    def sha(self, name): return hashlib.sha256((self.root / name).read_bytes()).hexdigest()
    def save_report(self): self.put('report.json', json.dumps(self.report))
    def run_tool(self, write=True): return m.run(self.root, 'report.json', 'assignment.json', ['staging/source.jsonl'], 'batches/new/assets.jsonl', write, ['author.json'])
    def refusal(self, text):
        self.save_report()
        with self.assertRaisesRegex(ValueError, text): self.run_tool()
        self.assertFalse((self.root / 'batches/new/assets.jsonl').exists())
        self.assertFalse((self.root / m.LEDGER).exists())

    def test_insert_and_idempotent(self):
        before = (self.root / 'staging/source.jsonl').read_bytes()
        result = self.run_tool(); self.assertEqual(result['inserted'], ['a-1'])
        asset = m.jsonl(self.root / 'batches/new/assets.jsonl')[0]
        self.assertEqual(asset['status'], {'generation': 'authored', 'mechanical': 'passed', 'model_review': 'passed', 'human_review': 'pending', 'publication': 'draft'})
        record = m.jsonl(self.root / m.LEDGER)[0]
        self.assertEqual((record['content_sha256'], record['reviewer_identity'], record['reviewed_at']), (m.content_hash(self.asset), 'reviewer', '2026-01-01T00:00:00Z'))
        output = [(self.root / x).read_bytes() for x in ('batches/new/assets.jsonl', m.LEDGER)]
        self.assertEqual(self.run_tool()['inserted'], [])
        self.assertEqual(output, [(self.root / x).read_bytes() for x in ('batches/new/assets.jsonl', m.LEDGER)])
        self.assertEqual(before, (self.root / 'staging/source.jsonl').read_bytes())
        self.assertEqual(self.check.call_count, 2)

    def test_wrong_hash_or_revision(self):
        for field, value in [('content_sha256', '0'*64), ('revision', 2)]:
            with self.subTest(field=field):
                old = self.report['assets'][0][field]; self.report['assets'][0][field] = value
                self.refusal('revision/content mismatch'); self.report['assets'][0][field] = old

    def test_stale_frozen_and_source(self):
        self.put('frozen.json', 'changed'); self.refusal('stale or missing')
        self.put('frozen.json', 'frozen bytes'); self.put('staging/source.jsonl', 'changed'); self.refusal('stale or missing')

    def test_duplicate_source_and_collision(self):
        self.put('staging/source.jsonl', m.encode([self.asset, self.asset])); self.report['source_hashes']['staging/source.jsonl'] = self.sha('staging/source.jsonl'); self.refusal('duplicate source')
        self.put('staging/source.jsonl', m.encode([self.asset])); self.report['source_hashes']['staging/source.jsonl'] = self.sha('staging/source.jsonl')
        conflict = copy.deepcopy(self.asset); conflict['revision'] = 2
        self.put('batches/old/assets.jsonl', m.encode([conflict])); self.refusal('collision')

    def test_missing_review_evidence(self):
        for field in ('reviewer_identity',):
            with self.subTest(field=field):
                value = self.report.pop(field); self.refusal('review|independent|reviewed_at'); self.report[field] = value
        self.report['review_type'] = 'independent_mechanical_model_review'; self.refusal('review type')

    def test_singular_and_empty(self):
        row = self.report.pop('assets')[0]; self.report.update(row); self.save_report()
        self.assertEqual(self.run_tool(False)['inserted'], ['a-1'])
        self.report['decision'] = 'changes_required'; self.refusal('no accepted')

    def test_records_and_asset_reviews(self):
        for key in ('records', 'asset_reviews', 'reviews'):
            with self.subTest(key=key):
                row = self.report.pop('assets'); self.report[key] = row
                self.report.pop('review_type', None); self.report['review_method'] = 'nonblinded_repair_recheck'
                self.save_report(); self.assertEqual(self.run_tool(False)['accepted'], ['a-1'])
                self.report['assets'] = self.report.pop(key)
        self.report['records'] = self.report['assets']; self.refusal('ambiguous')

    def test_timestamp_proxy(self):
        self.report.pop('reviewed_at'); self.save_report(); self.run_tool()
        self.assertEqual(m.jsonl(self.root / m.LEDGER)[0]['reviewed_at_source'], 'report_file_mtime')

    def test_mechanical_failure_prevents_both_writes(self):
        self.check.side_effect = ValueError('mechanical validation failed')
        self.refusal('mechanical validation failed')

    def test_failed_second_write_rolls_back(self):
        real = m.replace
        def interrupted(path, data):
            if path == self.root / m.LEDGER: raise OSError('failed')
            return real(path, data)
        with patch.object(m, 'replace', side_effect=interrupted):
            with self.assertRaises(OSError): self.run_tool()
        self.assertFalse((self.root / 'batches/new/assets.jsonl').exists())
        self.assertFalse((self.root / m.LEDGER).exists())

if __name__ == '__main__': unittest.main()
