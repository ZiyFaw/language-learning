"""Regressions for PR #67: truthful one-question directions and exact review pins."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import starter as s
import directions
import verify_release
from test_starter import fixture


class DirectionTests(unittest.TestCase):
    def fixture_with_instruction(self,kind,instruction):
        obj,job,semantic=fixture()
        semantic[kind]['instructions']=instruction
        field=next(f for f in semantic[kind]['field_segments'] if f['path']==['instructions','zh'])
        field['segments']=[{'surface':c,'entry_id':None,'gloss':'synthetic test annotation','pinyin':'fixture'} for c in instruction['zh'] if not c.isspace()]
        return obj,job,semantic

    def test_correct_single_question_directions_assemble(self):
        bundle=s.assemble(*fixture())
        expected={'listening':{'en':'Listen to the recording and answer the question.','zh':'听录音，回答这个问题。'},'reading':{'en':'Read the passage and answer the question.','zh':'读短文，回答这个问题。'}}
        for a in bundle['assets']:
            if a['type'] in expected:
                self.assertEqual(expected[a['type']],a['instructions'])
                self.assertEqual(1,len(a['payload']['questions']))
                self.assertEqual(['A','B','C'],[o['id'] for o in a['payload']['questions'][0]['options']])

    def test_old_three_question_directions_rejected_with_valid_annotations(self):
        old=s.read(s.ROOT/'content/production/components/receptive-directions-v1.json')
        for kind in ('listening','reading'):
            instruction=next(c['value'] for c in old['components'] if c['modality']==kind)
            with self.subTest(kind=kind),self.assertRaisesRegex(ValueError,'pinned reviewed starter component'):
                s.assemble(*self.fixture_with_instruction(kind,instruction))

    def test_bilingual_mismatch_not_accepted(self):
        candidate=directions.for_modality(s.ROOT,'listening').copy()
        candidate['en']='Listen to the recording and answer the three questions.'
        with self.assertRaisesRegex(ValueError,'pinned reviewed starter component'):
            s.assemble(*self.fixture_with_instruction('listening',candidate))

    def test_old_template_job_requires_explicit_new_job(self):
        obj,job,semantic=fixture();job['template_id']='starter-five-v1'
        with self.assertRaisesRegex(ValueError,'unknown exercise structure'):s.assemble(obj,job,semantic)

    def release_copy(self,directory):
        root=Path(directory);release=s.read(s.HERE/'release.json')
        for name in ['content/production/starter/release.json']+list(release['input_hashes']):
            dest=root/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(s.ROOT/name,dest)
        return root

    def test_stale_review_fails_even_if_file_hash_is_refreshed(self):
        with tempfile.TemporaryDirectory() as d:
            root=self.release_copy(d);path=root/'content/production/starter/receptive-directions-v1.json'
            doc=s.read(path);doc['components'][0]['value']['en']='Listen and answer three questions.'
            doc['components'][0]['content_sha256']=directions.content_hash(doc['components'][0]);path.write_bytes(s.encoded(doc))
            with self.assertRaisesRegex(ValueError,'exact-revision approval'):directions.load(root)

    def test_review_author_cannot_approve_own_component(self):
        with tempfile.TemporaryDirectory() as d:
            root=self.release_copy(d);path=root/'content/production/starter/reviews/directions-v1.json'
            doc=s.read(path);doc['reviewer_identity']='/root';path.write_bytes(s.encoded(doc))
            with self.assertRaisesRegex(ValueError,'exact-revision approval'):directions.load(root)

    def test_component_count_conflict_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root=self.release_copy(d);path=root/'content/production/starter/receptive-directions-v1.json'
            doc=s.read(path);doc['components'][0]['question_count']=3;path.write_bytes(s.encoded(doc))
            with self.assertRaisesRegex(ValueError,'reuse boundary mismatch'):directions.load(root)

    def test_template_drift_rejected_even_when_rehashed(self):
        with tempfile.TemporaryDirectory() as d:
            root=self.release_copy(d);name='content/production/starter/templates.json';path=root/name
            doc=s.read(path);doc['templates'][0]['instructions']['listening']['en']='Answer three questions.';path.write_bytes(s.encoded(doc))
            manifest=root/'content/production/starter/release.json';r=s.read(manifest);r['input_hashes'][name]=s.file_hash(path);manifest.write_bytes(s.encoded(r))
            self.assertIn('template/directions mismatch: listening',verify_release.verify(root))

    def test_allocation_and_legacy_direction_bytes_preserved(self):
        migration=s.read(s.HERE/'migration-v2.json');old=s.read(s.ROOT/migration['source_release_manifest'])
        for name,expected in migration['preserved_input_hashes'].items():
            self.assertEqual(expected,old['input_hashes'][name]);self.assertEqual(expected,s.file_hash(s.ROOT/name))
        self.assertNotEqual(s.RELEASE,s.ALLOCATION_RELEASE)


if __name__=='__main__':unittest.main()
