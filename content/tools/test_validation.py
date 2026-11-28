import copy
import contextlib
import io
import tempfile
import json
from pathlib import Path
import unittest
from validate import validate_assets, utf16_slice, coverage_report, validate_reusable, run

ROOT=Path(__file__).resolve().parents[1]
SCHEMA=json.loads((ROOT/'schemas/asset.schema.json').read_text())

class MutationTests(unittest.TestCase):
    def setUp(self):
        self.lex={'e1':{'id':'e1','canonical_form':'你好'}};self.senses={'s1':{'id':'s1','entry_id':'e1'}};self.patterns={'p1':{'id':'p1','sense_id':'s1'}};self.sources={'src':{'id':'src','license':'test'}}
        bilingual={'en':'What does the speaker mean?','zh':'说话人是什么意思？'}
        q={'id':'q1','prompt':bilingual,'options':[{'id':x,'text':{'en':x,'zh':x}} for x in 'ABC'],'answer':'A','explanation':bilingual,'evidence_quote':'你好。','evidence_span':{'start':0,'end':3},'target_dependent':True}
        self.asset={'id':'a-test','revision':1,'dataset_version':'v1','type':'reading','entry_id':'e1','sense_id':'s1','pattern_ids':['p1'],'content_family_id':'f-test','source_refs':['src'],'text':'你好。','instructions':bilingual,'payload':{'scenario':bilingual,'questions':[dict(q,id=f'q{i}') for i in range(3)]},'grammar_prerequisites':[],'status':{'generation':'authored','mechanical':'pending','model_review':'pending','human_review':'pending','publication':'draft'},'lineage':{'supersedes':None,'generator':'ChatGPT','prompt_version':'brief-0.1.0'},'tokens':[{'id':'t1','surface':'你好','start':0,'end':2,'entry_id':'e1','gloss':None},{'id':'t2','surface':'。','start':2,'end':3,'entry_id':None,'gloss':None}],'supporting_entry_ids':[],'glossed_exceptions':[],'difficulty':{'reference_profile_id':'foundation','han_characters':2,'estimated_seconds':None,'assumptions':['test fixture only']}}
    def check(self,a=None,publication=False):
        return validate_assets([a or self.asset],self.lex,self.senses,self.patterns,self.sources,SCHEMA,'v1',publication)
    def codes(self,a):return {x['code'] for x in self.check(a)}
    def test_valid_structural_fixture(self):self.assertEqual([],self.check())
    def test_wrong_evidence_offsets(self):
        a=copy.deepcopy(self.asset);a['payload']['questions'][0]['evidence_span']['end']=2
        self.assertIn('evidence_span',self.codes(a))
    def test_missing_target(self):
        a=copy.deepcopy(self.asset);del a['sense_id']
        self.assertIn('schema',self.codes(a));self.assertIn('unknown_sense',self.codes(a))
    def test_duplicate_ids(self):
        issues=validate_assets([self.asset,self.asset],self.lex,self.senses,self.patterns,self.sources,SCHEMA,'v1')
        self.assertIn('duplicate_asset_id',{x['code'] for x in issues})
    def test_invalid_answer(self):
        a=copy.deepcopy(self.asset);a['payload']['questions'][0]['answer']='Z'
        self.assertIn('invalid_answer',self.codes(a))
    def test_unknown_references(self):
        a=copy.deepcopy(self.asset);a['source_refs']=['missing'];a['pattern_ids']=['missing'];a['supporting_entry_ids']=['missing']
        self.assertTrue({'unknown_source','unknown_pattern','unknown_support_entry'}<=self.codes(a))
    def test_token_offset(self):
        a=copy.deepcopy(self.asset);a['tokens'][0]['end']=100
        self.assertIn('token_offset',self.codes(a))
    def test_surrogate_boundaries(self):
        self.assertEqual('😀',utf16_slice('你😀好',1,3))
        for start,end in [(1,2),(2,3),(-1,2),(0,5),(2,1)]:
            with self.assertRaises(ValueError):utf16_slice('你😀好',start,end)
    def test_publication_rejects_draft(self):
        self.assertIn('human_review_required',{x['code'] for x in self.check(publication=True)})
    def test_zero_assets_not_complete(self):
        c=coverage_report([],self.lex,self.senses,self.patterns,{'entry_count_required':1},[])
        self.assertFalse(c['authored_scope_complete']);self.assertEqual(12,c['missing_from_current_inventory']['reading'])
    def test_no_sense_still_has_productive_lower_bound(self):
        c=coverage_report([],self.lex,{},self.patterns,{'entry_count_required':1},[])
        self.assertEqual(3,c['required_from_current_inventory']['writing'])
        self.assertEqual(1,c['required_from_current_inventory']['introduction'])
        self.assertTrue(c['required_is_lower_bound'])
        self.assertEqual(0,c['entries_with_sense_records'])
    def test_unresolved_gloss_not_accepted(self):
        a=copy.deepcopy(self.asset);a['tokens'][0]['entry_id']=None;a['tokens'][0]['gloss']='UNRESOLVED'
        self.assertIn('unresolved_annotation',self.codes(a))
    def test_target_absent(self):
        self.lex['e1']['canonical_form']='学校'
        self.assertIn('target_absent',self.codes(self.asset))
    def complete_assets(self):
        out=[]
        for kind,n in [('listening',12),('reading',12),('speaking',3),('writing',3),('introduction',1)]:
            for i in range(n):
                a=copy.deepcopy(self.asset);a.update(id=f'{kind}-{i}',type=kind,content_family_id=f'{kind}-family-{i}');out.append(a)
        return out
    def test_missing_reusable_blocks_complete(self):
        scope={'entry_count_required':1,'reusable':{'free_conversation_topics':12}}
        c=coverage_report(self.complete_assets(),self.lex,self.senses,self.patterns,scope,[])
        self.assertFalse(c['authored_scope_complete']);self.assertEqual(12,c['reusable']['free_conversation_topics']['missing'])
    def test_uncovered_pattern_blocks_complete(self):
        self.patterns['p2']={'id':'p2','sense_id':'s1'}
        c=coverage_report(self.complete_assets(),self.lex,self.senses,self.patterns,{'entry_count_required':1},[])
        self.assertFalse(c['authored_scope_complete']);self.assertEqual(4,len(c['patterns'][1]['missing_modalities']))
    def test_missing_catalog_lower_bound(self):
        c=coverage_report([],{}, {}, {},{'entry_count_required':3000},[])
        self.assertEqual(36000,c['required_from_current_inventory']['listening']);self.assertEqual(9000,c['missing_from_current_inventory']['writing']);self.assertTrue(c['required_is_lower_bound'])
    def test_asserted_approval_without_evidence_fails(self):
        a=copy.deepcopy(self.asset);a['status'].update(mechanical='passed',model_review='passed',human_review='approved',publication='published')
        self.assertIn('human_review_evidence_required',{i['code'] for i in self.check(a,True)})
    def test_malformed_containers_do_not_crash(self):
        for key in ['tokens','pattern_ids','source_refs','payload','status']:
            a=copy.deepcopy(self.asset);a[key]=None
            self.assertIn('schema',self.codes(a),key)
        a=copy.deepcopy(self.asset);a['payload']['questions']=None
        self.assertIn('schema',self.codes(a))
    def test_token_form_mismatch(self):
        self.lex['e2']={'id':'e2','canonical_form':'学校'}
        a=copy.deepcopy(self.asset);a['tokens'][0]['entry_id']='e2';a['supporting_entry_ids']=['e2']
        self.assertIn('token_form_mismatch',self.codes(a))
    def test_reviewed_alternate_token_form(self):
        self.lex['e1']['canonical_form']='您好';self.lex['e1']['alternate_forms']=[{'form':'你好'}]
        codes=self.codes(self.asset)
        self.assertNotIn('token_form_mismatch',codes)
    def test_reusable_invalid_bilingual(self):
        record={'id':'r','revision':1,'dataset_version':'v1','status':{'generation':'authored'},'kind':'test','template':{'en':'test'},'rendering_rule':'x','slots_policy':'x'}
        stats,issues=validate_reusable({'feedback_templates':[record]},{'dataset_version':'v1','reusable':{'feedback_templates':1}})
        self.assertEqual(0,stats['feedback_templates']['validated']);self.assertTrue(issues)
    def test_null_rubric_absence_evidence(self):
        record={'id':'rubric-test','revision':1,'dataset_version':'v1','status':{'generation':'authored'},'task':{'en':'Explain.','zh':'解释。'},'target':'e1','response':'','proposed_scores':{'content':0,'usage':0},'content_explanation':'No response.','usage_explanation':'Target absent.','content_evidence':None,'usage_evidence':None,'reference_visibility':'editorial_only','acceptable_variation':'Any valid answer.','absence_policy':'Absence is judged against the whole response.'}
        stats,issues=validate_reusable({'rubric_examples':[record]},{'dataset_version':'v1','reusable':{'rubric_examples':1}})
        self.assertEqual([],issues);self.assertEqual(1,stats['rubric_examples']['validated'])
        del record['content_evidence']
        _,issues=validate_reusable({'rubric_examples':[record]},{'dataset_version':'v1','reusable':{'rubric_examples':1}})
        self.assertTrue(issues)
    def test_changes_required_is_reviewed_not_approved(self):
        a=copy.deepcopy(self.asset);a['status']['model_review']='changes_required'
        self.assertEqual([],self.check(a))
        c=coverage_report([a],self.lex,self.senses,self.patterns,{'entry_count_required':1},[])
        self.assertEqual(1,c['model_reviewed_status']['reading'])
        self.assertIn('model_review_required',{i['code'] for i in self.check(a,True)})
    def test_support_lookup_does_not_expand_target_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for path in ['data','schemas','manifests','batches/test']:(root/path).mkdir(parents=True,exist_ok=True)
            def j(path,obj):(root/path).write_text(json.dumps(obj))
            def jl(path,rows):(root/path).write_text(''.join(json.dumps(r)+'\n' for r in rows))
            freq={'source_id':'src','dataset_version':'freq1'}
            jl('data/lexicon.jsonl',[dict(self.lex['e1'],frequency=freq)])
            jl('data/support-lexicon.jsonl',[{'id':'e2','canonical_form':'学校','frequency':freq}])
            jl('data/senses.jsonl',list(self.senses.values()));jl('data/patterns.jsonl',list(self.patterns.values()))
            j('schemas/asset.schema.json',SCHEMA);j('manifests/scope.json',{'dataset_version':'v1','entry_count_required':1,'frequency_dataset_version':'freq1'})
            j('manifests/sources.json',{'sources':list(self.sources.values())});j('manifests/foundation.json',{'id':'foundation','grammar':[]})
            a=copy.deepcopy(self.asset);a['text']='你好。学校。';a['supporting_entry_ids']=['e2'];a['difficulty']['han_characters']=4
            a['tokens'] += [{'id':'t3','surface':'学校','start':3,'end':5,'entry_id':'e2','gloss':None},{'id':'t4','surface':'。','start':5,'end':6,'entry_id':None,'gloss':None}]
            jl('batches/test/assets.jsonl',[a])
            with contextlib.redirect_stdout(io.StringIO()):report=run(root)
            self.assertEqual(1,report['coverage']['entries_catalogued']);self.assertEqual(12,report['coverage']['required_from_current_inventory']['reading'])
            self.assertNotIn('unknown_support_entry',{i['code'] for i in report['issues']});self.assertTrue(report['mechanical_checks_passed'])
            a['entry_id']='e2';jl('batches/test/assets.jsonl',[a])
            with contextlib.redirect_stdout(io.StringIO()):report=run(root)
            self.assertIn('target_outside_scope',{i['code'] for i in report['issues']})
    def test_bilingual_missing_zh(self):
        a=copy.deepcopy(self.asset);del a['payload']['questions'][0]['prompt']['zh']
        self.assertIn('schema',self.codes(a))
    def test_unlinked_duplicates(self):
        a=copy.deepcopy(self.asset);b=copy.deepcopy(self.asset)
        a['text']=b['text']='我今天上午去学校学习中文，下课以后和朋友一起吃饭，然后回家。'
        b['id']='a-test2';b['content_family_id']='f-other'
        issues=validate_assets([a,b],self.lex,self.senses,self.patterns,self.sources,SCHEMA,'v1')
        self.assertIn('near_duplicate_unlinked_family',{x['code'] for x in issues})

if __name__=='__main__':unittest.main()
