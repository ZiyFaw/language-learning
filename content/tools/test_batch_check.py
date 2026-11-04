import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.append(str(ROOT / 'tools'))
spec = importlib.util.spec_from_file_location('batch_check', HERE / 'batch_check.py')
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
FIXTURE = ROOT / 'staging/AUTH-e000027-listening-001/assets.jsonl'

class BatchCheckTests(unittest.TestCase):
    def test_isolation_and_real_validator(self):
        canonical = ROOT / 'reports/mechanical.json'
        before = check.digest(canonical)
        before_asset = check.digest(FIXTURE)
        with tempfile.TemporaryDirectory() as directory:
            report = check.check(ROOT, FIXTURE)
            # Compare full validator findings with a separate real-validator invocation.
            temp = Path(directory)
            for name in ('manifests', 'schemas', 'data', 'reviews', 'batches'):
                (temp / name).symlink_to(ROOT / name, target_is_directory=True)
            subprocess.run([sys.executable, str(ROOT / 'tools/validate.py'), '--root', str(temp), '--batch', str(FIXTURE)], capture_output=True, check=False)
            actual = json.loads((temp / 'reports/mechanical.json').read_text())
            self.assertEqual(report['validator']['issues'], actual['issues'])
            self.assertEqual(report['validator']['mechanical_checks_passed'], actual['mechanical_checks_passed'])
            self.assertFalse(report['validator']['publication_approved'])
            self.assertEqual(report['validator_sha256'], check.PIN)
            self.assertEqual(report['tool_sha256'][str(HERE / 'batch_check.py')], check.digest(HERE / 'batch_check.py'))
            self.assertTrue(all(a['content_sha256'] and a['revision'] for a in report['assets']))
        self.assertEqual(before, check.digest(canonical))
        self.assertEqual(before_asset, check.digest(FIXTURE))
    def test_field_and_override_diagnostics(self):
        asset = json.loads(FIXTURE.read_text().splitlines()[0])
        asset = copy.deepcopy(asset)
        asset['instructions'] = {'zh': '我去', 'en': 'I go'}
        asset['field_annotations'] = []
        asset['annotation_overrides'] = [{'field_path':['payload','missing'], 'surface':'我去', 'occurrence':1, 'pieces':['我','去'], 'reason':'decision', 'review_reference':'pending'}]
        self.assertIn('field_path_missing', {i['code'] for i in check.field_coverage.check_assets([asset])})
        finding = check.context(asset)[0]
        self.assertEqual(finding['message'], 'unknown override field_path')
        self.assertEqual(finding['field_path'], ['payload','missing'])
    def test_name_collision_and_unresolved(self):
        a = {'id':'test', 'text':'小明', 'payload':{'named_entities':[{'surface':'小明'}]}, 'tokens':[{'surface':'小明','entry_id':'e','start':0,'end':2,'gloss':'UNRESOLVED'}]}
        self.assertEqual({x['code'] for x in check.context(a)}, {'declared_name_ranked_binding','context_unresolved'})
        self.assertEqual(a['tokens'][0]['entry_id'], 'e')
    def test_output_protection(self):
        run = subprocess.run([sys.executable, str(HERE/'batch_check.py'), '--batch', str(FIXTURE), '--job', 'TOOL-BATCH-PREFLIGHT-001', '--output', 'inputs.json'], capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn('new JSON file', run.stderr)

if __name__ == '__main__': unittest.main()
