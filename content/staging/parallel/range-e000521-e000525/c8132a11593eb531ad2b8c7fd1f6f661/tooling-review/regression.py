#!/usr/bin/env python3
"""Reproduce path and author-identity incompatibilities using pinned code and temporary fixtures."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

CONTENT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(CONTENT / 'production/parallel'))
sys.path.insert(0, str(CONTENT / 'tools'))
import test_delivery
import production_packets

fixture = test_delivery.DeliveryTests('test_valid_incomplete')
fixture.setUp()
try:
    assert fixture.check() == [], fixture.check()
    print('baseline incomplete delivery: accepted')
    author = 'content/staging/parallel/a/run/author.json'
    job = json.loads((fixture.pkg / 'files' / author).read_bytes())
    job['worker_identity'] = 'other-real-worker'
    other = 'content/staging/parallel/a/run/author2.json'
    fixture.add(other, 'evidence', test_delivery.encode(job))
    fixture.m['frozen_author_assignments'].append(other)
    errors = fixture.check()
    assert errors == ['author assignment identity or input pins missing: ' + other], errors
    print('distinct frozen author: rejected:', errors[0])
    fixture.m['author_identity'] = 'other-real-worker'
    errors = fixture.check()
    assert 'author assignment identity or input pins missing: ' + author in errors, errors
    print('switching manifest identity: first author rejected')
    fixture.m['author_identity'] = 'author'
    fixture.m['frozen_author_assignments'].remove(other)
    fixture.m['files'] = [x for x in fixture.m['files'] if x['path'] != other]
    (fixture.pkg / 'files' / other).unlink()
    direct = 'content/staging/job/inputs.json'
    data = b'{"phase":"blind_solve"}\n'
    fixture.add(direct, 'evidence', data)
    errors = fixture.check()
    assert errors == ['payload outside owned staging or pinned immutable dependency: ' + direct], errors
    print('new original direct staging path: rejected:', errors[0])
    fixture.m['dependencies'][direct] = hashlib.sha256(data).hexdigest()
    errors = fixture.check()
    assert any('missing or unsafe file: ' + direct in e for e in errors), errors
    print('pinning absent direct path against frozen repo: rejected:', errors[0])
    fixture.write_repo(direct, data)
    assert fixture.check() == [], fixture.check()
    print('only after adding exact file to disposable repo: accepted (changes release snapshot; not a supported workaround)')
    try:
        production_packets.prepare(CONTENT, {'job_id': 'parallel/a/run/job'}, False)
        raise AssertionError('nested job unexpectedly accepted')
    except ValueError as exc:
        assert str(exc) == 'invalid job_id', exc
        print('prepare nested job: rejected:', exc)
    try:
        production_packets.write_set(fixture.root, {'staging/parallel/a/run/job/inputs.json': data})
        raise AssertionError('nested output unexpectedly accepted')
    except ValueError as exc:
        assert 'directly in non-symlink job staging' in str(exc), exc
        print('write_set nested path: rejected:', exc)
    p = subprocess.run([sys.executable, str(CONTENT / 'tools/batch_check.py'), '--root', str(fixture.root), '--batch', 'unused', '--job', 'parallel/a/run/job', '--output', 'report.json'], text=True, capture_output=True)
    assert p.returncode == 2 and '--output requires a single staging --job name' in p.stderr, (p.returncode, p.stderr)
    print('batch_check nested job: exit', p.returncode, p.stderr.strip())
finally:
    fixture.tearDown()
