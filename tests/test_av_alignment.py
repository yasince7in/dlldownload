import unittest
from nova_av_alignment import measure
from nova_mouth_motion import motion_samples

class AVAlignmentTests(unittest.TestCase):
    def test_motion_separates_speech_and_silence(self):
        samples=[(i/10,0.1 if i<10 else 0.0) for i in range(20)]
        result=measure(samples,[(0,1)])
        self.assertEqual(result["status"],"measured")
        self.assertEqual(result["speech_motion_fraction"],1)
        self.assertEqual(result["silence_motion_fraction"],0)

    def test_missing_faces_are_unknown(self):
        self.assertEqual(measure([(i/10,None) for i in range(20)],[(0,1)])["status"],"unknown")

    def test_invalid_timestamp(self):
        with self.assertRaises(ValueError):
            measure([(0,0),(0,0)],[(0,1)])

    def test_gap_does_not_create_motion(self):
        p={61:(0,0),291:(10,0),13:(5,0),14:(5,2)}
        q=dict(p);q[14]=(5,5)
        self.assertEqual(motion_samples([(0,p),(1,q)]),[(0,None),(1,None)])

    def test_scale_invariance(self):
        p={61:(0,0),291:(10,0),13:(5,0),14:(5,2)}
        q={k:(x*2,y*2) for k,(x,y) in p.items()}
        self.assertAlmostEqual(motion_samples([(0,p),(.1,q)])[1][1],0)
