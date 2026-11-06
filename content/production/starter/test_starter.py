"""Synthetic engineering fixtures only. No authored Mandarin lesson or approval."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import starter as s


def fixture():
    entry=s.inputs()['entries'][0];p=s.pool(entry['id']);source=entry['lexical_candidates'][0]
    obj={'entry_id':entry['id'],'sense':{'id':p['sense_ids'][0],'entry_id':entry['id'],'source_refs':entry['source_refs']},'pronunciation':{'id':p['pronunciation_ids'][0],'pinyin_numbered':source['pinyin_numbered']},'patterns':[{'id':p['pattern_ids'][0],'sense_id':p['sense_ids'][0]}],'meaning_en':'SYNTHETIC TEST ONLY','usage_constraints':['Synthetic regression fixture, not instructional content'],'remaining_inventory':'unresolved','source_evidence':[{'source_row':source['source_row'],'row_sha256':source['row_sha256']}],'author':{'identity':'fixture-lexical-author','requested_model':'fixture','actual_model':None,'reasoning_effort':'high'}}
    obj['review']={'objective_sha256':s.objective_hash(obj),'reviewer_identity':'fixture-objective-reviewer','decision':'screened_for_starter','requested_model':'fixture','actual_model':None,'reasoning_effort':'high','reviewed_at':'fixture-only','blocking_findings':[]}
    job={'job_id':'fixture-author-job','author_identity':'fixture-asset-author','requested_model':'fixture','actual_model':None,'reasoning_effort':'medium','objective_sha256':s.objective_hash(obj),'template_id':'starter-five-v2','allocations':{t:{'asset_id':next(i for i in p['asset_ids'] if '-'+t+'-' in i),'family_id':next(i for i in p['family_ids'] if '-'+('listening' if t=='reading' else t)+'-' in i)} for t in s.TYPES}}
    bi={'en':'Synthetic fixture','zh':'测试'}
    text=entry['canonical_form']+'甲'*50+'。'
    q={'id':'q1','prompt':bi,'options':[{'id':k,'text':{'en':k,'zh':k}} for k in 'ABC'],'answer':'A','explanation':bi,'evidence_quote':entry['canonical_form'],'target_dependent':True}
    receptive={'scenario':bi,'questions':[q],'pinyin':'fixture only','translation_en':'Synthetic test only'}
    semantic={}
    for kind in s.TYPES:
        payload=copy.deepcopy(receptive)
        current_text=text
        if kind=='listening':payload.update(speakers=[{'id':'one','role':'fixture'}],turns=[{'speaker':'one','text':text}],delivery_notes='fixture',pronunciation_notes='fixture')
        elif kind=='speaking':
            current_text=entry['canonical_form']+'。'
            payload={'scenario':bi,'goal':bi,'opening':bi,'example_response':{'zh':current_text,'en':'fixture','pinyin':source['pinyin_numbered']},'reference_visibility':'post_submission_only','completion_protocol':'rehearsal_only','common_mistakes':[{'mistake':'错','correction':'对'}]}
        elif kind=='writing':
            current_text=entry['canonical_form']+'。'
            payload={'task':bi,'target_construction':'fixture','expectations':bi,'content_guidance':{'0':'no reason','1':'thin reason','2':'coherent reason'},'usage_guidance':{'0':'wrong','1':'awkward','2':'correct'},'reference_response':current_text,'reference_explanation':'fixture','acceptable_variation':['fixture'],'common_failures':['fixture'],'reference_visibility':'post_submission_only','feedback_visibility':'post_submission_only','reason_required':True,'missing_reason_content_score':0,'thin_reason_content_score':1}
        elif kind=='introduction':
            current_text=entry['canonical_form']+'。'
            payload={'explanation_en':'fixture','meaning_zh':'测试','example':{'zh':current_text,'pinyin':source['pinyin_numbered'],'en':'fixture'},'usage_notes':['fixture'],'pronunciation_notes':'fixture'}
        item={'text':current_text,'instructions':bi,'payload':payload,'grammar_prerequisites':[]}
        if kind in ('listening','reading'):
            item['instructions']=s.directions.for_modality(s.ROOT,kind)
        def segments(value):
            result=[];at=0
            while at<len(value):
                if value[at].isspace():at+=1;continue
                target=value.startswith(entry['canonical_form'],at)
                word=entry['canonical_form'] if target else value[at]
                result.append({'surface':word,'entry_id':entry['id'] if target else None,'gloss':'synthetic gloss' if any(c.isalnum() for c in word) else None,'pinyin':source['pinyin_numbered'] if target else 'fixture'});at+=len(word)
            return result
        item['segments']=segments(current_text)
        item['field_segments']=[{'path':p,'segments':segments(value)} for p,value in s.field_coverage.discover_fields(item)]
        semantic[kind]=item
    return obj,job,semantic


def passing_audit(bundle,reviewer='fixture-auditor'):
    blind=s.blind_packet(bundle,reviewer)
    answers={'reviewer_identity':reviewer,'blind_sha256':s.digest(blind),'recorded_at':'fixture-only','answers':[{'asset_id':i['asset_id'],'question_id':q['id'],'answer':'A'} for i in blind['items'] for q in i['questions']]}
    reveal=s.reveal_packet(bundle,blind,answers)
    report={'scope':'starter_sample','reviewer_identity':reviewer,'reasoning_effort':'high','requested_model':'fixture','actual_model':None,'reviewed_at':'fixture-only','reveal_sha256':s.digest(reveal),'bindings':s.bindings(bundle),'flags_sha256':s.digest(bundle['flags']),'decisions':[{'asset_id':a['id'],'decision':'pass','blocking_findings':[]} for a in bundle['assets']],'resolved_flag_ids':[f['id'] for f in bundle['flags']]}
    return {'blind':blind,'answers':answers,'reveal':reveal,'report':report}


class StarterTests(unittest.TestCase):
    def setUp(self):
        self.obj,self.job,self.semantic=fixture()
        self.bundle=s.assemble(self.obj,self.job,self.semantic)

    def test_assembly_five_records_and_pending_status(self):
        self.assertEqual([],s.validate_bundle(self.bundle))
        self.assertEqual(5,len(self.bundle['assets']))
        self.assertTrue(all(a['status']['model_review']=='pending' for a in self.bundle['assets']))

    def test_full_bank_still_rejects_one_question(self):
        a=self.bundle['assets'][1]; schema=s.read(s.ROOT/'content/schemas/asset.schema.json')
        issues=s.common.validate_assets([a],{self.obj['entry_id']:s.inputs()['entries'][0]},{self.obj['sense']['id']:self.obj['sense']},s.common.rows_map(self.obj['patterns']),s.common.rows_map(s.read(s.ROOT/'content/manifests/sources.json')['sources']),schema,a['dataset_version'])
        self.assertIn('question_count',{i['code'] for i in issues})

    def test_three_questions_rejected_by_starter(self):
        self.bundle['assets'][0]['payload']['questions']*=3
        self.assertTrue(s.validate_bundle(self.bundle))

    def test_short_passage_rejected(self):
        self.bundle['assets'][0]['text']='联系。'
        self.assertTrue(s.validate_bundle(self.bundle))

    def test_unreserved_asset_rejected(self):
        self.job['allocations']['reading']['asset_id']='a-000701-reading-001'
        with self.assertRaises(ValueError):s.assemble(self.obj,self.job,self.semantic)

    def test_unreserved_objective_rejected(self):
        self.obj['sense']['id']='s999999'
        with self.assertRaises(ValueError):s.check_objective(self.obj)

    def test_stale_objective_screen(self):
        self.obj['meaning_en']='changed'
        with self.assertRaisesRegex(ValueError,'stale'):s.check_objective(self.obj)

    def test_self_objective_review(self):
        self.obj['review']['reviewer_identity']=self.obj['author']['identity']
        with self.assertRaisesRegex(ValueError,'independent'):s.check_objective(self.obj)

    def test_target_reading_mismatch(self):
        self.semantic['reading']['segments'][0]['pinyin']='wrong'
        with self.assertRaisesRegex(ValueError,'reading'):s.assemble(self.obj,self.job,self.semantic)

    def test_missing_field_annotation(self):
        self.bundle['assets'][0]['field_annotations'].pop()
        self.assertTrue(s.validate_bundle(self.bundle))

    def test_surrogate_offsets(self):
        tokens=s.annotate('😀联系',[{'surface':'😀'},{'surface':'联系','entry_id':self.obj['entry_id'],'gloss':'fixture','pinyin':self.obj['pronunciation']['pinyin_numbered']}],'test',self.obj)
        self.assertEqual((2,4),(tokens[1]['start'],tokens[1]['end']))

    def test_segment_gap_rejected(self):
        with self.assertRaises(ValueError):s.annotate('联系甲',[{'surface':'联系','entry_id':self.obj['entry_id'],'gloss':'fixture','pinyin':self.obj['pronunciation']['pinyin_numbered']}],'test',self.obj)

    def test_wrong_family_and_adaptation(self):
        self.bundle['assets'][1]['content_family_id']='f-unreserved'
        self.assertTrue(s.validate_bundle(self.bundle))

    def test_receptive_adaptation_question_drift(self):
        self.bundle['assets'][1]['payload']['questions'][0]['answer']='B'
        self.assertTrue(s.validate_bundle(self.bundle))

    def test_writing_missing_reason_must_score_zero(self):
        self.bundle['assets'][3]['payload']['missing_reason_content_score']=1
        self.assertTrue(s.validate_bundle(self.bundle))

    def test_reference_visibility(self):
        self.bundle['assets'][2]['payload']['reference_visibility']='always'
        self.assertTrue(s.validate_bundle(self.bundle))

    def test_false_approval_rejected(self):
        for field,value in [('model_review','passed'),('human_review','approved'),('publication','published')]:
            b=copy.deepcopy(self.bundle);b['assets'][0]['status'][field]=value
            self.assertTrue(s.validate_bundle(b))

    def test_blind_excludes_answer_fields(self):
        packet=s.blind_packet(self.bundle,'fixture-auditor')
        text=json.dumps(packet)
        for key in ('evidence_quote','explanation','"answer":','pinyin','translation_en'):
            self.assertNotIn(key,text)

    def test_reveal_requires_answers(self):
        blind=s.blind_packet(self.bundle,'fixture-auditor')
        with self.assertRaises((ValueError,KeyError)):s.reveal_packet(self.bundle,blind,{})

    def test_stale_blind_response(self):
        audit=passing_audit(self.bundle);audit['answers']['blind_sha256']='0'*64
        self.assertFalse(s.audit_pass(self.bundle,audit))

    def test_audit_independence_all_authors(self):
        for author in s.authors(self.bundle):
            with self.assertRaisesRegex(ValueError,'independent'):s.blind_packet(self.bundle,author)

    def test_audit_roundtrip(self):
        self.assertTrue(s.audit_pass(self.bundle,passing_audit(self.bundle)))

    def test_sampling_records_unavailable_and_replacement(self):
        plan=s.sample_plan(s.inputs()['entry_ids'],[self.bundle],'fixed-seed')
        self.assertEqual(10,len(plan['base_selected']))
        self.assertEqual([self.obj['entry_id']],plan['sampled'])
        self.assertEqual(plan,s.sample_plan(s.inputs()['entry_ids'],[self.bundle],'fixed-seed'))

    def test_unaudited_sample_not_usable(self):
        report=s.delivery_report([self.bundle],'fixed-seed')
        self.assertEqual(0,report['usable_starter_packs'])
        self.assertFalse(report['audit_complete'])

    def test_audited_pack_does_not_claim_full_approval(self):
        self.bundle['audits']=[passing_audit(self.bundle)]
        report=s.delivery_report([self.bundle],'fixed-seed')
        self.assertEqual(1,report['usable_starter_packs'])
        self.assertEqual(0,report['full_independent_approvals'])
        self.assertFalse(report['initial_primary_ready'])
        self.assertEqual(99,list(report['states'].values()).count('unstarted'))

    def test_flagged_case_must_be_resolved(self):
        a=self.bundle['assets'][0]
        self.bundle['flags']=[{'id':'pronunciation-ambiguity','asset_id':a['id'],'revision':a['revision'],'content_sha256':s.common.content_hash(a),'field':'tokens','severity':'review_required','evidence':'Synthetic ambiguity','next_action':'Independent pronunciation check'}]
        audit=passing_audit(self.bundle);audit['report']['resolved_flag_ids']=[]
        self.assertFalse(s.audit_pass(self.bundle,audit))

    def test_revision_retains_history_invalidates_audit(self):
        self.bundle['audits']=[passing_audit(self.bundle)]
        job=copy.deepcopy(self.job);job.update(job_id='repair-1',author_identity='fixture-repairer',predecessor_sha256=s.digest({k:self.bundle[k] for k in ('objective','job','assets')}))
        revised=s.revise(self.bundle,job,self.semantic)
        self.assertEqual([],s.validate_bundle(revised))
        self.assertTrue(all(a['revision']==2 for a in revised['assets']))
        self.assertEqual(self.bundle['assets'],revised['history'][0]['assets'])
        self.assertFalse(s.audit_pass(revised,revised['audits'][0]))
        self.assertTrue(s.audit_pass(revised,passing_audit(revised,'new-reviewer')))
        with self.assertRaises(ValueError):s.blind_packet(revised,self.job['author_identity'])

    def test_missing_predecessor_rejected(self):
        self.bundle['assets'][0]['revision']=2
        self.assertTrue(s.validate_bundle(self.bundle))

    def test_tampered_history_rejected(self):
        job=copy.deepcopy(self.job);job['predecessor_sha256']=s.digest({k:self.bundle[k] for k in ('objective','job','assets')})
        revised=s.revise(self.bundle,job,self.semantic);revised['history'][0]['assets'][0]['text']='tampered'
        self.assertTrue(s.validate_bundle(revised))

    def test_duplicate_pack_rejected(self):
        with self.assertRaises(ValueError):s.delivery_report([self.bundle,self.bundle],'seed')

    def test_no_overwrite_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'packet.json';s.save(path,{'one':1})
            with self.assertRaises(FileExistsError):s.save(path,{'two':2})

    def test_blocking_audit_quarantines_even_after_other_pass(self):
        passing=passing_audit(self.bundle);failed=copy.deepcopy(passing)
        failed['report']['decisions'][0]['decision']='reject'
        self.bundle['audits']=[failed,passing]
        report=s.delivery_report([self.bundle],'fixed-seed')
        self.assertEqual('quarantined',report['states'][self.obj['entry_id']])
        self.assertEqual(0,report['usable_starter_packs'])

    def test_delivery_roundtrip_and_tampering(self):
        self.bundle['audits']=[passing_audit(self.bundle)]
        ownership={'assignment_id':s.ASSIGNMENT,'release_id':s.ALLOCATION_RELEASE,'run_id':'fixture','claim_commit':'a'*40}
        with tempfile.TemporaryDirectory() as d:
            current=Path(d)/'current';current.mkdir();s.save(current/'pack.json',self.bundle)
            output=Path(d)/'delivery'
            with patch('subprocess.check_output',return_value=(HERE/'release.json').read_bytes()):
                result=s.package(current,output,'seed',ownership,'b'*40)
            self.assertEqual(result['report'],s.validate_delivery(output))
            manifest=s.read(output/'delivery.json');manifest['report']['usable_starter_packs']=100
            self.assertEqual(s.RELEASE,manifest['release_id'])
            self.assertEqual(s.ALLOCATION_RELEASE,manifest['ownership']['release_id'])
            (output/'delivery.json').write_bytes(s.encoded(manifest))
            with self.assertRaisesRegex(ValueError,'quantities'):s.validate_delivery(output)
            manifest['report']=result['report'];(output/'delivery.json').write_bytes(s.encoded(manifest))
            (output/'bundles/pack.json').write_text('{}')
            with self.assertRaisesRegex(ValueError,'hash mismatch'):s.validate_delivery(output)

    def test_delivery_no_secret_tokens(self):
        with tempfile.TemporaryDirectory() as d:
            current=Path(d)/'current';current.mkdir();s.save(current/'pack.json',self.bundle)
            ownership={'assignment_id':s.ASSIGNMENT,'release_id':s.ALLOCATION_RELEASE,'run_id':'fixture','claim_commit':'a'*40,'token':'private'}
            with self.assertRaisesRegex(ValueError,'token'):s.package(current,Path(d)/'out','seed',ownership,'b'*40)

    def test_release_pins_and_allocation(self):
        import verify_release
        self.assertEqual([],verify_release.verify())

    def test_release_rejects_changed_pinned_input(self):
        import verify_release
        import shutil
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);release=s.read(HERE/'release.json')
            for name in ['content/production/starter/release.json']+list(release['input_hashes']):
                dest=root/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(s.ROOT/name,dest)
            p=root/'content/production/starter/assignments.json';doc=s.read(p);doc['assignments'][0]['entry_ids'].pop();p.write_bytes(s.encoded(doc))
            errors=verify_release.verify(root)
            self.assertTrue(any('hash mismatch' in e for e in errors))
            self.assertIn('exact range mismatch',errors)

    def test_connector_claim_plan_uses_shared_ledger(self):
        import claim_bridge
        snapshot={'version':1,'claims':{},'integration_lock':None}
        candidate=claim_bridge.prepare(snapshot,'a'*40,{'run_id':'fixture','token':'secret'*12},'claim')
        self.assertEqual({},snapshot['claims'])
        claim=candidate['ledger']['claims'][s.ASSIGNMENT]
        self.assertEqual(s.inputs()['entry_ids'],claim['entry_ids'])
        self.assertEqual(s.ALLOCATION_RELEASE,claim['release_id'])
        self.assertNotIn('secret'*12,json.dumps(candidate))
        with self.assertRaises(ValueError):claim_bridge.prepare(candidate['ledger'],'b'*40,{'run_id':'other','token':'other'*12},'claim')


if __name__=='__main__':unittest.main()
