import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
spec = importlib.util.spec_from_file_location('packets', HERE / 'production_packets.py')
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)


def sha(data): return hashlib.sha256(data).hexdigest()


class Packets(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = Path(self.tmp.name)
        (self.root / 'tools').mkdir()
        for name in ('production_queue.py', 'validate.py'):
            shutil.copy(ROOT / 'tools' / name, self.root / 'tools' / name)
        self.q = p.module(self.root, 'production_queue')
        self.validator = sha((self.root / 'tools/validate.py').read_bytes())
        self.jobs = {}; self.sources = {}; self.assets = []
        for i in range(2):
            a = [self.asset(i * 3 + k, i) for k in range(3)]
            source = f'staging/author{i}/assets.jsonl'
            self.put(source, b''.join(json.dumps(x, ensure_ascii=False).encode() + b'\n' for x in a))
            self.sources[source] = sha((self.root/source).read_bytes()); self.assets += a
            frozen = f'production/frozen/{i}.json'; self.put(frozen, b'{}')
            job = self.envelope(i, a, frozen)
            jobpath = f'production/jobs/author{i}.json'; self.put(jobpath, p.encode(job))
            self.jobs[jobpath] = sha((self.root/jobpath).read_bytes())
        self.spec = {'job_id':'REVIEW-test', 'worker_identity':'reviewer-independent', 'model':'model', 'reasoning_effort':'high', 'author_jobs':self.jobs, 'sources':self.sources}

    def tearDown(self): self.tmp.cleanup()
    def put(self, name, data):
        f = self.root/name; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(data)
    def asset(self, n, i):
        bilingual = {'zh':'中文问题', 'en':'question'}
        return {'id':f'a{n}', 'revision':1, 'type':'reading', 'entry_id':f'e{i}', 'sense_id':f's{i}', 'pattern_ids':[f'p{i}'], 'text':'中文故事秘密', 'instructions':bilingual,
                'payload':{'scenario':bilingual, 'model':'完整中文答案', 'author_support_glosses':[{'surface':'中文','gloss':'candidate'}], 'questions':[{'id':f'q{k}', 'prompt':bilingual, 'options':[{'id':c, 'text':bilingual} for c in 'ABC'], 'answer':'SECRETKEY', 'evidence_quote':'SECRETEVIDENCE', 'explanation':'SECRETEXPLANATION'} for k in range(3)]},
                'tokens':[{'surface':'中文', 'entry_id':f'e{i}', 'gloss':'meaning'}], 'field_annotations':[{'path':['payload','model'], 'text':'完整中文答案', 'tokens':[{'surface':'完整','entry_id':'e2','gloss':'whole'}, {'surface':'中文','entry_id':'e3','gloss':'Chinese'}, {'surface':'中文','entry_id':'e3','gloss':'different sense'}]}], 'lineage':{'generator':'author'}, 'status':{'mechanical':'pending'}}
    def envelope(self, i, a, frozen):
        return {'worker_identity':f'author-worker-{i}', 'job_id':f'author{i}', 'batch_id':f'author{i}', 'role':'author', 'model':'m', 'reasoning_effort':'high', 'dataset_version':'d', 'source_manifest_version':'s', 'schema_version':'s', 'prompt_version':'p', 'validator_version':self.validator, 'input_hashes':{frozen:sha(b'{}'), 'tools/validate.py':self.validator}, 'entry_ids':[f'e{i}'], 'sense_ids':[f's{i}'], 'pattern_ids':[f'p{i}'], 'pronunciation_ids':[f'pr{i}'], 'allocated_asset_ids':[x['id'] for x in a], 'required_outputs':{'assets.jsonl':3}, 'lexical_packet':frozen, 'evidence_excerpts':[], 'allowed_vocabulary_reference':'v', 'grammar_prerequisites':[], 'scaffold_rules':'rules', 'development_examples':[], 'owned_paths':[f'staging/author{i}/'], 'validation_commands':['true'], 'explicit_exclusions':['none'], 'handoff_path':f'staging/author{i}/handoff.json', 'unresolved_issue_format':dict.fromkeys(['id','severity','affected_ids','evidence','next_action'],'x'), 'task':'author'}
    def prepare(self): return p.prepare(self.root, self.spec, True)
    def ah(self, assignment): return sha((self.root/assignment).read_bytes())
    def test_blind_tamper_reveal_and_immutable(self):
        originals = {k:(self.root/k).read_bytes() for k in self.sources}
        self.prepare(); assignment = 'staging/REVIEW-test/assignment.json'; inputs = 'staging/REVIEW-test/inputs.json'
        payload = (self.root/inputs).read_bytes()
        for secret in (b'SECRETKEY', b'SECRETEVIDENCE', b'SECRETEXPLANATION'): self.assertNotIn(secret, payload)
        env = json.loads((self.root/assignment).read_bytes()); self.q.validate_envelope(env)
        for field in ('entry_ids','sense_ids','pattern_ids','pronunciation_ids'): self.assertEqual(len(env[field]), 2)
        self.assertEqual(env['reserved_id_fields'], [])
        with self.assertRaises(FileExistsError): self.prepare()
        with self.assertRaises(FileNotFoundError): p.reveal(self.root, assignment, self.ah(assignment), True)
        blind = json.loads(payload)
        response = {'job_id':'REVIEW-test', 'worker_identity':'reviewer-independent', 'blind_input_sha256':sha(payload), 'assets':[{'asset_id':a['asset_id'], 'input_revision':a['input_revision'], 'input_content_sha256':a['input_content_sha256'], 'answers':[{'question_id':q['id'], 'answer':'A', 'reasoning':'Independent reasoning'} for q in a['questions']]} for a in blind['assets']]}
        self.put('staging/REVIEW-test/answers_A.json', b'{}')
        with self.assertRaises(ValueError): p.reveal(self.root, assignment, self.ah(assignment), True)
        self.put('staging/REVIEW-test/answers_A.json', p.encode(response))
        with self.assertRaises(ValueError): p.reveal(self.root, assignment, '0'*64, True)
        self.put(inputs, payload + b' ')
        with self.assertRaises(ValueError): p.reveal(self.root, assignment, self.ah(assignment), True)
        self.put(inputs, payload)
        p.reveal(self.root, assignment, self.ah(assignment), True)
        self.assertTrue((self.root/'staging/REVIEW-test/phase-B-inputs.json').exists())
        b = json.loads((self.root/'staging/REVIEW-test/phase-B-assignment.json').read_bytes())
        self.q.verify_hashes(self.root, b['input_hashes'])
        with self.assertRaises(FileExistsError): p.reveal(self.root, assignment, self.ah(assignment), True)
        self.assertEqual(originals, {k:(self.root/k).read_bytes() for k in self.sources})
    def test_parallel_reveal_and_recheck(self):
        self.spec['parallel_scope'] = {'assignment_id': 'wave-1', 'run_id': 'run-1'}
        self.prepare()
        prefix = 'staging/parallel/wave-1/run-1/REVIEW-test'
        assignment = prefix + '/assignment.json'
        original_hash = self.ah(assignment)
        blind_bytes = (self.root / (prefix + '/inputs.json')).read_bytes()
        blind = json.loads(blind_bytes)
        response = {'job_id':'REVIEW-test', 'worker_identity':'reviewer-independent', 'blind_input_sha256':sha(blind_bytes), 'assets':[{'asset_id':a['asset_id'], 'input_revision':a['input_revision'], 'input_content_sha256':a['input_content_sha256'], 'answers':[{'question_id':q['id'], 'answer':'A', 'reasoning':'Independent reasoning'} for q in a['questions']]} for a in blind['assets']]}
        with self.assertRaises(FileNotFoundError): p.reveal(self.root, assignment, original_hash, True, '0'*64)
        self.put(prefix + '/answers_A.json', p.encode(response))
        with self.assertRaises(ValueError): p.reveal(self.root, assignment, original_hash, True)
        with self.assertRaises(ValueError): p.reveal(self.root, assignment, original_hash, True, '0'*64)
        with self.assertRaises(ValueError): p.reveal(self.root, assignment, '0'*64, True, self.ah(prefix + '/answers_A.json'))
        new = copy.deepcopy(self.assets[:3])
        for a in new: a['revision']=2; a['lineage']['supersedes']=a['id']+'@1'; a['text'] += '新'
        source = prefix + '/repair.jsonl'; self.put(source, b''.join(json.dumps(x).encode()+b'\n' for x in new))
        sources = {source:self.ah(source)}
        with self.assertRaises(ValueError): p.recheck(self.root, assignment, original_hash, sources, self.sources, True)
        source0 = next(iter(self.sources)); before = (self.root/source0).read_bytes()
        self.put(source0, before + b' ')
        with self.assertRaises(ValueError): p.reveal(self.root, assignment, original_hash, True, self.ah(prefix + '/answers_A.json'))
        self.put(source0, before)
        self.assertFalse((self.root / (prefix + '/keys_B.json')).exists())
        p.reveal(self.root, assignment, original_hash, True, self.ah(prefix + '/answers_A.json'))
        phase_b = prefix + '/phase-B-assignment.json'
        env = json.loads((self.root/phase_b).read_bytes())
        self.q.verify_hashes(self.root, env['input_hashes'])
        self.assertEqual(env['input_hashes'][prefix + '/answers_A.json'], self.ah(prefix + '/answers_A.json'))
        p.recheck(self.root, phase_b, self.ah(phase_b), sources, self.sources, True)
        self.assertTrue((self.root / (prefix + '/recheck-1-assignment.json')).exists())
        with self.assertRaises(FileExistsError): p.reveal(self.root, assignment, original_hash, True, self.ah(prefix + '/answers_A.json'))

    def test_parallel_invalid_scope_and_symlinks(self):
        for scope in ({'assignment_id':'../bad', 'run_id':'run'}, {'assignment_id':'a/b', 'run_id':'run'}, {'assignment_id':'a'}, 'staging/parallel/a/b'):
            self.spec['parallel_scope'] = scope
            with self.assertRaises(ValueError): self.prepare()
        self.spec['parallel_scope'] = {'assignment_id':'a', 'run_id':'run'}
        (self.root/'staging/parallel').symlink_to(self.root/'staging/author0', target_is_directory=True)
        with self.assertRaises(ValueError): self.prepare()

    def test_author_identity_required_and_independent(self):
        jobpath = next(iter(self.jobs))
        job = json.loads((self.root/jobpath).read_bytes())
        for identity in (None, '', '  ', 'reviewer-independent', ' reviewer-independent '):
            altered = copy.deepcopy(job)
            if identity is None: altered.pop('worker_identity')
            else: altered['worker_identity'] = identity
            self.put(jobpath, p.encode(altered)); self.jobs[jobpath] = self.ah(jobpath)
            with self.assertRaises(ValueError): self.prepare()
        self.put(jobpath, p.encode(job)); self.jobs[jobpath] = self.ah(jobpath)
        self.prepare()

    def test_each_asset_bound_to_allocating_job_and_owned_source(self):
        source = next(iter(self.sources)); original = (self.root/source).read_bytes()
        rows = [json.loads(line) for line in original.splitlines()]
        for field, value in (('entry_id', 'e1'), ('sense_id', 's1'), ('pattern_ids', ['p1'])):
            changed = copy.deepcopy(rows); changed[0][field] = value
            self.put(source, b''.join(json.dumps(x).encode()+b'\n' for x in changed))
            self.sources[source] = self.ah(source)
            with self.assertRaises(ValueError): self.prepare()
        self.put(source, original); self.sources[source] = self.ah(source)
        outside = 'staging/other/assets.jsonl'; self.put(outside, original)
        self.sources[outside] = self.sources.pop(source)
        with self.assertRaises(ValueError): self.prepare()
        self.sources[source] = self.sources.pop(outside)
        jobpath = list(self.jobs)[1]; job = json.loads((self.root/jobpath).read_bytes())
        job['allocated_asset_ids'].append(rows[0]['id'])
        self.put(jobpath, p.encode(job)); self.jobs[jobpath] = self.ah(jobpath)
        with self.assertRaises(ValueError): self.prepare()

    def test_stale_source_and_inputs(self):
        self.put(next(iter(self.sources)), b'{}\n')
        with self.assertRaises(ValueError): self.prepare()
        self.assertFalse((self.root/'staging/REVIEW-test/inputs.json').exists())
    def test_stale_frozen_input(self):
        self.put('production/frozen/0.json', b'{"changed":true}')
        with self.assertRaises(ValueError): self.prepare()
    def test_productive_complete_chinese_and_context(self):
        for source in self.sources:
            records = [json.loads(x) for x in (self.root/source).read_text().splitlines()]
            for a in records:
                a['type'] = 'speaking'; a['payload']['model'] = '请完整保留这个中文范例。'; a['field_annotations'][0]['text'] = a['payload']['model']
            self.put(source, b''.join(json.dumps(x,ensure_ascii=False).encode()+b'\n' for x in records)); self.sources[source] = sha((self.root/source).read_bytes())
        self.prepare()
        packet = json.loads((self.root/'staging/REVIEW-test/inputs.json').read_bytes())
        for record in packet['records']:
            self.assertEqual(record['asset']['payload']['model'], '请完整保留这个中文范例。')
            field = next(f for f in record['fields'] if f['path'] == ['payload', 'model'])
            self.assertEqual(record['asset']['payload']['model'], '请完整保留这个中文范例。')
            bindings = [record['bindings'][i] for i in field['bindings']]
            self.assertEqual([b['gloss'] for b in bindings[1:]], ['Chinese', 'different sense'])
            self.assertEqual(record['source']['sha256'], self.sources[record['source']['path']])
            self.assertNotIn('author_support_glosses', record['asset']['payload'])
    def test_real_projection_text_and_sources(self):
        for name in ('staging/AUTH-e000012-speaking-001/assets.jsonl', 'staging/AUTH-e000012-reading-010/assets.jsonl'):
            file = ROOT / name
            before = file.read_bytes(); ref = {'path':name, 'sha256':sha(before)}
            assets = [json.loads(line) for line in before.splitlines()]
            for asset in assets:
                projection = p.compact(asset, self.q, ref)
                for key in ('text', 'instructions', 'grammar_prerequisites', 'grammar_exceptions', 'difficulty', 'lineage'):
                    if key in asset: self.assertEqual(projection['asset'][key], asset[key])
                expected = copy.deepcopy(asset['payload']); expected.pop('author_support_glosses', None)
                self.assertEqual(projection['asset']['payload'], expected)
                for original, field in zip(asset.get('field_annotations', []), projection['fields'][-len(asset.get('field_annotations', [])):]):
                    value = projection['asset']
                    try:
                        for part in field['path']: value = value[part]
                    except (KeyError, IndexError, TypeError): value = field.get('text')
                    self.assertEqual(field.get('text', value), original['text'])
                    selected = [projection['bindings'][i] for i in field['bindings']]
                    self.assertEqual([(x.get('surface'), x.get('entry_id'), x.get('gloss')) for x in selected], [(x.get('surface'), x.get('entry_id'), x.get('gloss')) for x in original['tokens']])
            self.assertEqual(before, file.read_bytes())
    def test_recheck_rounds_and_lineage(self):
        self.prepare(); assignment = 'staging/REVIEW-test/assignment.json'
        new = copy.deepcopy(self.assets[:3])
        for a in new: a['revision']=2; a['lineage']['supersedes']=a['id']+'@1'; a['text'] += '新'
        source = 'staging/repair/assets.jsonl'; self.put(source, b''.join(json.dumps(x,ensure_ascii=False).encode()+b'\n' for x in new))
        sources = {source:sha((self.root/source).read_bytes())}
        p.recheck(self.root, assignment, self.ah(assignment), sources, self.sources, True)
        assignment2 = 'staging/REVIEW-test/recheck-1-assignment.json'
        env = json.loads((self.root/assignment2).read_bytes()); self.q.validate_envelope(env); self.q.verify_hashes(self.root, env['input_hashes'])
        with self.assertRaises(ValueError): p.recheck(self.root, assignment2, self.ah(assignment2), sources, self.sources, True)
        new[0]['lineage']['supersedes'] = 'wrong'
        self.put('staging/repair-bad/assets.jsonl', b''.join(json.dumps(x).encode()+b'\n' for x in new))
        bad = {'staging/repair-bad/assets.jsonl':sha((self.root/'staging/repair-bad/assets.jsonl').read_bytes())}
        with self.assertRaises(ValueError): p.recheck(self.root, assignment, self.ah(assignment), bad, self.sources, True)
        for a in new: a['revision']=3; a['lineage']['supersedes']=a['id']+'@2'; a['text'] += '再'
        source2='staging/repair2/assets.jsonl'; self.put(source2,b''.join(json.dumps(x).encode()+b'\n' for x in new))
        p.recheck(self.root, assignment2, self.ah(assignment2), {source2:sha((self.root/source2).read_bytes())}, sources, True)
        self.assertTrue((self.root/'staging/REVIEW-test/recheck-2-inputs.json').exists())

if __name__ == '__main__': unittest.main()
