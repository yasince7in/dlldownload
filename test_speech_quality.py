import unittest
from speech_quality import word_error

class SpeechTests(unittest.TestCase):
    def test_turkish(self):
        self.assertEqual(word_error("IŞIK, İYİ!", "ışık iyi"),0)
    def test_missing(self):
        self.assertEqual(word_error("Merhaba güzel dünya","Merhaba dünya"),1/3)
    def test_empty(self):
        with self.assertRaises(ValueError):
            word_error("","hello")
    def test_insertion(self):
        self.assertEqual(word_error("Merhaba","Merhaba dostum"),1)
