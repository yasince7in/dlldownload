import tempfile
import unittest
from pathlib import Path
from series_production import produce_series

class SeriesProductionTests(unittest.TestCase):
    def test_batches(self):
        with tempfile.TemporaryDirectory() as d:
            sizes=[]
            def produce(config,root):
                sizes.append(len(config["scenes"]))
                root.mkdir(exist_ok=True)
                movie=root/"movie.mp4"
                movie.write_bytes(b"clip")
                return {"completed":True,"movie":str(movie)}
            def assemble(clips,output):
                output.write_bytes(b"movie")
            config={"scenes":[{}]*201}
            self.assertTrue(produce_series(config,d,produce,assemble)["completed"])
            self.assertEqual(sizes,[100,100,1])
            self.assertTrue(produce_series(config,d,produce,assemble)["completed"])
    def test_failure(self):
        with tempfile.TemporaryDirectory() as d:
            result=produce_series({"scenes":[{}]},d,lambda c,r:{"completed":False},lambda *a:self.fail("Must not assemble"))
            self.assertFalse(result["completed"])
