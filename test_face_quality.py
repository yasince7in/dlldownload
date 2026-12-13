import unittest
from face_quality import summarize

class FaceQualityTests(unittest.TestCase):
    def test_good(self):
        self.assertTrue(summarize([.8,.9],2,.7)["identity_verified"])
    def test_changed_face(self):
        self.assertFalse(summarize([.9,.2],2,.7)["identity_verified"])
    def test_missing(self):
        self.assertFalse(summarize([.9],4,.7)["identity_verified"])
    def test_nan(self):
        with self.assertRaises(ValueError):
            summarize([float("nan")],1,.7)
