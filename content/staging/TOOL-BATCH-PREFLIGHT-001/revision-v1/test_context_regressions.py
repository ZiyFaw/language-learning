"""Declared contextual boundaries only; these examples do not prove general semantics."""
import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
spec = importlib.util.spec_from_file_location('fixture', ROOT/'tools/test_annotation.py')
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)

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

if __name__ == '__main__': unittest.main()
