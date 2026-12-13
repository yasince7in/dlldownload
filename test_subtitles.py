import unittest
from subtitles import subtitles, timestamp

class SubtitleTests(unittest.TestCase):
    def test_timing(self):
        result = subtitles([{"duration": 1.5, "dialogue": "Merhaba"}, {"duration": 2, "dialogue": "Dünya"}])
        self.assertIn("00:00:00,000 --> 00:00:01,500", result)
        self.assertIn("00:00:01,500 --> 00:00:03,500", result)
    def test_hour(self):
        self.assertEqual(timestamp(3661001), "01:01:01,001")
    def test_invalid(self):
        for duration in (0, -1, float("nan"), True):
            with self.assertRaises(ValueError):
                subtitles([{"duration": duration, "dialogue": "Test"}])
