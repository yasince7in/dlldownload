import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from nova_hardware_memory import HardwareMemory
from nova_gpu_manager import render_with_fallback

class HardwareMemoryTest(unittest.TestCase):
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"hardware.db"
            m=HardwareMemory(path)
            for outcome,seconds in [("failed",9),("rendered",3),("rendered",5)]:
                m.record("gpu-a","wan",dict(width=640,height=384,seconds=seconds,outcome=outcome,gpu={}))
            self.assertEqual(HardwareMemory(path).profiles("gpu-a","wan"),[dict(width=640,height=384,attempts=3,rendered=2,mean_seconds=4,oom_attempts=0)])
            self.assertEqual(m.profiles("gpu-b","wan"),[])
            self.assertEqual(m.profiles("gpu-a","other"),[])
    def test_fallback_observation(self):
        events=[]
        def render(w,h):
            if w==960:raise RuntimeError("CUDA out of memory")
            return "clip"
        with patch("nova_gpu_telemetry.detect",return_value=[]):
            result=render_with_fallback(render,devices=[{"free_mib":25000}],observe=events.append)
        self.assertEqual(result,"clip")
        self.assertEqual([(e["width"],e["outcome"]) for e in events],[(960,"oom"),(640,"rendered")])
        self.assertTrue(all(e["seconds"]>=0 for e in events))
