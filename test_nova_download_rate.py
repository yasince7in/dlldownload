import unittest
from nova_studio import DownloadRate

class DownloadRateTest(unittest.TestCase):
    def event(self,count,path="a",status="downloading",overall=None):
        return dict(path=path,status=status,bytes=count,overall_bytes=count if overall is None else overall,overall_total=1000)

    def test_resume_baseline_and_eta(self):
        rate=DownloadRate()
        self.assertIsNone(rate.update(self.event(400),10)["bytes_per_second"])
        result=rate.update(self.event(500),12)
        self.assertEqual(result["bytes_per_second"],50)
        self.assertEqual(result["eta_seconds"],10)

    def test_cache_and_file_change_reset(self):
        rate=DownloadRate()
        rate.update(self.event(0),0)
        rate.update(self.event(100),2)
        self.assertIsNone(rate.update(self.event(200,status="cached"),3)["bytes_per_second"])
        self.assertIsNone(rate.update(self.event(300,path="b"),4)["eta_seconds"])

    def test_restart_and_verification_reset(self):
        rate=DownloadRate()
        rate.update(self.event(100),0)
        rate.update(self.event(200),2)
        self.assertIsNone(rate.update(self.event(0),3)["bytes_per_second"])
        self.assertEqual(rate.update(self.event(100),5)["bytes_per_second"],50)
        self.assertIsNone(rate.update(self.event(100,status="verifying"),6)["eta_seconds"])

if __name__=="__main__":
    unittest.main()
