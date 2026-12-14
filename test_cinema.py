import unittest
from cinema import finish
class CinemaTests(unittest.TestCase):
    def test_invalid(self):
        with self.assertRaises(ValueError): finish("a","b","invalid",1080)
        with self.assertRaises(ValueError): finish("a","b","natural",999)
