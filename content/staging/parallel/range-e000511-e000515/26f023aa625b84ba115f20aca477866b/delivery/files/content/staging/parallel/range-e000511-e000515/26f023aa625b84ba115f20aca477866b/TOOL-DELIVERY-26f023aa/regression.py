#!/usr/bin/env python3
"""Synthetic reproductions using the unmodified release tools and test fixtures."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import unittest

CONTENT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(CONTENT / 'production/parallel'))
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

td = load('release_delivery_tests', CONTENT / 'production/parallel/test_delivery.py')
tp = load('release_packet_tests', CONTENT / 'tools/test_production_packets.py')
sha = lambda b: hashlib.sha256(b).hexdigest()

class Regressions(unittest.TestCase):
    def setUp(self):
        self.d = td.DeliveryTests(); self.d.setUp()
        self.p = tp.Packets(); self.p.setUp(); self.p.prepare()
    def tearDown(self):
        self.p.tearDown(); self.d.tearDown()
    def test_distinct_workers_rejected(self):
        self.assertEqual(self.d.check(), [])
        name = 'content/staging/parallel/a/run/author-2.json'
        job = json.loads((self.d.pkg/'files/content/staging/parallel/a/run/author.json').read_bytes())
        job['worker_identity'] = 'actual-second-worker'
        self.d.add(name, 'evidence', td.encode(job)); self.d.m['frozen_author_assignments'].append(name)
        self.assertEqual(self.d.check(), ['author assignment identity or input pins missing: ' + name])
    def test_real_packet_paths_rejected_at_original_location(self):
        raw = (self.p.root/'staging/REVIEW-test/assignment.json').read_bytes()
        original = 'content/staging/REVIEW-test/assignment.json'
        self.d.add(original, 'evidence', raw)
        self.assertEqual(self.d.check(), ['payload outside owned staging or pinned immutable dependency: ' + original])
        # A newly-created disposable repo copy would satisfy the code, but is not an immutable release dependency.
        self.d.write_repo(original, raw); self.d.m['dependencies'][original] = sha(raw)
        self.assertEqual(self.d.check(), [])
    def test_overlay_relocation_does_not_bind_original_packet_path(self):
        raw = (self.p.root/'staging/REVIEW-test/inputs.json').read_bytes()
        relocated = 'content/staging/parallel/a/run/staging/REVIEW-test/inputs.json'
        self.d.add(relocated, 'evidence', raw)
        name = 'content/staging/parallel/a/run/author.json'
        job = json.loads((self.d.pkg/'files'/name).read_bytes())
        job['input_hashes']['staging/REVIEW-test/inputs.json'] = sha(raw)
        self.d.m['files'] = [item for item in self.d.m['files'] if item['path'] != name]
        self.d.add(name, 'evidence', td.encode(job))
        self.assertEqual(self.d.check(), ['unbound author input: content/staging/REVIEW-test/inputs.json'])
    def test_write_set_rejects_owned_relative_path_and_symlink(self):
        with self.assertRaisesRegex(ValueError, 'directly in non-symlink'):
            tp.p.write_set(self.p.root, {'staging/parallel/a/run/REVIEW-test/file.json': b'{}'})
        link = self.p.root/'staging/LINK'; link.symlink_to(self.p.root/'staging/REVIEW-test', target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'directly in non-symlink'):
            tp.p.write_set(self.p.root, {'staging/LINK/file.json': b'{}'})

if __name__ == '__main__': unittest.main(verbosity=2)
