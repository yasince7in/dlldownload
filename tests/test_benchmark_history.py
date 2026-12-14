import tempfile
import unittest
from pathlib import Path
from nova_benchmark_history import BenchmarkHistory

class BenchmarkHistoryTests(unittest.TestCase):
    def test_persistence_and_isolation(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/"history.sqlite"
            h=BenchmarkHistory(path)
            report={"status":"completed","attempts":[{"outcome":"failed","seconds":2}]}
            h.record("gpu-a","model-v1",report)
            h=BenchmarkHistory(path)
            self.assertEqual(h.latest("gpu-a","model-v1")["report"],report)
            self.assertIsNone(h.latest("gpu-b","model-v1"))
            self.assertIsNone(h.latest("gpu-a","model-v2"))
            report={"status":"completed","attempts":[{"outcome":"output_created","seconds":3}]}
            h.record("gpu-a","model-v1",report)
            self.assertEqual(h.latest("gpu-a","model-v1")["report"],report)
    def test_reject_unavailable(self):
        with tempfile.TemporaryDirectory() as root:
            h=BenchmarkHistory(Path(root)/"history.sqlite")
            with self.assertRaises(ValueError):
                h.record("gpu","model",{"status":"unavailable","attempts":[]})
