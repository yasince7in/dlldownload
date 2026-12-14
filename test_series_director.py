import unittest
from series_director import plan_series

class SeriesTests(unittest.TestCase):
    def test_batches(self):
        calls=[]
        def director(story,character,voice,cast=None):
            calls.append(story)
            return {"scenes":[{"id":i,"prompt":"shot","dialogue":"Merhaba"} for i in range(12)]}
        result=plan_series(["chapter"]*9,"Riza","voice",director=director)
        self.assertEqual([len(x) for x in result["production_batches"]],[100,8])
        self.assertEqual([s["id"] for s in result["scenes"]],list(range(1,109)))
        self.assertIn("Previous shot",calls[1])
