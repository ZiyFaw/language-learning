import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module

checkpoint = load('checkpoint_test', HERE / 'checkpoint.py')
sequence = load('sequence_test', HERE / 'validate_sequences.py')
validator = load('validator_test', ROOT / 'tools/validate.py')

class ReportingTests(unittest.TestCase):
    def test_review_is_bound_to_content_and_revision_and_quarantine(self):
        asset = {'id':'a1', 'revision':1, 'text':'one', 'status':{'generation':'authored', 'publication':'draft'}}
        review = {'asset_id':'a1', 'revision':1, 'content_sha256':validator.content_hash(asset), 'review_type':'independent_model_review', 'decision':'accepted_draft', 'reviewer_identity':'reviewer', 'reviewed_at':'2026-01-01', 'review_report':'reports/review.json', 'independent':True}
        flags = lambda a: checkpoint.evidence_flags(a, set(), [], [review], [], validator)
        self.assertTrue(flags(asset)['accepted_draft'])
        self.assertFalse(flags({**asset, 'text':'changed'})['accepted_draft'])
        self.assertFalse(flags({**asset, 'revision':2})['accepted_draft'])
        self.assertFalse(flags({**asset, 'status':{'generation':'authored', 'publication':'quarantined'}})['accepted_draft'])
        self.assertFalse(checkpoint.evidence_flags(asset, {'a1'}, [], [review], [], validator)['accepted_draft'])
        legacy = [{'asset_id':'a1','revision':1,'review_kind':'independent_model_review','review_report':'r','status':'reviewed_with_remaining_editorial_requirements'}]
        result = checkpoint.evidence_flags(asset, set(), legacy, [], [], validator)
        self.assertTrue(result['legacy_model_reviewed']); self.assertFalse(result['accepted_draft'])
        self.assertFalse(result['model_reviewed'])
        self.assertTrue(flags(asset)['model_reviewed'])
        self.assertFalse(flags({**asset, 'text':'changed'})['model_reviewed'])

    def test_no_asset_sense_is_checked_and_fails(self):
        result = sequence.check([{'id':'s1','curriculum_status':'taught_draft'}, {'id':'s2','curriculum_status':'deferred'}], [])
        self.assertEqual(result['checks_count'], 15); self.assertEqual(result['passed_count'], 0); self.assertFalse(result['passed'])

    def test_checkpoint_idempotent_and_preserves_assets_and_reviews(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('data','manifests','schemas','batches','reviews'):
                shutil.copytree(ROOT / name, root / name)
            (root / 'tools').mkdir()
            for source in (ROOT / 'tools/validate.py', HERE / 'checkpoint.py', HERE / 'validate_sequences.py', HERE / 'field_coverage.py'):
                shutil.copy(source, root / 'tools' / source.name)
            def digest(paths):
                return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.is_file()}
            protected = list((root/'batches').rglob('*')) + list((root/'reviews').rglob('*'))
            before = digest(protected)
            cmd = [sys.executable, str(root/'tools/checkpoint.py'), '--root', str(root)]
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            first = digest(list((root/'reports').rglob('*')) + [root/'manifests/entry-inventory.jsonl',root/'manifests/remaining-batches.json',root/'manifests/current-asset-inventory.jsonl'])
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            self.assertEqual(before, digest(protected))
            self.assertEqual(first, digest(list((root/'reports').rglob('*')) + [root/'manifests/entry-inventory.jsonl',root/'manifests/remaining-batches.json',root/'manifests/current-asset-inventory.jsonl']))
            result = json.loads((root/'reports/checkpoint.json').read_text())
            # No exact acceptance ledger was copied into this fixture. Legacy
            # passed status labels must not become current model-review counts.
            self.assertGreater(sum(result['unverified_model_review_status_observations'].values()), 0)
            self.assertEqual(sum(result['model_reviewed'].values()), 0)
            self.assertEqual(sum(result['accepted_draft'].values()), 0)
            self.assertFalse(result['authored_scope_complete'])
            self.assertGreater(result['unresolved_sense_inventory_entries'], 0)
            entry_states = {r['id']: r.get('sense_inventory_status') for r in map(json.loads, (root/'data/lexicon.jsonl').read_text().splitlines())}
            for row in result['per_entry']:
                self.assertEqual(row['sense_inventory_resolved'], entry_states[row['entry_id']] in {'resolved','finalized','approved'})
            self.assertTrue(any(row['senses'] and not row['sense_inventory_resolved'] for row in result['per_entry']))
            strict = json.loads((root/'reports/field-coverage.json').read_text())
            self.assertEqual(strict['checker'], 'tools/field_coverage.py')
            self.assertGreater(strict['issue_count'], 0)
            self.assertFalse(json.loads((root/'reports/mechanical.json').read_text())['mechanical_checks_passed'])
            gate = json.loads((root/'reports/publication-gate.json').read_text())
            seq = json.loads((root/'reports/sequence-coverage.json').read_text())
            primary = json.loads((root/'reports/initial-cycle-coverage.json').read_text())
            self.assertEqual(primary['diagnostic'], 'initial_primary_availability')
            self.assertFalse(primary['replacement_readiness_approved'])
            self.assertNotIn('diagnostic', seq)
            self.assertEqual(gate['family_reservation_complete'], seq['passed'])
            self.assertFalse(gate['scope_complete'])

if __name__ == '__main__': unittest.main()
