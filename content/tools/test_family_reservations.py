import copy
import importlib.util
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('sequence_proposal', HERE / 'validate_sequences.py')
sequence = importlib.util.module_from_spec(spec); spec.loader.exec_module(sequence)


def asset(aid, family, kind='reading', status='draft'):
    return {'id': aid, 'revision': 7, 'sense_id': 's', 'content_family_id': family,
            'type': kind, 'text': aid, 'status': {'generation': 'authored', 'publication': status}}


def edge(eid, eq, *ids):
    return {'id': eid, 'equivalence_id': eq, 'asset_ids': list(ids)}


class FamilyReservationTests(unittest.TestCase):
    def test_transitive_full_family_and_equivalence_aliases(self):
        assets = [asset('a', 'fa'), asset('b', 'fb'), asset('c', 'fb'), asset('d', 'fd'), asset('e', 'fa')]
        manifest = {'version': 'test-v1', 'edges': [edge('e1', 'eq1', 'a', 'b'), edge('e2', 'eq2', 'c', 'd')]}
        before = copy.deepcopy((assets, manifest))
        aliases, issues = sequence.resolve_families(assets, manifest)
        self.assertFalse(issues)
        self.assertEqual(len({aliases[f] for f in ('fa', 'fb', 'fd', 'eq1', 'eq2')}), 1)
        self.assertEqual((assets, manifest), before)
        # All three existing families collapse to one, including unnamed member e.
        report = sequence.check([{'id': 's'}], assets, manifest)
        reading = next(c for c in report['checks'] if c['modules'] == ['reading'])
        self.assertEqual(reading['reserved'], 1)
        self.assertFalse(report['publication_approved'])

    def test_intro_and_supplied_history_alias_exclusion(self):
        assets = [asset('intro', 'intro', 'introduction'), asset('a', 'fa'), asset('b', 'fb')]
        assets += [asset(str(i), f'f{i}') for i in range(5)]
        manifest = {'edges': [edge('e1', 'eq-intro', 'intro', 'a'), edge('e2', 'eq-prior', 'b', '0')]}
        report = sequence.check([{'id': 's'}], assets, manifest, ['eq-prior'])
        reading = next(c for c in report['checks'] if c['modules'] == ['reading'])
        self.assertEqual(reading['reserved'], 4)
        aliases, _ = sequence.resolve_families(assets, manifest)
        reserved = {r['family_id'] for r in reading['reservation']}
        self.assertNotIn(aliases['fa'], reserved)
        self.assertNotIn(aliases['fb'], reserved)

    def test_all_subsets_and_exclusive_matching_and_quarantine(self):
        assets = [asset(f'{m}{i}', f'{m}{i}', m) for m in sequence.MODULES for i in range(5 if m in ('reading', 'listening') else 1)]
        report = sequence.check([{'id': 's'}], assets)
        self.assertEqual(report['checks_count'], 15)
        self.assertTrue(report['passed'])
        self.assertEqual(max(c['required_family_slots'] for c in report['checks']), 12)
        # An overlapping cross-modality family cannot fill both slots.
        assets[-1]['content_family_id'] = assets[-2]['content_family_id']
        self.assertFalse(next(c for c in sequence.check([{'id': 's'}], assets)['checks'] if c['modules'] == ['speaking', 'writing'])['passed'])
        assets[-1]['status']['publication'] = 'quarantined'
        self.assertFalse(next(c for c in sequence.check([{'id': 's'}], assets)['checks'] if c['modules'] == ['writing'])['passed'])
        assets[-1]['status']['publication'] = 'withdrawn'
        self.assertFalse(next(c for c in sequence.check([{'id': 's'}], assets)['checks'] if c['modules'] == ['writing'])['passed'])

    def test_missing_reference_fails_even_when_slots_pass(self):
        assets = [asset(f'{m}{i}', f'{m}{i}', m) for m in sequence.MODULES for i in range(5 if m in ('reading', 'listening') else 1)]
        report = sequence.check([{'id': 's'}], assets, {'edges': [edge('bad', 'eq', 'reading0', 'missing')]})
        self.assertEqual(report['passed_count'], 15)
        self.assertFalse(report['passed'])
        self.assertEqual(report['family_resolution_issues'], [{'code': 'unresolved_edge_asset', 'edge_id': 'bad', 'asset_id': 'missing'}])

    def test_zero_assets_and_deferred(self):
        result = sequence.check([{'id': 's'}, {'id': 'deferred', 'curriculum_status': 'deferred'}], [])
        self.assertEqual(result['checks_count'], 15)
        self.assertEqual(result['passed_count'], 0)
        self.assertFalse(result['passed'])

    def test_checkpoint_and_cli_load_manifest(self):
        checkpoint = (HERE / 'checkpoint.py').read_text()
        cli = (HERE / 'validate_sequences.py').read_text()
        self.assertIn("sequence.check(senses, assets, family_links)", checkpoint)
        self.assertIn("check(read_jsonl(root / 'data/senses.jsonl'), assets, family_links)", cli)
        self.assertIn("manifests/family-links.json", checkpoint)
        self.assertIn("manifests/family-links.json", cli)

if __name__ == '__main__': unittest.main()
