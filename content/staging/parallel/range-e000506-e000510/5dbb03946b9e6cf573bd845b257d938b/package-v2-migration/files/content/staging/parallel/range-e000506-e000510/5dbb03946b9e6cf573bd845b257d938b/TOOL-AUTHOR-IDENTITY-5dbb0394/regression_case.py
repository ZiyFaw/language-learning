#!/usr/bin/env python3
"""Exercise the unchanged pinned delivery validator with disposable synthetic fixtures."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / 'production' / 'parallel'))
from test_delivery import DeliveryTests, encode

case = DeliveryTests('test_valid_incomplete')
case.setUp()
try:
    print('single_author:', case.check())
    original = case.m['frozen_author_assignments'][0]
    job = json.loads((case.pkg / 'files' / original).read_bytes())
    second = copy.deepcopy(job)
    second['worker_identity'] = 'author-two'
    second['allocated_asset_ids'] = ['a2']
    second_path = 'content/staging/parallel/a/run/author-two.json'
    case.add(second_path, 'evidence', encode(second))
    case.m['frozen_author_assignments'].append(second_path)
    errors = case.check()
    print('two_actual_authors_manifest_author_one:', errors)
    assert errors == ['author assignment identity or input pins missing: ' + second_path]
    case.m['author_identity'] = 'author-two'
    errors = case.check()
    print('two_actual_authors_manifest_author_two:', errors)
    assert errors == ['author assignment identity or input pins missing: ' + original]
    case.m['author_identity'] = 'coordinator'
    errors = case.check()
    print('two_actual_authors_manifest_coordinator:', errors)
    assert errors == ['author assignment identity or input pins missing: ' + original, 'author assignment identity or input pins missing: ' + second_path]
    case.m['author_identity'] = ['author', 'author-two']
    errors = case.check()
    print('identity_list:', errors)
    assert len(errors) == 1 and errors[0].startswith('schema: author_identity:')
    case.m['author_identity'] = 'author'
    case.m['frozen_author_assignments'] = []
    errors = case.check()
    print('incomplete_checkpoint_jobs_retained_as_evidence:', errors)
    assert errors == []
    print('PASS: synthetic fixtures only; no production acceptance')
finally:
    case.tearDown()
