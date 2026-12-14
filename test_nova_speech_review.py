import unittest
from nova_speech_review import compare
class SpeechTest(unittest.TestCase):
    def test_turkish(self):
        self.assertEqual(compare("İYİ IŞIK!","iyi ışık")["word_error_rate"],0)
    def test_missing(self):
        self.assertEqual(compare("Bugün eve gidiyorum","Bugün gidiyorum")["word_error_rate"],1/3)
    def test_extra(self):
        self.assertEqual(compare("Merhaba","Merhaba dostum")["word_error_rate"],1)
