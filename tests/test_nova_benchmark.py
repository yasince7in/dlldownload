import tempfile
import unittest
from pathlib import Path
from nova_benchmark import benchmark

class FakeTelemetry:
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def report(self):return {"available":True,"observed_device_used_mib":{"0:test":123}}

class BenchmarkTests(unittest.TestCase):
    def test_profiles_and_cleanup(self):
        with tempfile.TemporaryDirectory() as root:
            result=benchmark(lambda w,h,p:p.write_bytes(b"mock"),[{"free_mib":24000}],root,telemetry_factory=FakeTelemetry)
            self.assertEqual([a["width"] for a in result["attempts"]],[384,640,960])
            self.assertTrue(all(a["visual_quality"]=="unverified" for a in result["attempts"]))
            self.assertTrue(result["attempts"][0]["gpu"]["available"])
            self.assertEqual(list(Path(root).iterdir()),[])
    def test_missing_output_stops(self):
        with tempfile.TemporaryDirectory() as root:
            result=benchmark(lambda *args:None,[{"free_mib":24000}],root,telemetry_factory=FakeTelemetry)
            self.assertEqual(len(result["attempts"]),1)
            self.assertEqual(result["attempts"][0]["outcome"],"failed")
    def test_no_gpu(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(benchmark(None,[],root)["status"],"unavailable")
