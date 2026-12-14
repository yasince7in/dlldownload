import unittest
from types import SimpleNamespace
from nova_gpu import detect,readiness

class TestGPU(unittest.TestCase):
    def test_detection(self):
        self.assertEqual(detect(lambda *a,**k:SimpleNamespace(stdout="RTX Test, 24576, 24000\n")),[{"name":"RTX Test","total_mib":24576,"free_mib":24000}])
    def test_missing_gpu(self):
        def missing(*a,**k): raise FileNotFoundError()
        self.assertEqual(detect(missing),[])
    def test_ready_server_not_model(self):
        engine=SimpleNamespace(capabilities=lambda:{"VideoNode":{}})
        report=readiness(engine,[{"free_mib":24000}])
        self.assertTrue(report["comfyui"])
        self.assertFalse(report["model_ready"])
        self.assertEqual(report["memory_tier"],"high")
if __name__=="__main__": unittest.main()
