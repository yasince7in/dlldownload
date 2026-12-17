import unittest
from nova_motion_stabilizer import plan

def data(widths):
    return {"summary":{"fps":2},"frames":[
        {"face":[[[0,0,0],[w,0,0]]]} if w is not None else {"face":[]}
        for w in widths]}

class StabilizerTests(unittest.TestCase):
    def test_static(self):
        scales, report = plan(data([.2]*12))
        self.assertTrue(all(s == 1 for s in scales))
        self.assertEqual(report["face_detected"],12)

    def test_receding_face(self):
        scales, report = plan(data([.2]*6+[.1]*6), smoothing=3)
        self.assertEqual(scales[-1],1.25)
        self.assertTrue(all(1<=s<=1.25 for s in scales))

    def test_missing_detections(self):
        scales, report = plan(data([None,.2,None,.2,None]))
        self.assertEqual(scales,[1]*5)
        self.assertEqual(report["face_detected"],2)

    def test_no_face(self):
        with self.assertRaises(ValueError):
            plan(data([None,None]))

    def test_bad_parameters(self):
        with self.assertRaises(ValueError):
            plan(data([.2]), max_zoom=2)

    def test_approaching_not_shrunk(self):
        scales, report = plan(data([.2]*6+[.4]*6))
        self.assertEqual(scales[-1],1)

if __name__ == "__main__":
    unittest.main()
