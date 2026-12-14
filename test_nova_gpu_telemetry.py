import unittest
from nova_gpu_telemetry import Telemetry
class TelemetryTest(unittest.TestCase):
    def test_peak(self):
        values=iter([7000,3000])
        def probe():
            return [{"name":"test GPU","total_mib":8000,"free_mib":next(values)}]
        with Telemetry(probe,interval=60) as t:pass
        self.assertEqual(t.report()["observed_device_used_mib"],{"0:test GPU":5000})
        self.assertEqual(t.report()["sample_count"],2)
    def test_unavailable(self):
        with Telemetry(lambda:[],interval=60) as t:pass
        self.assertFalse(t.report()["available"])
