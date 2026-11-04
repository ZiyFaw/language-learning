import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location('primary_sequences',Path(__file__).with_name('validate_sequences.py'))
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def asset(i, module, family):
    return {'id':str(i),'sense_id':'s1','type':module,'content_family_id':family,'status':{'generation':'authored','publication':'draft'}}

class PrimaryTests(unittest.TestCase):
    def setUp(self):
        self.senses=[{'id':'s1'}]
        self.assets=[asset(f'{m}{i}',m,f'{m}{i}') for m,n in [('reading',3),('listening',3),('speaking',1),('writing',1)] for i in range(n)]
    def test_primary_passes_default_fails(self):
        primary=m.check(self.senses,self.assets,primary_only=True); default=m.check(self.senses,self.assets)
        self.assertEqual(primary['checks_count'],15); self.assertEqual(primary['version'],'family-reservation-0.4.0'); self.assertEqual(default['version'],'family-reservation-0.4.0'); self.assertTrue(primary['passed']); self.assertFalse(primary['publication_approved']); self.assertFalse(primary['replacement_readiness_approved']); self.assertFalse(default['passed']); self.assertNotIn('diagnostic',default)
    def test_cross_modal_collision(self):
        self.assets[3]['content_family_id']=self.assets[0]['content_family_id']
        report=m.check(self.senses,self.assets,primary_only=True)
        check=next(c for c in report['checks'] if c['modules']==['listening','reading'])
        self.assertEqual(check['required_family_slots'],6); self.assertEqual(check['reserved'],5); self.assertFalse(check['passed'])
    def test_intro_prior_and_alias_exclusions(self):
        self.assets.append(asset('intro','introduction','intro-alias'))
        links={'edges':[{'id':'edge','equivalence_id':'intro-eq','asset_ids':['intro','reading0']}]}
        report=m.check(self.senses,self.assets,links,['listening0'],primary_only=True)
        reading=next(c for c in report['checks'] if c['modules']==['reading']); listening=next(c for c in report['checks'] if c['modules']==['listening'])
        self.assertEqual(reading['reserved'],2); self.assertEqual(listening['reserved'],2); self.assertFalse(report['passed'])

if __name__ == '__main__': unittest.main()
