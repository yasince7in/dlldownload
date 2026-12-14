import tempfile
import unittest
from pathlib import Path
from nova_quality_selection import select_profiles
from nova_gpu_telemetry import Telemetry
from nova_hardware_memory import HardwareMemory

class AdaptiveQualityRegression(unittest.TestCase):
    def test_quality_can_outweigh_resolution(self):
        high, low = (960,544), (640,384)
        history = [dict(width=w,height=h,attempts=20,rendered=20,reviewed=20,accepted=a) for (w,h),a in [(high,2),(low,20)]]
        for mode in ("balanced","cinema"):
            self.assertEqual(select_profiles([high,low],history,mode)[0],low)

    def test_insufficient_reviews_preserve_cinema(self):
        high, low = (960,544), (640,384)
        self.assertEqual(select_profiles([high,low],[dict(width=960,height=544,reviewed=2,accepted=0)],"cinema")[0],high)

    def test_probe_failure_preserves_render(self):
        def broken():
            raise OSError("GPU probe unavailable")
        with Telemetry(probe=broken) as telemetry:
            result = "rendered"
        self.assertEqual(result,"rendered")
        self.assertFalse(telemetry.report()["available"])
        self.assertGreaterEqual(telemetry.report()["probe_errors"],2)

    def test_quality_history_isolated(self):
        with tempfile.TemporaryDirectory() as tmp:
            memory=HardwareMemory(Path(tmp)/"history.sqlite3")
            memory.record_quality("gpu","wan",640,384,True,{"identity":"pass"})
            memory.record_quality("gpu","wan",640,384,False,{"identity":"fail"})
            self.assertEqual(memory.quality_profiles("gpu","wan"),[dict(width=640,height=384,reviewed=2,accepted=1)])
            self.assertEqual(memory.quality_profiles("other","wan"),[])
            self.assertEqual(memory.profiles("gpu","wan"),[])
