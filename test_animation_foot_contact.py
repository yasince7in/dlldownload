import unittest
from animation_foot_contact import detect

class FootContactTests(unittest.TestCase):
    def test_plant(self):
        samples=[(0,0,0.2)]+[(1,2,0.01)]*5+[(1,2,0.2)]
        self.assertEqual(detect(samples, fps=20),
            [{"start":0.05,"end":0.25,"position":[1,2,0.0]}])
    def test_sliding(self):
        self.assertEqual(detect([(i*0.1,0,0) for i in range(10)]),[])
    def test_airborne(self):
        self.assertEqual(detect([(0,0,0.3)]*10),[])
    def test_ground_offset(self):
        self.assertEqual(detect([(0,0,1.01)]*4,ground=1)[0]["position"],[0,0,1])
