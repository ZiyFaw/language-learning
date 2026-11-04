"""Declared contextual boundaries only; these examples do not prove general semantics."""
import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/'tools'))
spec = importlib.util.spec_from_file_location('fixture', ROOT/'tools/test_annotation.py')
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)
spec_check = importlib.util.spec_from_file_location('batch_check_candidate', Path(__file__).parent/'batch_check.py')
check = importlib.util.module_from_spec(spec_check)
spec_check.loader.exec_module(check)

class ScopedTests(fixture.AnnotationTests):
    def test_three_scoped_recipes_preserve_other_occurrence(self):
        forms = ['我去','我','去','三个人','三','个','人','说一说','说','一']
        lex = [{'id':str(i), 'canonical_form':f, 'frequency':{'teaching_order_rank':i+1}} for i,f in enumerate(forms)]
        (self.root/'data/lexicon.jsonl').write_text(''.join(json.dumps(x, ensure_ascii=False)+'\n' for x in lex))
        a = self.asset
        a.update(entry_id='0', text='我去 我去 三个人 三个人 说一说 说一说', payload={})
        a['annotation_overrides'] = [fixture.override(['text'], s, p) for s,p in [('我去',['我','去']),('三个人',['三','个','人']),('说一说',['说','一','说'])]]
        result = self.run_annotation(a)
        self.assertEqual([t['surface'] for t in result['tokens']], ['我','去','我去','三','个','人','三个人','说','一','说','说一说'])
        findings = check.boundary_candidates(result, check.field_coverage.discover_fields(result))
        self.assertEqual([(x['surface'], x['occurrence']) for x in findings], [('我去',2), ('三个人',2), ('说一说',2)])

    def test_fused_boundaries_and_unicode_field_offsets(self):
        forms = ['我去','三个人','说一说','先进']
        lex = [{'id':str(i), 'canonical_form':f, 'frequency':{'teaching_order_rank':i+1}} for i,f in enumerate(forms)]
        (self.root/'data/lexicon.jsonl').write_text(''.join(json.dumps(x, ensure_ascii=False)+'\n' for x in lex))
        a = self.asset
        a.update(entry_id='0', text='😀我去 三个人 说一说 孩子先进教室 无关',
                 payload={'prompt':{'zh':'😀我去'}, 'metadata':{'zh':'我去'}})
        result = self.run_annotation(a)
        findings = check.boundary_candidates(result, check.field_coverage.discover_fields(result))
        canonical = [x for x in findings if x['field_path'] == ['text']]
        self.assertEqual({x['surface'] for x in canonical}, {'我去','三个人','说一说','孩子先进教室'})
        first = next(x for x in canonical if x['surface'] == '我去')
        self.assertEqual(first['span_utf16'], [2,4])
        self.assertEqual(first['crossed_boundaries_utf16'], [3])
        self.assertEqual(first['crossing_token']['surface'], '我去')
        child = next(x for x in canonical if x['surface'] == '孩子先进教室')
        self.assertEqual(child['crossing_token']['surface'], '先进')
        self.assertEqual(child['candidate_pieces'], ['孩子先','进教室'])
        field = next(x for x in findings if x['field_path'] == ['payload','prompt','zh'])
        self.assertEqual(field['span_utf16'], [2,4])
        self.assertFalse(any(x['field_path'] == ['payload','metadata','zh'] for x in findings))
        self.assertFalse(any('无关' in x['surface'] for x in findings))

    def test_classroom_boundary_only_repairs_selected_occurrence(self):
        forms = ['先进','先','进']
        lex = [{'id':str(i), 'canonical_form':f, 'frequency':{'teaching_order_rank':i+1}} for i,f in enumerate(forms)]
        (self.root/'data/lexicon.jsonl').write_text(''.join(json.dumps(x, ensure_ascii=False)+'\n' for x in lex))
        a = self.asset
        a.update(entry_id='0', text='孩子先进教室 孩子先进教室', payload={})
        a['annotation_overrides'] = [fixture.override(['text'], '先进', ['先','进'])]
        result = self.run_annotation(a)
        findings = check.boundary_candidates(result, check.field_coverage.discover_fields(result))
        self.assertEqual([(x['surface'], x['occurrence']) for x in findings], [('孩子先进教室', 2)])
        self.assertEqual(findings[0]['crossing_token']['surface'], '先进')

if __name__ == '__main__': unittest.main()
