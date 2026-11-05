#!/usr/bin/env python3
"""Disposable regression against the release-pinned helper implementations."""
import copy, hashlib, importlib.util, json, shutil, sys, tempfile
from pathlib import Path

CONTENT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(CONTENT / 'production/parallel'))
import delivery, test_delivery

def load(name, p):
    s = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
packets = load('packets', CONTENT / 'tools/production_packets.py')
sha = lambda b: hashlib.sha256(b).hexdigest()
enc = packets.encode

def case():
    pins = json.loads((HERE / 'assignment.json').read_text())['input_hashes']
    for name, expected in pins.items():
        assert sha((CONTENT / name).read_bytes()) == expected, 'stale pin: ' + name
    print('PASS all assignment input hashes match pinned bytes')
    with tempfile.TemporaryDirectory() as t:
        # The overlay is itself below the simulated run-owned prefix.
        root = Path(t) / 'repo/content/staging/parallel/a/run/overlay'
        (root / 'tools').mkdir(parents=True)
        for n in ('production_queue.py', 'validate.py'):
            shutil.copyfile(CONTENT / 'tools' / n, root / 'tools' / n)
        job = json.loads((HERE / 'assignment.json').read_text())
        base = b'fixture input\n'; (root / 'fixture').write_bytes(base)
        job.update(job_id='author-job', batch_id='author-job', worker_identity='author-one',
                   entry_ids=['e1'], sense_ids=['s1'], pattern_ids=[], pronunciation_ids=[],
                   allocated_asset_ids=['a1'], lexical_packet='fixture', input_hashes={'fixture': sha(base)},
                   validator_version=sha((root / 'tools/validate.py').read_bytes()),
                   owned_paths=['staging/author-job/'], handoff_path='staging/author-job/handoff.json')
        (root / 'author.json').write_bytes(enc(job))
        bi = {'en':'x', 'zh':'中'}
        questions = [{'id':f'q{i}', 'prompt':bi, 'options':[{'id':c,'text':bi} for c in 'ABC'], 'answer':'A'} for i in range(3)]
        asset = {'id':'a1', 'entry_id':'e1', 'sense_id':'s1', 'pattern_ids':[], 'type':'reading', 'revision':1,
                 'text':'中', 'instructions':bi, 'payload':{'scenario':bi, 'questions':questions}}
        (root / 'source.jsonl').write_bytes((json.dumps(asset, ensure_ascii=False) + '\n').encode())
        spec = {'job_id':'review-job','worker_identity':'reviewer','model':'test','reasoning_effort':'high',
                'author_jobs':{'author.json':sha((root / 'author.json').read_bytes())},
                'sources':{'source.jsonl':sha((root / 'source.jsonl').read_bytes())}}
        bad = dict(spec, job_id='parallel/a/run/review-job')
        try: packets.prepare(root, bad)
        except ValueError as e: assert str(e) == 'invalid job_id'; print('PASS nested job id rejected:', e)
        else: raise AssertionError('nested job id accepted')
        files = packets.prepare(root, spec, write=True)
        assignment = 'staging/review-job/assignment.json'
        assert set(files) == {assignment, 'staging/review-job/inputs.json'}
        env = json.loads((root / assignment).read_bytes()); blind = json.loads((root / env['lexical_packet']).read_bytes())
        a = blind['assets'][0]
        answers = {'job_id':'review-job','worker_identity':'reviewer','blind_input_sha256':env['input_hashes'][env['lexical_packet']],
                   'assets':[{'asset_id':a['asset_id'],'input_revision':a['input_revision'],'input_content_sha256':a['input_content_sha256'],
                              'answers':[{'question_id':q['id'],'answer':'A','reasoning':'fixture'} for q in a['questions']]}]}
        (root / 'staging/review-job/answers_A.json').write_bytes(enc(answers))
        result = packets.reveal(root, assignment, sha((root / assignment).read_bytes()), write=True)
        assert 'staging/review-job/phase-B-assignment.json' in result
        print('PASS unchanged prepare and reveal in disposable overlay; preserved path:', assignment)
        # The original embedded path resolves against content root, not overlay root.
        assert not (root.parents[4] / assignment).exists()
        print('PASS overlay artifact actual repo path: content/staging/parallel/a/run/overlay/' + assignment)
        try: packets.write_set(root, {'staging/parallel/a/run/file': b'x'})
        except ValueError as e: assert 'directly' in str(e); print('PASS write_set rejects nested job output:', e)
        else: raise AssertionError('nested write accepted')

    f = test_delivery.DeliveryTests(); f.setUp()
    try:
        assert f.check() == [], f.check()
        raw = 'content/staging/review-job/assignment.json'
        f.add(raw, 'evidence', b'new output')
        errors = f.check(); assert any('payload outside owned staging' in e and raw in e for e in errors), errors
        print('PASS delivery rejects new evidence at exact original path:', next(e for e in errors if raw in e))
    finally: f.tearDown()
    f = test_delivery.DeliveryTests(); f.setUp()
    try:
        assert f.check() == [], f.check()
        nested = 'content/staging/parallel/a/run/overlay/staging/review-job/inputs.json'
        f.add(nested, 'evidence', b'packet')
        # Preserve an embedded original content-relative path and its digest, as frozen evidence does.
        path = f.m['frozen_author_assignments'][0]
        original = json.loads((f.pkg / 'files' / path).read_bytes())
        original['input_hashes']['staging/review-job/inputs.json'] = sha(b'packet')
        f.m['files'] = [x for x in f.m['files'] if x['path'] != path]
        f.add(path, 'evidence', test_delivery.encode(original))
        errors = f.check(); assert any('unbound author input: content/staging/review-job/inputs.json' in e for e in errors), errors
        print('PASS owned overlay path cannot bind embedded original:', next(e for e in errors if 'unbound author input' in e))
    finally: f.tearDown()
    f = test_delivery.DeliveryTests(); f.setUp()
    try:
        assert f.check() == [], f.check()
        first = f.m['frozen_author_assignments'][0]
        second = json.loads((f.pkg / 'files' / first).read_bytes()); second['worker_identity'] = 'author-two'; second['allocated_asset_ids'] = ['a2']
        second_path = 'content/staging/parallel/a/run/author-two.json'
        f.add(second_path, 'evidence', test_delivery.encode(second)); f.m['frozen_author_assignments'].append(second_path)
        for author, rejected in [('author','author-two.json'), ('author-two','author.json')]:
            f.m['author_identity'] = author; errors = f.check()
            assert any('author assignment identity or input pins missing' in e and e.endswith(rejected) for e in errors), errors
            print('PASS manifest identity', author, 'rejects other envelope:', next(e for e in errors if 'author assignment identity' in e))
    finally: f.tearDown()

if __name__ == '__main__': case()
