import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
CONTENT = HERE.parent
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

annotate = load('proposed_annotate', HERE / 'annotate.py')
validator = load('old_validator', CONTENT / 'tools/validate.py')

def override(path, surface, pieces, occurrence=1):
    return {'field_path': path, 'surface': surface, 'occurrence': occurrence,
            'pieces': pieces, 'reason': 'author decision', 'review_reference': 'review-1'}

class AnnotationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in ('manifests', 'data', 'batch'):
            (self.root / name).mkdir()
        (self.root / 'manifests/scaffold-glosses.json').write_text('{}')
        (self.root / 'manifests/foundation.json').write_text(json.dumps({'id':'f','entry_ids':[]}))
        forms = ['甲我', '我去', '我', '去', '甲', '到', '了']
        self.lex = [{'id':str(i), 'canonical_form':f, 'frequency':{'teaching_order_rank':i+1}} for i,f in enumerate(forms)]
        (self.root / 'data/lexicon.jsonl').write_text(''.join(json.dumps(x, ensure_ascii=False)+'\n' for x in self.lex))
        self.asset = {'id':'a', 'entry_id':'0', 'text':'😀甲我去 我去', 'type':'reading', 'instructions':{},
                      'payload':{'questions':[{'prompt':{'zh':'我去'}, 'evidence_quote':'😀甲我去'}]}}
    def run_annotation(self, asset):
        path = self.root / 'batch/assets.jsonl'
        path.write_text(json.dumps(asset, ensure_ascii=False)+'\n')
        with patch.object(annotate, 'ROOT', self.root), patch.object(sys, 'argv', ['annotate', '--batch', 'batch']):
            annotate.main()
        return json.loads(path.read_text())
    def test_scoped_boundaries_utf16_and_reannotation(self):
        self.asset['annotation_overrides'] = [override(['text'], '我去', ['我','去'])]
        output = self.run_annotation(self.asset)
        self.assertEqual([t['surface'] for t in output['tokens']], ['😀','甲','我','去','我去'])
        self.assertEqual([(t['start'],t['end']) for t in output['tokens']], [(0,2),(2,3),(3,4),(4,5),(6,8)])
        self.assertEqual([t['surface'] for t in output['field_annotations'][0]['tokens']], ['我去'])
        self.assertEqual(output['payload']['questions'][0]['evidence_span'], {'start':0,'end':5})
        self.assertTrue(all(validator.utf16_slice(output['text'], t['start'], t['end']) == t['surface'] for t in output['tokens']))
        self.assertEqual(self.run_annotation(copy.deepcopy(output)), output)
    def test_field_and_occurrence(self):
        self.asset['annotation_overrides'] = [override(['text'],'我去',['我','去'],2), override(['payload','questions',0,'prompt','zh'],'我去',['我','去'])]
        output = self.run_annotation(self.asset)
        self.assertEqual([t['surface'] for t in output['tokens']], ['😀','甲我','去','我','去'])
        self.assertEqual([t['surface'] for t in output['field_annotations'][0]['tokens']], ['我','去'])
    def test_speaking_mistakes_and_corrections(self):
        self.asset['type'] = 'speaking'
        self.asset['payload']['common_mistakes'] = [{'mistake':'我去', 'correction':'到了一次', 'explanation':'English'}]
        self.asset['payload']['acceptable_patterns'] = ['English template with 我去']
        self.asset['annotation_overrides'] = [override(['payload','common_mistakes',0,'mistake'], '我去', ['我','去'])]
        output = self.run_annotation(self.asset)
        fields = {tuple(f['path']): f for f in output['field_annotations']}
        self.assertEqual([t['surface'] for t in fields[('payload','common_mistakes',0,'mistake')]['tokens']], ['我','去'])
        self.assertIn(('payload','common_mistakes',0,'correction'), fields)
        self.assertIn(('payload','acceptable_patterns',0), fields)
        # Mixed models cannot vanish from coverage or become valid by mere annotation.
        import field_coverage
        self.assertIn('mixed_model_text', {i['code'] for i in field_coverage.check_assets([output])})
    def test_invalid_overrides(self):
        good = override(['text'], '我去', ['我','去'])
        cases = [[override(['text'], '我去', ['我','去'], 3)],
                 [good, override(['text'],'甲我',['甲','我'])],
                 [override(['text'],'我去',['去','我'])],
                 [override(['payload','absent'],'我去',['我','去'])],
                 [dict(good, occurrence=True)], [dict(good, reason='')],
                 [dict(good, pieces=['我',' 去'])], [dict(good, extra=1)], 'bad']
        for case in cases:
            with self.subTest(case=case):
                asset = copy.deepcopy(self.asset); asset['annotation_overrides'] = case
                with self.assertRaises(ValueError): self.run_annotation(asset)
    def test_editorial_gloss_does_not_inherit_unrelated_source_evidence(self):
        (self.root/'manifests/scaffold-glosses.json').write_text(json.dumps({'乙':{'gloss':'unrelated candidate','source_evidence':[{'source_row':'unrelated lexical reading'}]}}))
        self.asset['text']='乙'; self.asset['payload']={'author_support_glosses':[{'surface':'乙','gloss':'contextual editorial meaning'}]}
        output=self.run_annotation(self.asset)
        gloss=output['glossed_exceptions'][0]
        self.assertEqual(gloss['gloss'],'contextual editorial meaning')
        self.assertEqual(gloss['source_evidence'],[])
        self.assertEqual(gloss['claim_type'],'editorial_gloss')
    def test_existing_schema_and_validator_accept_override(self):
        self.asset['annotation_overrides'] = [override(['text'],'我去',['我','去'])]
        output = self.run_annotation(self.asset)
        schema = json.loads((CONTENT / 'schemas/asset.schema.json').read_text())
        # Compare with/without metadata: existing validator should not add issues for it.
        without = copy.deepcopy(output); without.pop('annotation_overrides')
        args = ({x['id']:x for x in self.lex}, {}, {}, {}, schema, 'test')
        self.assertEqual(validator.validate_assets([output], *args), validator.validate_assets([without], *args))

if __name__ == '__main__': unittest.main()
