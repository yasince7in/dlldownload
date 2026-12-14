import unittest
from nova_quality_selection import select_profiles
class QualitySelectionTest(unittest.TestCase):
    def test_modes(self):
        p=[(960,544),(640,384),(384,256)]
        self.assertEqual(select_profiles(p,[],"fast"),p[::-1])
        self.assertEqual(select_profiles(p,[],"cinema"),p)
        self.assertEqual(select_profiles(p,[]),p)
    def test_unreliable(self):
        p=[(960,544),(640,384)]
        h=[dict(width=960,height=544,attempts=4,rendered=0)]
        self.assertEqual(select_profiles(p,h),p[::-1])
        self.assertEqual(select_profiles(p[1:],h),p[1:])
    def test_invalid(self):
        with self.assertRaises(ValueError):select_profiles([],[])
