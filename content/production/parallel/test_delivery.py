import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import delivery


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True).encode()


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.repo = self.root / 'repo'
        self.pkg = self.root / 'package'
        self.pkg.mkdir()
        self.control = 'content/production/parallel/'
        self.write_repo('content/tools/validate.py', b'validator')
        self.write_repo('content/schemas/asset.schema.json', encode({'type': 'object'}))
        frozen = self.control + 'frozen/a.json'
        self.write_repo(frozen, encode({'assignment_id': 'a', 'entry_ids': ['e1']}))
        release = {'protocol_version': '1.0.0', 'release_id': 'r', 'input_hashes': {'content/tools/validate.py': self.digest_repo('content/tools/validate.py')}}
        assignment = {'assignment_id': 'a', 'entry_ids': ['e1'], 'frozen_assignment': frozen, 'input_hashes': {}}
        reservation = {'assignment_id': 'a', 'entry_ids': ['e1'], 'sense_ids': ['s1'], 'pattern_ids': [], 'pronunciation_ids': [], 'asset_ids': ['a1'], 'family_ids': ['f1']}
        for name, value in [('release.json', release), ('assignments.json', {'protocol_version': '1.0.0', 'release_id': 'r', 'assignments': [assignment]}), ('reservations.json', {'protocol_version': '1.0.0', 'release_id': 'r', 'reservations': [reservation]})]:
            self.write_repo(self.control + name, encode(value))
        deps = {name: self.digest_repo(name) for name in [frozen, 'content/tools/validate.py', 'content/schemas/asset.schema.json'] + [self.control + x for x in ('release.json', 'assignments.json', 'reservations.json')]}
        self.m = {'version': '1.0', 'assignment_id': 'a', 'author_identity': 'author', 'status': 'incomplete', 'dependencies': deps, 'files': [], 'lexical_deltas': dict.fromkeys(['lexicon', 'senses', 'patterns', 'pronunciations']), 'assets': None, 'annotations': [], 'family_links': None, 'reviews': [], 'lineage': [], 'mechanical_checks': [], 'sense_inventory': [{'entry_id': 'e1', 'supported_sense_ids': ['s1'], 'taught_sense_ids': ['s1'], 'deferred_senses': [], 'source_evidence': [], 'review_evidence': [], 'finalized': False}], 'progress': {'required': 13, 'authored': 0, 'mechanically_valid': 0, 'model_reviewed': 0, 'accepted_draft': 0, 'initial_primary_ready': False, 'full_reserve_ready': False}, 'blocked': [{'id':'e1','severity':'blocking','finding':'Inventory pending','next_action':'Research'}], 'remaining': ['Research'], 'restart': ['Resume research']}

        self.m.update(ownership={'release_id': 'r', 'release_commit': 'a' * 40, 'run_id': 'run', 'claim_commit': 'b' * 40, 'token_sha256': 'c' * 64}, frozen_author_assignments=[], canonical_coverage=0, family_readiness={'initial_primary': {'structurally_ready': False, 'ready': False}, 'full_reserve': {'structurally_ready': False, 'ready': False}})
        self.m['quantities'] = [{'entry_id': 'e1', 'sense_id': 's1', 'type': k, 'required': n, 'authored': 0, 'mechanically_valid': 0, 'model_reviewed': 0, 'accepted_draft': 0, 'remaining': n} for k, n in [('listening', 3), ('reading', 3), ('speaking', 3), ('writing', 3), ('introduction', 1)]]
        sense_path = 'content/staging/parallel/a/run/senses.jsonl'
        self.add(sense_path, 'lexical', encode({'id': 's1', 'entry_id': 'e1'}) + b'\n')
        self.m['lexical_deltas']['senses'] = sense_path
        freeze_path = 'content/staging/parallel/a/run/frozen/lexical.json'
        review_path = 'content/staging/parallel/a/run/frozen/review.json'
        lexical_review = {'author_job':'legacy-lex', 'procedural_independence': {'reviewer':'lex-reviewer'}, 'all_reviewed_output_hashes_match_envelope': True, 'reviewed_output_hashes': {sense_path: hashlib.sha256(encode({'id':'s1','entry_id':'e1'}) + b'\n').hexdigest()}, 'entry_decisions': [{'decision':'frozen_for_draft','frozen_sense_ids':['s1']} ]}
        legacy_job = {'job_id':'legacy-lex', 'worker_identity':'author', 'owned_paths':['content/staging/parallel/a/run/'], 'entry_ids':['e1'], 'sense_ids':['s1'], 'input_hashes':{sense_path:self.digest_payload(sense_path)}}
        self.add('content/staging/parallel/a/run/legacy-lexical.json', 'evidence', encode(legacy_job))
        self.add(review_path, 'evidence', encode(lexical_review))
        freeze = encode({'ready_sense_ids': ['s1'], 'senses.jsonl': [{'id': 's1', 'entry_id': 'e1'}], 'patterns.jsonl': [], 'review_report': review_path, 'review_sha256': hashlib.sha256(encode(lexical_review)).hexdigest()})
        self.add(freeze_path, 'evidence', freeze)
        author_path = 'content/staging/parallel/a/run/author.json'
        job = {'worker_identity': 'author', 'owned_paths':['content/staging/parallel/a/run/'], 'allocated_asset_ids': ['a1'], 'input_hashes': {freeze_path: hashlib.sha256(freeze).hexdigest()}}
        self.add(author_path, 'evidence', encode(job))
        self.m['frozen_author_assignments'].append(author_path)

    def tearDown(self):
        self.tmp.cleanup()

    def write_repo(self, name, data):
        p = self.repo / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    def digest_repo(self, name):
        return hashlib.sha256((self.repo / name).read_bytes()).hexdigest()

    def add(self, name, kind, data):
        p = self.pkg / 'files' / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        self.m['files'].append({'path': name, 'kind': kind, 'sha256': hashlib.sha256(data).hexdigest()})

    def check(self):
        (self.pkg / 'delivery.json').write_bytes(encode(self.m))
        return delivery.validate(self.pkg, self.repo)

    def replace(self, path, kind, value):
        self.m['files'] = [f for f in self.m['files'] if f['path'] != path]
        self.add(path, kind, value)

    def v11(self):
        self.m.update(version='1.1', asset_provenance=[], lexical_provenance=[])
        root = 'content/staging/parallel/a/run/'
        report_path = root + 'frozen/review.json'
        report = json.loads((self.pkg / 'files' / report_path).read_bytes())
        report['author_job'] = 'lexical'
        self.replace(report_path, 'evidence', encode(report))
        freeze_path = root + 'frozen/lexical.json'
        freeze = json.loads((self.pkg / 'files' / freeze_path).read_bytes())
        freeze['review_sha256'] = hashlib.sha256(encode(report)).hexdigest()
        self.replace(freeze_path, 'evidence', encode(freeze))
        author_path = root + 'author.json'
        job = {'job_id': 'asset-job', 'worker_identity': 'asset-author', 'owned_paths':[root], 'allocated_asset_ids': ['a1'], 'input_hashes': {freeze_path: hashlib.sha256(encode(freeze)).hexdigest()}}
        self.replace(author_path, 'evidence', encode(job))
        lexical_path = root + 'lexical-job.json'
        sense_path = self.m['lexical_deltas']['senses']
        lexjob = {'job_id': 'lexical', 'worker_identity': 'lexical-author', 'input_hashes': {sense_path: self.digest_payload(sense_path)}, 'owned_paths':[root], 'entry_ids':['e1'], 'sense_ids':['s1']}
        self.add(lexical_path, 'evidence', encode(lexjob))
        self.m['lexical_provenance'].append({'review_path': report_path, 'assignment_path': lexical_path, 'assignment_sha256': self.digest_payload(lexical_path)})
        return root

    def digest_payload(self, path):
        return hashlib.sha256((self.pkg / 'files' / path).read_bytes()).hexdigest()

    def add_asset_v11(self, root):
        asset = {'id':'a1', 'revision':1, 'entry_id':'e1', 'sense_id':'s1', 'content_family_id':'f1', 'type':'writing', 'status':{'generation':'authored'}, 'tokens':[], 'field_annotations':[]}
        path = root + 'assets.jsonl'
        self.add(path, 'asset', encode(asset) + b'\n')
        self.m['assets'] = path
        source = root + 'authored/a1.jsonl'
        self.add(source, 'evidence', encode(asset) + b'\n')
        self.m['asset_provenance'].append({'asset_id':'a1', 'revision':1, 'content_sha256':delivery.content_hash(asset), 'assignment_path':root + 'author.json', 'assignment_sha256':self.digest_payload(root + 'author.json'), 'source_path':source, 'source_sha256':self.digest_payload(source)})
        self.m['progress']['authored'] = 1
        next(q for q in self.m['quantities'] if q['type'] == 'writing')['authored'] = 1
        return asset

    def test_v11_multi_author_and_exact_bindings(self):
        root = self.v11()
        self.add_asset_v11(root)
        self.assertEqual(self.check(), [])
        self.m['asset_provenance'].append(copy.deepcopy(self.m['asset_provenance'][0]))
        self.assertTrue(any('duplicate asset provenance' in e for e in self.check()))
        self.m['asset_provenance'].clear()
        self.assertTrue(any('asset provenance missing' in e for e in self.check()))

    def test_v11_reviewer_cannot_be_lexical_or_asset_author(self):
        root = self.v11()
        asset = self.add_asset_v11(root)
        report = {'job_id':'review', 'reviewer_model':'m', 'reasoning_effort':'high', 'reviewer_identity':'lexical-author', 'assets':[{'asset_id':'a1', 'revision':1, 'content_sha256':delivery.content_hash(asset), 'decision':'changes_required'}]}
        path = root + 'asset-review.json'
        self.add(path, 'review', encode(report))
        self.m['reviews'].append(path)
        self.assertTrue(any('review is not independent' in e for e in self.check()))
        report['reviewer_identity'] = 'asset-author'
        self.replace(path, 'review', encode(report))
        self.assertTrue(any('review is not independent' in e for e in self.check()))

    def test_v11_lexical_review_must_not_review_own_work(self):
        root = self.v11()
        path = root + 'lexical-job.json'
        job = json.loads((self.pkg / 'files' / path).read_bytes())
        job['worker_identity'] = 'lex-reviewer'
        self.replace(path, 'evidence', encode(job))
        self.m['lexical_provenance'][0]['assignment_sha256'] = self.digest_payload(path)
        self.assertTrue(any('frozen lexical review lacks independent' in e for e in self.check()))

    def test_v11_repair_requires_bound_job_and_predecessor(self):
        root = self.v11()
        old = self.add_asset_v11(root)
        prior = root + 'prior.jsonl'
        self.add(prior, 'lineage', encode(old) + b'\n')
        self.m['lineage'].append(prior)
        new = dict(old, revision=2, lineage={'supersedes':'a1@1', 'predecessor_source':prior, 'predecessor_content_sha256':delivery.content_hash(old), 'repair_job_id':'repair'})
        self.replace(self.m['assets'], 'asset', encode(new) + b'\n')
        job_path = root + 'repair.json'
        job = {'job_id':'repair', 'worker_identity':'repair-author', 'owned_paths':[root], 'allocated_asset_ids':['a1'], 'input_hashes':{prior:self.digest_payload(prior)}}
        self.add(job_path, 'evidence', encode(job))
        self.m['asset_provenance'].append({'asset_id':'a1', 'revision':2, 'content_sha256':delivery.content_hash(new), 'assignment_path':job_path, 'assignment_sha256':self.digest_payload(job_path), 'source_path':self.m['assets'], 'source_sha256':self.digest_payload(self.m['assets'])})
        self.assertEqual(self.check(), [])
        report = {'job_id':'review', 'reviewer_model':'m', 'reasoning_effort':'high', 'reviewer_identity':'repair-author', 'assets':[{'asset_id':'a1', 'revision':1, 'content_sha256':delivery.content_hash(old), 'decision':'changes_required'}]}
        path = root + 'asset-review.json'
        self.add(path, 'review', encode(report))
        self.m['reviews'].append(path)
        # A reviewer of revision 1 may subsequently author revision 2.
        self.assertEqual(self.check(), [])
        report['reviewer_identity'] = 'asset-author'
        self.replace(path, 'review', encode(report))
        self.assertTrue(any('review is not independent' in e for e in self.check()))
        report['reviewer_identity'] = 'repair-author'
        report['assets'][0].update(revision=2, content_sha256=delivery.content_hash(new))
        self.replace(path, 'review', encode(report))
        self.assertTrue(any('review is not independent' in e for e in self.check()))
        self.m['asset_provenance'].pop()
        self.assertTrue(any('asset provenance missing' in e for e in self.check()))

    def test_v1_lexical_author_must_be_bound_and_independent(self):
        path = 'content/staging/parallel/a/run/legacy-lexical.json'
        job = json.loads((self.pkg / 'files' / path).read_bytes())
        job['worker_identity'] = 'lex-reviewer'
        self.replace(path, 'evidence', encode(job))
        errors = self.check()
        self.assertTrue(any('lexical provenance review is not independent' in e for e in errors), errors)
        self.assertTrue(any('v1 lexical author differs' in e for e in errors), errors)
        self.m['files'] = [f for f in self.m['files'] if f['path'] != path]
        (self.pkg / 'files' / path).unlink()
        self.assertTrue(any('v1 lexical author job missing' in e for e in self.check()))

    def test_v1_multiple_jobs_for_same_author(self):
        root = 'content/staging/parallel/a/run/'
        job = json.loads((self.pkg / 'files' / (root + 'author.json')).read_bytes())
        job['allocated_asset_ids'] = []
        self.add(root + 'second-author.json', 'evidence', encode(job))
        self.m['frozen_author_assignments'].append(root + 'second-author.json')
        self.assertEqual(self.check(), [])
        job['worker_identity'] = 'different-author'
        self.replace(root + 'second-author.json', 'evidence', encode(job))
        self.assertTrue(any('author assignment identity' in e for e in self.check()))

    def test_v11_two_asset_authors_and_independent_acceptance(self):
        root = self.v11()
        first = self.add_asset_v11(root)
        reserve_path = self.control + 'reservations.json'
        reservation = json.loads((self.repo / reserve_path).read_bytes())
        reservation['reservations'][0]['asset_ids'].append('a2')
        self.write_repo(reserve_path, encode(reservation))
        self.m['dependencies'][reserve_path] = self.digest_repo(reserve_path)
        second = dict(first, id='a2', status={'generation':'authored', 'mechanical':'passed', 'model_review':'passed', 'human_review':'pending', 'publication':'draft'})
        self.replace(self.m['assets'], 'asset', encode(first) + b'\n' + encode(second) + b'\n')
        job = json.loads((self.pkg / 'files' / (root + 'author.json')).read_bytes())
        job.update(job_id='second-job', worker_identity='second-author', allocated_asset_ids=['a2'])
        job_path = root + 'second-author.json'
        self.add(job_path, 'evidence', encode(job))
        self.m['frozen_author_assignments'].append(job_path)
        second_source = root + 'second/a2.jsonl'
        self.add(second_source, 'evidence', encode(second) + b'\n')
        binding = {'asset_id':'a2', 'revision':1, 'content_sha256':delivery.content_hash(second), 'assignment_path':job_path, 'assignment_sha256':self.digest_payload(job_path), 'source_path':second_source, 'source_sha256':self.digest_payload(second_source)}
        self.m['asset_provenance'].append(binding)
        mechanical = {'validator_sha256':self.m['dependencies']['content/tools/validate.py'], 'command':'validate', 'source':self.m['assets'], 'source_sha256':self.digest_payload(self.m['assets']), 'records':[{'asset_id':'a2','revision':1,'content_sha256':delivery.content_hash(second),'passed':True,'issues':[]}]}
        self.add(root + 'check.json', 'mechanical', encode(mechanical))
        self.m['mechanical_checks'].append(root + 'check.json')
        review_job = {'job_id':'review-job', 'worker_identity':'independent', 'model':'m', 'reasoning_effort':'high', 'allocated_asset_ids':['a2'], 'input_hashes':{second_source:self.digest_payload(second_source)}}
        self.add(root + 'review-job.json', 'evidence', encode(review_job))
        review = {'job_id':'review-job', 'reviewer_identity':'independent', 'reviewer_model':'m', 'reasoning_effort':'high', 'assignment_path':root+'review-job.json', 'assignment_sha256':self.digest_payload(root+'review-job.json'), 'assets':[{'asset_id':'a2','revision':1,'content_sha256':delivery.content_hash(second),'decision':'accepted_draft','findings':[]}]}
        self.add(root + 'review.json', 'review', encode(review))
        self.m['reviews'].append(root + 'review.json')
        self.m['progress'].update(authored=2, mechanically_valid=1, model_reviewed=1, accepted_draft=1)
        next(q for q in self.m['quantities'] if q['type'] == 'writing').update(authored=2, mechanically_valid=1, model_reviewed=1, accepted_draft=1, remaining=2)
        self.assertEqual(self.check(), [])
        review_job['input_hashes'] = {}
        self.replace(root + 'review-job.json', 'evidence', encode(review_job))
        review['assignment_sha256'] = self.digest_payload(root + 'review-job.json')
        self.replace(root + 'review.json', 'review', encode(review))
        self.assertTrue(any('reviewer assignment does not pin exact asset source' in e for e in self.check()))
        review_job['input_hashes'] = {second_source:self.digest_payload(second_source)}
        self.replace(root + 'review-job.json', 'evidence', encode(review_job))
        review['assignment_sha256'] = self.digest_payload(root + 'review-job.json')
        self.replace(root + 'review.json', 'review', encode(review))
        job['owned_paths'] = [root + 'unrelated/']
        self.replace(job_path, 'evidence', encode(job))
        binding['assignment_sha256'] = self.digest_payload(job_path)
        self.assertTrue(any('asset revision source is not bound to job ownership' in e for e in self.check()))
        job['owned_paths'] = [root]
        self.replace(job_path, 'evidence', encode(job))
        binding['assignment_sha256'] = self.digest_payload(job_path)
        binding['assignment_path'] = root + 'author.json'
        binding['assignment_sha256'] = self.digest_payload(binding['assignment_path'])
        self.assertTrue(any('allocation' in e or 'provenance job' in e for e in self.check()))
        binding['assignment_path'] = job_path
        binding['assignment_sha256'] = '0' * 64
        self.assertTrue(any('unbound revision or job' in e for e in self.check()))

    def test_v11_lexical_job_must_own_and_allocate_reviewed_output(self):
        root = self.v11()
        path = root + 'lexical-job.json'
        job = json.loads((self.pkg / 'files' / path).read_bytes())
        job['owned_paths'] = [root + 'unrelated/']
        self.replace(path, 'evidence', encode(job))
        self.m['lexical_provenance'][0]['assignment_sha256'] = self.digest_payload(path)
        self.assertTrue(any('outside bound job ownership' in e for e in self.check()))
        job['owned_paths'] = [root]
        job['sense_ids'] = ['unrelated']
        self.replace(path, 'evidence', encode(job))
        self.m['lexical_provenance'][0]['assignment_sha256'] = self.digest_payload(path)
        self.assertTrue(any('outside job allocation' in e for e in self.check()))

    def test_v11_lexical_repair_includes_original_author_and_job(self):
        root = self.v11()
        original = root + 'frozen/review.json'
        lexjob_path = root + 'lexical-job.json'
        original_output = root + 'original/senses.jsonl'
        sense_bytes = (self.pkg / 'files' / self.m['lexical_deltas']['senses']).read_bytes()
        self.add(original_output, 'evidence', sense_bytes)
        first = json.loads((self.pkg / 'files' / original).read_bytes())
        first['reviewed_output_hashes'] = {original_output:self.digest_payload(original_output)}
        self.replace(original, 'evidence', encode(first))
        lexjob = json.loads((self.pkg / 'files' / lexjob_path).read_bytes())
        lexjob['owned_paths'] = [root + 'original/']
        self.replace(lexjob_path, 'evidence', encode(lexjob))
        self.m['lexical_provenance'][0]['assignment_sha256'] = self.digest_payload(lexjob_path)

        def repair_round(number, prior, prior_output):
            output = root + f'repair-{number}/senses.jsonl'
            self.add(output, 'evidence', sense_bytes)
            report_path = root + f'frozen/repair-review-{number}.json'
            report = dict(first, repair_job_id=f'lex-repair-{number}', original_review={'path':prior, 'sha256':self.digest_payload(prior)}, reviewed_output_hashes={output:self.digest_payload(output)})
            self.add(report_path, 'evidence', encode(report))
            job = dict(lexjob, job_id=f'lex-repair-{number}', worker_identity=f'lex-repair-author-{number}', owned_paths=[root + f'repair-{number}/'], input_hashes={prior:self.digest_payload(prior), prior_output:self.digest_payload(prior_output)})
            job_path = root + f'lexical-repair-job-{number}.json'
            self.add(job_path, 'evidence', encode(job))
            self.m['lexical_provenance'].append({'review_path':report_path, 'assignment_path':job_path, 'assignment_sha256':self.digest_payload(job_path)})
            return report_path, output, job_path, job

        first_repair, output, job_path, job = repair_round(1, original, original_output)
        final_report, _, second_job_path, second_job = repair_round(2, first_repair, output)
        freeze_path = root + 'frozen/lexical.json'
        freeze = json.loads((self.pkg / 'files' / freeze_path).read_bytes())
        freeze.update(review_report=final_report, review_sha256=self.digest_payload(final_report))
        self.replace(freeze_path, 'evidence', encode(freeze))
        author_path = root + 'author.json'
        author = json.loads((self.pkg / 'files' / author_path).read_bytes())
        author['input_hashes'][freeze_path] = self.digest_payload(freeze_path)
        self.replace(author_path, 'evidence', encode(author))
        self.assertEqual(self.check(), [])
        wrong_ancestry = json.loads((self.pkg / 'files' / final_report).read_bytes())
        wrong_ancestry['author_job'] = 'unrelated-job'
        self.replace(final_report, 'evidence', encode(wrong_ancestry))
        freeze['review_sha256'] = self.digest_payload(final_report)
        self.replace(freeze_path, 'evidence', encode(freeze))
        author['input_hashes'][freeze_path] = self.digest_payload(freeze_path)
        self.replace(author_path, 'evidence', encode(author))
        self.assertTrue(any('author differs from original ancestry' in e for e in self.check()))
        wrong_ancestry['author_job'] = 'lexical'
        self.replace(final_report, 'evidence', encode(wrong_ancestry))
        freeze['review_sha256'] = self.digest_payload(final_report)
        self.replace(freeze_path, 'evidence', encode(freeze))
        author['input_hashes'][freeze_path] = self.digest_payload(freeze_path)
        self.replace(author_path, 'evidence', encode(author))
        # A later lexical reviewer cannot be an earlier repair author.
        job['worker_identity'] = 'lex-reviewer'
        self.replace(job_path, 'evidence', encode(job))
        self.m['lexical_provenance'][1]['assignment_sha256'] = self.digest_payload(job_path)
        self.assertTrue(any('lexical provenance review is not independent' in e for e in self.check()))
        job['worker_identity'] = 'lex-repair-author-1'
        self.replace(job_path, 'evidence', encode(job))
        self.m['lexical_provenance'][1]['assignment_sha256'] = self.digest_payload(job_path)
        # A repair must pin actual prior outputs, not just an unrelated report.
        second_job['input_hashes'][output] = '0' * 64
        self.replace(second_job_path, 'evidence', encode(second_job))
        self.m['lexical_provenance'][-1]['assignment_sha256'] = self.digest_payload(second_job_path)
        self.assertTrue(any('does not pin original outputs' in e for e in self.check()))
        self.m['lexical_provenance'].pop(0)
        self.assertTrue(any('incomplete lexical repair lineage' in e for e in self.check()))

    def test_valid_incomplete(self):
        self.assertEqual(self.check(), [])

    def test_valid_authored_delivery_with_exact_evidence(self):
        asset = {'id': 'a1', 'revision': 1, 'entry_id': 'e1', 'sense_id': 's1', 'content_family_id': 'f1', 'type': 'reading', 'status': {'generation': 'authored', 'mechanical': 'passed', 'model_review': 'passed', 'human_review': 'pending', 'publication': 'draft'}, 'tokens': [], 'field_annotations': []}
        path = 'content/staging/parallel/a/run/assets.jsonl'
        self.add(path, 'asset', encode(asset) + b'\n')
        self.m['assets'] = path
        report_path = 'content/staging/parallel/a/run/mechanical.json'
        mechanical = {'validator_sha256': self.m['dependencies']['content/tools/validate.py'], 'command': 'python tools/batch_check.py', 'source': path, 'source_sha256': hashlib.sha256(encode(asset) + b'\n').hexdigest(), 'records': [{'asset_id': 'a1', 'revision': 1, 'content_sha256': delivery.content_hash(asset), 'passed': True, 'issues': []}]}
        self.add(report_path, 'mechanical', encode(mechanical))
        self.m['mechanical_checks'].append(report_path)
        job_path = 'content/staging/parallel/a/run/review-job.json'
        phase_a = 'content/staging/parallel/a/run/review/answers_A.json'
        phase_b = 'content/staging/parallel/a/run/review/keys_B.json'
        blind_path = 'content/staging/parallel/a/run/review/blind.json'
        phase_b_job = 'content/staging/parallel/a/run/review/phase-B-assignment.json'
        question = {'id': 'q1', 'prompt': {'en': 'Who?'}, 'options': [{'id': 'A', 'text': {'en': 'Me'}}], 'answer': 'A'}
        asset['payload'] = {'questions': [question]}
        # Replace the source with its question-bearing version before all hashes are made.
        self.m['files'] = [f for f in self.m['files'] if f['path'] not in (path, report_path)]
        self.add(path, 'asset', encode(asset) + b'\n')
        mechanical['source_sha256'] = hashlib.sha256(encode(asset) + b'\n').hexdigest()
        mechanical['records'][0]['content_sha256'] = delivery.content_hash(asset)
        self.add(report_path, 'mechanical', encode(mechanical))
        blind = {'phase': 'blind_solve', 'assets': [{'asset_id': 'a1', 'input_revision': 1, 'input_content_sha256': delivery.content_hash(asset), 'text': asset.get('text'), 'instructions': asset.get('instructions'), 'questions': [{'id':'q1','prompt':question['prompt'],'options':question['options']}]}]}
        blind_hash = hashlib.sha256(encode(blind)).hexdigest()
        self.add(blind_path, 'evidence', encode(blind))
        job = {'job_id': 'review', 'worker_identity': 'reviewer', 'model': 'm', 'reasoning_effort':'high', 'allocated_asset_ids': ['a1'], 'lexical_packet': blind_path, 'input_hashes': {blind_path: blind_hash, path:self.digest_payload(path)}}
        self.add(job_path, 'evidence', encode(job))
        job_hash = hashlib.sha256(encode(job)).hexdigest()
        answer = {'job_id': 'review', 'worker_identity': 'reviewer', 'blind_input_sha256': blind_hash, 'assets': [{'asset_id':'a1','input_revision':1,'input_content_sha256':delivery.content_hash(asset),'answers':[{'question_id':'q1','answer':'A','reasoning':'The speaker.'}]}]}
        self.add(phase_a, 'evidence', encode(answer))
        answer_hash = hashlib.sha256(encode(answer)).hexdigest()
        keys = {'assets':[asset]}
        self.add(phase_b, 'evidence', encode(keys))
        keys_hash = hashlib.sha256(encode(keys)).hexdigest()
        bjob = {'phase':'B','job_id':'review','worker_identity':'reviewer','phase_A_sha256':answer_hash,'original_assignment_sha256':job_hash,'input_hashes':{job_path:job_hash,phase_a:answer_hash,phase_b:keys_hash}}
        self.add(phase_b_job, 'evidence', encode(bjob))
        review_path = 'content/staging/parallel/a/run/review/review.json'
        review = {'assignment_path': job_path, 'assignment_sha256': job_hash, 'phase_A_path': phase_a, 'phase_A_sha256': answer_hash, 'phase_A_unchanged': True, 'keys_B_path': phase_b, 'keys_B_sha256': keys_hash, 'phase_B_assignment_path': phase_b_job, 'phase_B_assignment_sha256': hashlib.sha256(encode(bjob)).hexdigest(), 'job_id': 'review', 'reviewer_identity': 'reviewer', 'reviewer_model': 'm', 'reasoning_effort': 'high', 'assets': [{'asset_id': 'a1', 'revision': 1, 'input_content_sha256': delivery.content_hash(asset), 'decision': 'accepted_draft', 'findings': []}]}
        self.add(review_path, 'review', encode(review))
        self.m['reviews'].append(review_path)
        self.m['progress'].update(authored=1, mechanically_valid=1, model_reviewed=1, accepted_draft=1)
        next(q for q in self.m['quantities'] if q['type'] == 'reading').update(authored=1, mechanically_valid=1, model_reviewed=1, accepted_draft=1, remaining=2)
        self.assertEqual(self.check(), [])
        def rebind_blind(packet):
            self.replace(blind_path, 'evidence', encode(packet))
            blind_digest = self.digest_payload(blind_path)
            job['input_hashes'][blind_path] = blind_digest
            self.replace(job_path, 'evidence', encode(job))
            job_digest = self.digest_payload(job_path)
            answer['blind_input_sha256'] = blind_digest
            self.replace(phase_a, 'evidence', encode(answer))
            answer_digest = self.digest_payload(phase_a)
            bjob['original_assignment_sha256'] = job_digest
            bjob['input_hashes'][job_path] = job_digest
            bjob['phase_A_sha256'] = answer_digest
            bjob['input_hashes'][phase_a] = answer_digest
            self.replace(phase_b_job, 'evidence', encode(bjob))
            review.update(assignment_sha256=job_digest, phase_A_sha256=answer_digest, phase_B_assignment_sha256=self.digest_payload(phase_b_job))
            self.replace(review_path, 'review', encode(review))
        leaked = copy.deepcopy(blind)
        leaked['answer_key'] = 'A'
        rebind_blind(leaked)
        self.assertTrue(any('blind packet contains non-learner fields' in e for e in self.check()))
        leaked = copy.deepcopy(blind)
        leaked['assets'][0]['answer_key'] = 'A'
        rebind_blind(leaked)
        self.assertTrue(any('blind asset contains non-learner fields' in e for e in self.check()))
        rebind_blind(blind)
        empty_answer = encode({})
        self.m['files'] = [f for f in self.m['files'] if f['path'] not in (phase_a, phase_b_job, review_path)]
        self.add(phase_a, 'evidence', empty_answer)
        empty_hash = hashlib.sha256(empty_answer).hexdigest()
        bjob['phase_A_sha256'] = empty_hash
        bjob['input_hashes'][phase_a] = empty_hash
        self.add(phase_b_job, 'evidence', encode(bjob))
        review['phase_A_sha256'] = empty_hash
        review['phase_B_assignment_sha256'] = hashlib.sha256(encode(bjob)).hexdigest()
        self.add(review_path, 'review', encode(review))
        errors = self.check()
        self.assertTrue(any('phase A identity' in e or 'blind solve' in e for e in errors), errors)
        review['assets'][0]['input_content_sha256'] = '0' * 64
        self.m['files'].pop()
        self.add(review_path, 'review', encode(review))
        self.assertTrue(any('current asset' in e for e in self.check()))

    def test_stale_dependency_and_payload(self):
        self.write_repo('content/tools/validate.py', b'changed')
        self.assertTrue(any('stale' in e for e in self.check()))

    def test_payload_hash_mismatch(self):
        path = 'content/staging/parallel/a/run/evidence.json'
        self.add(path, 'evidence', b'original')
        (self.pkg / 'files' / path).write_bytes(b'changed')
        self.assertTrue(any('file hash mismatch' in e for e in self.check()))

    def test_unreserved_sense_cannot_be_dropped(self):
        self.m['sense_inventory'][0]['supported_sense_ids'].append('s2')
        self.assertTrue(any('supported senses' in e for e in self.check()))

    def test_duplicate_file_and_false_readiness(self):
        self.add('content/staging/parallel/a/run/evidence.json', 'evidence', b'{}')
        self.m['files'].append(copy.deepcopy(self.m['files'][0]))
        self.assertTrue(any('duplicate file' in e for e in self.check()))
        self.m['files'].pop()
        self.m['progress']['initial_primary_ready'] = True
        self.assertTrue(any('readiness' in e for e in self.check()))

    def test_missing_predecessor_and_unsupported_acceptance(self):
        asset = {'id': 'a1', 'revision': 2, 'entry_id': 'e1', 'sense_id': 's1', 'content_family_id': 'f1', 'type': 'reading', 'status': {'generation': 'authored'}, 'tokens': [], 'field_annotations': []}
        path = 'content/staging/parallel/a/run/assets.jsonl'
        self.add(path, 'asset', encode(asset) + b'\n')
        self.m['assets'] = path
        self.m['progress']['authored'] = 1
        report = {'job_id': 'review', 'reviewer_identity': 'reviewer', 'reviewer_model': 'm', 'reasoning_effort': 'high', 'assets': [{'asset_id': 'a1', 'revision': 2, 'input_content_sha256': delivery.content_hash(asset), 'decision': 'accepted_draft'}]}
        review = 'content/staging/parallel/a/run/review/review.json'
        self.add(review, 'review', encode(report))
        self.m['reviews'].append(review)
        self.m['progress']['model_reviewed'] = 1
        self.m['progress']['accepted_draft'] = 1
        errors = self.check()
        self.assertTrue(any('lineage' in e for e in errors), errors)
        self.assertTrue(any('mechanical' in e for e in errors), errors)

    def test_reject_canonical_rewrite_and_staged_coverage(self):
        self.add('content/data/senses.jsonl', 'lexical', b'{}')
        self.assertTrue(any('outside owned staging' in e for e in self.check()))
        self.m['canonical_coverage'] = 1
        self.assertTrue(any('canonical_coverage' in e for e in self.check()))

    def test_extra_requirement_affects_counts(self):
        name = self.control + 'release.json'
        release = json.loads((self.repo / name).read_bytes())
        release['extra_requirements'] = [{'entry_id': 'e1', 'sense_id': 's1', 'type': 'reading', 'quantity': 2}]
        self.write_repo(name, encode(release))
        self.m['dependencies'][name] = self.digest_repo(name)
        self.assertTrue(any('quantity' in e or 'progress' in e for e in self.check()))
        self.m['progress']['required'] = 15
        next(q for q in self.m['quantities'] if q['type'] == 'reading').update(required=5, remaining=5)
        self.assertEqual(self.check(), [])

    def test_foreign_subpool_rejected(self):
        name = self.control + 'reservations.json'
        data = json.loads((self.repo / name).read_bytes())
        reservation = data['reservations'][0]
        reservation['entry_pools'] = [{'entry_id': 'e1', 'sense_ids': [], 'asset_ids': ['a1'], 'pattern_ids': [], 'pronunciation_ids': [], 'family_ids': ['f1']}]
        self.write_repo(name, encode(data))
        self.m['dependencies'][name] = self.digest_repo(name)
        self.assertTrue(any('subpool' in e for e in self.check()))

    def test_missing_review_and_false_publication(self):
        asset = {'id': 'a1', 'revision': 1, 'entry_id': 'e1', 'sense_id': 's1', 'content_family_id': 'f1', 'type': 'reading', 'status': {'generation': 'authored', 'model_review': 'passed', 'publication': 'published'}, 'tokens': [], 'field_annotations': []}
        name = 'content/staging/parallel/a/run/assets.jsonl'
        self.add(name, 'asset', encode(asset) + b'\n')
        self.m['assets'] = name
        self.m['progress']['authored'] = 1
        next(q for q in self.m['quantities'] if q['type'] == 'reading')['authored'] = 1
        errors = self.check()
        self.assertTrue(any('lacks accepted current review' in e for e in errors), errors)
        self.assertTrue(any('publication approval' in e for e in errors), errors)

    def test_superseded_review_does_not_accept_successor(self):
        old = {'id': 'a1', 'revision': 1, 'entry_id': 'e1', 'sense_id': 's1', 'content_family_id': 'f1', 'type': 'reading', 'status': {'generation': 'authored'}, 'tokens': [], 'field_annotations': []}
        prior_path = 'content/staging/parallel/a/run/old.jsonl'
        self.add(prior_path, 'lineage', encode(old) + b'\n')
        self.m['lineage'].append(prior_path)
        new = dict(old, revision=2, lineage={'supersedes': 'a1@1', 'predecessor_source': prior_path, 'predecessor_content_sha256': delivery.content_hash(old)})
        path = 'content/staging/parallel/a/run/assets.jsonl'
        self.add(path, 'asset', encode(new) + b'\n')
        self.m['assets'] = path
        review_path = 'content/staging/parallel/a/run/old-review.json'
        report = {'job_id': 'review', 'reviewer_identity': 'reviewer', 'reviewer_model': 'm', 'reasoning_effort': 'high', 'assets': [{'asset_id': 'a1', 'revision': 1, 'input_content_sha256': delivery.content_hash(old), 'decision': 'accepted_draft'}]}
        self.add(review_path, 'review', encode(report))
        self.m['reviews'].append(review_path)
        self.m['progress'].update(authored=1, model_reviewed=1, accepted_draft=1)
        next(q for q in self.m['quantities'] if q['type'] == 'reading').update(authored=1, model_reviewed=1, accepted_draft=1, remaining=2)
        errors = self.check()
        self.assertTrue(any('incorrect progress' in e or 'incorrect quantity' in e for e in errors), errors)

    def test_actual_asset_schema_is_enforced(self):
        schema = (Path(__file__).resolve().parents[2] / 'schemas/asset.schema.json').read_bytes()
        self.write_repo('content/schemas/asset.schema.json', schema)
        self.m['dependencies']['content/schemas/asset.schema.json'] = self.digest_repo('content/schemas/asset.schema.json')
        asset = {'id': 'a1', 'revision': 1, 'entry_id': 'e1', 'sense_id': 's1', 'content_family_id': 'f1', 'type': 'reading', 'status': {'generation': 'authored'}, 'tokens': [], 'field_annotations': []}
        path = 'content/staging/parallel/a/run/assets.jsonl'
        self.add(path, 'asset', encode(asset) + b'\n')
        self.m['assets'] = path
        self.m['progress']['authored'] = 1
        next(q for q in self.m['quantities'] if q['type'] == 'reading')['authored'] = 1
        self.assertTrue(any('asset schema' in e for e in self.check()))

    def test_missing_validator_pin_is_rejected(self):
        del self.m['dependencies']['content/tools/validate.py']
        self.assertTrue(any('validation dependency' in e for e in self.check()))

    def test_linked_families_do_not_satisfy_structural_readiness(self):
        assets = []
        for kind, count in [('reading', 3), ('listening', 3), ('speaking', 3), ('writing', 3), ('introduction', 1)]:
            assets.extend({'id': f'{kind}{i}', 'type': kind, 'sense_id': 's1', 'content_family_id': f'{kind}{i}'} for i in range(count))
        accepted = {a['id'] for a in assets}
        inventory = [{'finalized': True}]
        self.assertTrue(delivery.structurally_ready({'s1'}, inventory, assets, accepted, 3, lambda x: x))
        self.assertFalse(delivery.structurally_ready({'s1'}, inventory, assets, accepted, 3, lambda x: 'reading0' if x == 'reading1' else x))

    def test_ownership_schema_requires_full_commits(self):
        self.m['ownership']['claim_commit'] = 'bad'
        self.assertTrue(any('claim_commit' in e for e in self.check()))

    def test_path_escape_and_unlisted_payload(self):
        self.m['files'] = [{'path': '../escape', 'kind': 'evidence', 'sha256': '0' * 64}]
        self.assertTrue(self.check())
        self.m['files'] = []
        p = self.pkg / 'files' / 'unexpected'
        p.parent.mkdir(exist_ok=True)
        p.write_text('x')
        self.assertTrue(any('inventory' in e for e in self.check()))


if __name__ == '__main__':
    unittest.main()
