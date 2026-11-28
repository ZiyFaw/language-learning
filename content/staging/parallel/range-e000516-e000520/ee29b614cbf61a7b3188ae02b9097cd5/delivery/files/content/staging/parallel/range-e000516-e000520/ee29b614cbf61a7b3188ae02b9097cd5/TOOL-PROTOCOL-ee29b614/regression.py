#!/usr/bin/env python3
"""Synthetic compatibility regression; imports unchanged pinned release fixtures and tools."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

CONTENT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).with_name('regression-output.json')
def sha(b): return hashlib.sha256(b).hexdigest()
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
sys.path.insert(0, str(CONTENT / 'production/parallel'))
d = load('delivery_tests', CONTENT / 'production/parallel/test_delivery.py')
p = load('packet_tests', CONTENT / 'tools/test_production_packets.py')
results = {}
t = d.DeliveryTests(); t.setUp()
try:
    results['single_author_control'] = t.check()
    name = 'content/staging/parallel/a/run/author2.json'
    first = json.loads((t.pkg/'files/content/staging/parallel/a/run/author.json').read_bytes())
    first['worker_identity'] = 'author-two'; first['allocated_asset_ids'] = ['a2']
    t.add(name, 'evidence', d.encode(first)); t.m['frozen_author_assignments'].append(name)
    results['distinct_authors'] = t.check()
    t.m['author_identity'] = 'author-two'
    results['choose_second_author'] = t.check()
finally: t.tearDown()

f = p.Packets(); f.setUp()
try:
    # Assign distinct, explicit synthetic identities to each original fixture envelope.
    for i, path in enumerate(list(f.jobs)):
        job = json.loads((f.root/path).read_bytes()); job['worker_identity'] = f'author-{i}'
        f.put(path, p.p.encode(job)); f.jobs[path] = sha((f.root/path).read_bytes())
    f.spec['author_jobs'] = f.jobs
    invalid = copy.deepcopy(f.spec); invalid['job_id'] = 'parallel/a/run/REVIEW-test'
    try: p.p.prepare(f.root, invalid, True)
    except ValueError as e: results['nested_job_id'] = str(e)
    else: raise AssertionError('nested job id unexpectedly accepted')
    prepared = p.p.prepare(f.root, f.spec, True)
    results['prepare_paths'] = sorted(prepared)
    assignment = 'staging/REVIEW-test/assignment.json'; blindpath = 'staging/REVIEW-test/inputs.json'
    blind = json.loads((f.root/blindpath).read_bytes())
    answer = {'job_id':'REVIEW-test', 'worker_identity':'reviewer-independent', 'blind_input_sha256':sha((f.root/blindpath).read_bytes()), 'assets':[{'asset_id':a['asset_id'], 'input_revision':a['input_revision'], 'input_content_sha256':a['input_content_sha256'], 'answers':[{'question_id':q['id'], 'answer':'A', 'reasoning':'Synthetic fixture answer'} for q in a['questions']]} for a in blind['assets']]}
    f.put('staging/REVIEW-test/answers_A.json', p.p.encode(answer))
    # Same bytes at a nested path, with original embedded references intact.
    nested = 'staging/parallel/a/run/assignment.json'; f.put(nested, (f.root/assignment).read_bytes())
    try: p.p.reveal(f.root, nested, f.ah(nested), True)
    except ValueError as e: results['nested_reveal'] = str(e)
    else: raise AssertionError('nested reveal unexpectedly accepted')
    revealed = p.p.reveal(f.root, assignment, f.ah(assignment), True)
    results['reveal_paths'] = sorted(revealed)
    # Put a real fresh packet output at its original flat path into the delivery fixture.
    t = d.DeliveryTests(); t.setUp()
    try:
        t.add('content/'+assignment, 'evidence', (f.root/assignment).read_bytes())
        results['flat_packet_payload'] = t.check()
    finally: t.tearDown()
    try: p.p.write_set(f.root, {'staging/parallel/a/run/evidence.json': b'{}'})
    except ValueError as e: results['nested_write_set'] = str(e)
    else: raise AssertionError('nested write unexpectedly accepted')
finally: f.tearDown()
assert results['single_author_control'] == []
assert results['distinct_authors'] == ['author assignment identity or input pins missing: content/staging/parallel/a/run/author2.json']
assert results['choose_second_author'] == ['author assignment identity or input pins missing: content/staging/parallel/a/run/author.json']
assert results['nested_job_id'] == 'invalid job_id'
assert results['nested_reveal'] == 'expected original Phase A assignment'
assert results['nested_write_set'] == 'output must be directly in non-symlink job staging'
assert results['flat_packet_payload'] == ['payload outside owned staging or pinned immutable dependency: content/staging/REVIEW-test/assignment.json']
output = json.dumps(results, ensure_ascii=False, indent=2) + '\n'
OUT.write_text(output, encoding='utf-8'); print(output, end='')
