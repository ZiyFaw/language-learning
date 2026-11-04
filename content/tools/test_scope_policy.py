"""The three-example authoring phase must not remove polysemy or reserve gates."""
import copy
import unittest
import validate
import validate_sequences

Q={'listening_per_entry':3,'reading_per_entry':3,'listening_per_sense':3,'reading_per_sense':3,'speaking_per_sense':3,'writing_per_sense':3,'introduction_per_sense':1}
class ScopePolicy(unittest.TestCase):
 def report(self,senses,assets=(),extras=()):
  scope={'entry_count_required':1,'quotas':Q,'extra_requirements':list(extras)}
  return validate.coverage_report(list(assets),{'e1':{'id':'e1'}},{s['id']:s for s in senses},{},scope,[],{})
 def test_three_per_sense_does_not_collapse_two_senses(self):
  senses=[{'id':'s1','entry_id':'e1'},{'id':'s2','entry_id':'e1'}];r=self.report(senses)
  self.assertEqual(r['required_from_current_inventory'],{'listening':6,'reading':6,'speaking':6,'writing':6,'introduction':2})
 def test_supporting_appearances_and_surplus_do_not_fill_other_sense(self):
  senses=[{'id':'s1','entry_id':'e1'},{'id':'s2','entry_id':'e1'}]
  assets=[{'id':f'a{i}','entry_id':'e1','sense_id':'s1','type':'reading','support_sense_ids':['s2'],'content_family_id':f'f{i}','status':{'generation':'authored'}} for i in range(6)]
  r=self.report(senses,assets);s2=next(x for x in r['per_entry'][0]['senses'] if x['sense_id']=='s2');self.assertEqual(s2['missing']['reading'],3);self.assertFalse(r['authored_scope_complete'])
 def test_three_core_families_do_not_satisfy_two_reserves(self):
  assets=[{'id':f'a{i}','sense_id':'s1','type':'reading','content_family_id':f'f{i}','status':{'generation':'authored'}} for i in range(3)]
  r=validate_sequences.check([{'id':'s1','curriculum_status':'taught_draft'}],assets);reading=next(c for c in r['checks'] if c['modules']==['reading']);self.assertEqual(reading['required_family_slots'],5);self.assertFalse(reading['passed']);self.assertEqual(r['checks_count'],15)
 def test_existing_additional_family_requirement_remains(self):
  r=self.report([{'id':'s1','entry_id':'e1'}],extras=[{'entry_id':'e1','sense_id':'s1','type':'reading','quantity':1}]);self.assertEqual(r['required_from_current_inventory']['reading'],4)
if __name__=='__main__':unittest.main()
