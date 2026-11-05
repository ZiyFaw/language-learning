import copy
from pathlib import Path
import unittest
from unittest.mock import patch
import verify_release as release

ROOT=Path(__file__).resolve().parents[3]

class ReleaseTests(unittest.TestCase):
    def changed(self,filename,edit):
        original=release.read
        def reader(path):
            data=original(path)
            if str(path).endswith('content/production/parallel/'+filename):
                data=copy.deepcopy(data);edit(data)
            return data
        with patch.object(release,'read',side_effect=reader):return release.verify(ROOT)
    def test_release_pins(self):
        self.assertEqual(release.verify(ROOT),[])
    def test_overlapping_allocations_rejected(self):
        def edit(d):d['assignments'][1]['entry_ids'][0]=d['assignments'][0]['entry_ids'][0]
        self.assertIn('overlapping assignment',self.changed('assignments.json',edit))
    def test_duplicate_pool_ids_rejected(self):
        def edit(d):d['reservations'][1]['sense_ids'][0]=d['reservations'][0]['sense_ids'][0]
        self.assertIn('ID collision: sense_ids',self.changed('reservations.json',edit))
    def test_false_publication_readiness_rejected(self):
        def edit(d):d['readiness']['publication_ready']=True
        self.assertIn('false publication readiness',self.changed('release.json',edit))

if __name__=='__main__':unittest.main()
