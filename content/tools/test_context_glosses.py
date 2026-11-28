import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
CONTENT=HERE.parent if HERE.name=='tools' else HERE.parents[1]
sys.path.insert(0,str(CONTENT/'tools'))
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path); module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module
annotate=load('context_annotate',HERE/'annotate.py')
old=load('existing_annotation_tests',CONTENT/'tools/test_annotation.py')
old.annotate=annotate
coverage=load('existing_field_tests',CONTENT/'tools/test_field_coverage.py')

class ContextTests(old.AnnotationTests):
 def run_many(self,assets,cedict=None):
  path=self.root/'batch/assets.jsonl'; path.write_text(''.join(json.dumps(a,ensure_ascii=False)+'\n' for a in assets))
  args=['annotate','--batch','batch']+(['--cedict',str(cedict)] if cedict else [])
  with patch.object(annotate,'ROOT',self.root),patch.object(sys,'argv',args): annotate.main()
  return [json.loads(x) for x in path.read_text().splitlines()]
 def make(self,id,text,payload=None):
  return {'id':id,'entry_id':'0','text':text,'type':'reading','instructions':{},'payload':payload or {}}
 def test_T1_cache_is_never_read_or_written(self):
  path=self.root/'manifests/scaffold-glosses.json'; draft=self.make('b','一张很大开着',{'zh':'一张很大开着'})
  path.write_text(json.dumps({x:{'gloss':g} for x,g in [('一张','one card'),('很大','loud'),('开着','be open')]},ensure_ascii=False)); before=path.read_bytes()
  contaminated=self.run_many([draft]); self.assertEqual(before,path.read_bytes())
  path.unlink(); clean=self.run_many([draft]); self.assertFalse(path.exists()); self.assertEqual(contaminated,clean)
  self.assertTrue(all(t['gloss']=='UNRESOLVED' for t in clean[0]['tokens']))
 def test_T2_local_choices_are_isolated_and_deterministic(self):
  cache=self.root/'manifests/scaffold-glosses.json'; before=cache.read_bytes()
  for phrase,metadata in [('一张',{'author_support_glosses':[{'surface':'一张','gloss':'one card'}]}),('小明',{'named_entities':[{'surface':'小明','gloss':'Xiaoming'}]}),('未知词',{'author_support_glosses':[{'surface':'未知词','gloss':'UNRESOLVED'}]})]:
   a=self.make('a',phrase,metadata); b=self.make('b',phrase)
   ab={x['id']:x for x in self.run_many([a,b])}; ba={x['id']:x for x in self.run_many([b,a])}
   self.assertEqual(ab,ba); self.assertEqual(ab['b'],self.run_many([b])[0]); self.run_many([a]); self.assertEqual(ab['b'],self.run_many([b])[0])
   self.assertEqual(ab['a']['glossed_exceptions'][0]['source_evidence'],[]); self.assertEqual(ab['a']['glossed_exceptions'][0]['review'],'pending')
   self.assertEqual(before,cache.read_bytes())
 def test_T3_rows_and_digest(self):
  import gzip
  source=CONTENT/'research/lexical/snapshots/cedict-20261103.txt.gz'; data=gzip.decompress(source.read_bytes()).decode().splitlines(); parsed=annotate.parse_cedict(data); rows=parsed['景']
  self.assertEqual([r['line_number'] for r in rows],[53880,53881]); self.assertEqual([r['pinyin_numbered'] for r in rows],['Jing3','jing3']); self.assertEqual(rows[0]['source_row'],'景 景 [Jing3] /surname Jing/')
  self.assertIn('(bound form) scenery',rows[1]['glosses'])
  synth=['甲 甲 [jia3] /first/','甲 甲 [jia4] /second/']
  self.assertEqual({r['pinyin_numbered'] for r in annotate.parse_cedict(synth[::-1])['甲']},{'jia3','jia4'})
  out=self.run_many([self.make('b','景')],source)[0]; e=out['glossed_exceptions'][0]; self.assertEqual(e['gloss'],'UNRESOLVED'); self.assertEqual(e['lexical_candidates'],rows)
  bad=self.root/'bad.gz'; bad.write_bytes(b'bad'); target=self.root/'batch/assets.jsonl'; before=target.read_bytes()
  with self.assertRaises(ValueError):
   with patch.object(annotate,'ROOT',self.root),patch.object(sys,'argv',['annotate','--batch','batch','--cedict',str(bad)]):annotate.main()
  self.assertEqual(before,target.read_bytes())
 def test_T4_editorial_candidates_and_names(self):
  source=CONTENT/'research/lexical/snapshots/cedict-20261103.txt.gz'
  a=self.make('a','景小明',{'author_support_glosses':[{'surface':'景','gloss':'scene'}],'named_entities':[{'surface':'小明','gloss':'Xiaoming'}]})
  out=self.run_many([a],source)[0]; es={e['surface']:e for e in out['glossed_exceptions']}
  self.assertEqual(es['景']['source_evidence'],[]);self.assertEqual(len(es['景']['lexical_candidates']),2)
  self.assertEqual(es['小明']['review'],'pending');self.assertTrue(all(t['annotation_status']=='automatic_requires_context_review' for t in out['tokens']))
 def test_T5_presence_and_conflicts(self):
  for payload in ({'author_support_glosses':[{'surface':'乙','gloss':'x'}]}, {'author_support_glosses':[{'surface':'甲','gloss':'x'},{'surface':'甲','gloss':'y'}]}):
   a=self.make('a','甲',payload); path=self.root/'batch/assets.jsonl'; path.write_text(json.dumps(a,ensure_ascii=False)+'\n');before=path.read_bytes()
   with self.assertRaises(ValueError):
    with patch.object(annotate,'ROOT',self.root),patch.object(sys,'argv',['annotate','--batch','batch']):annotate.main()
   self.assertEqual(before,path.read_bytes())
  a=self.make('a','甲',{'zh':'乙','author_support_glosses':[{'surface':'乙','gloss':'x'}]});self.assertEqual(self.run_many([a])[0]['field_annotations'][0]['glossed_exceptions'][0]['gloss'],'x')
 def test_T6_unresolved_in_text_and_fields(self):
  a=self.make('a','乙',{'zh':'乙'});out=self.run_many([a])[0]
  self.assertEqual(out['tokens'][0]['gloss'],'UNRESOLVED');self.assertEqual(out['field_annotations'][0]['tokens'][0]['gloss'],'UNRESOLVED')
  import field_coverage
  self.assertEqual([],field_coverage.check_assets([out]))
  schema=json.loads((CONTENT/'schemas/asset.schema.json').read_text())
  issues=old.validator.validate_assets([out],{x['id']:x for x in self.lex},{},{},{},schema,'test')
  self.assertIn('unresolved_annotation',{i['code'] for i in issues})
  a['payload']['author_support_glosses']=[{'surface':'乙','gloss':'editorial'}]; out=self.run_many([a])[0]; self.assertEqual(out['glossed_exceptions'][0]['review'],'pending')
 def test_T7_overrides(self):
  self.test_scoped_boundaries_utf16_and_reannotation();self.test_field_and_occurrence();self.test_invalid_overrides()
 def test_T8_explicit_batch_and_file_isolation(self):
  other=self.root/'unrelated';other.write_bytes(b'reviewed asset');cache=self.root/'manifests/scaffold-glosses.json';before=(other.read_bytes(),cache.read_bytes())
  asset=self.make('a','乙'); first=self.run_many([asset])[0]; path=self.root/'batch/assets.jsonl'; initial=path.read_bytes()
  with patch.object(annotate,'ROOT',self.root),patch.object(sys,'argv',['annotate']):
   with self.assertRaises(SystemExit):annotate.main()
  self.assertEqual(initial,path.read_bytes());self.assertEqual(before,(other.read_bytes(),cache.read_bytes()))
  with patch.object(annotate,'ROOT',self.root),patch.object(sys,'argv',['annotate','--batch',str(path)]):annotate.main()
  self.assertEqual(initial,path.read_bytes())

if __name__=='__main__':unittest.main()
