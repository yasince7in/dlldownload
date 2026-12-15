import unittest
from nova_quality_selection import select_profiles

class QualityOOMTest(unittest.TestCase):
    def test_repeated_oom_deprioritized(self):
        high=(960,544)
        low=(640,384)
        history=[dict(width=960,height=544,attempts=2,rendered=0,oom_attempts=2)]
        for mode in ("fast","balanced","cinema"):
            self.assertEqual(select_profiles([high,low],history,mode)[0],low)
        self.assertEqual(select_profiles([high],history),[high])

    def test_successful_history_recovers_priority(self):
        history=[dict(width=960,height=544,attempts=8,rendered=6,oom_attempts=2)]
        self.assertEqual(select_profiles([(960,544),(640,384)],history,"cinema")[0],(960,544))

    def test_single_oom_does_not_blacklist(self):
        history=[dict(width=960,height=544,attempts=1,rendered=0,oom_attempts=1)]
        self.assertEqual(select_profiles([(960,544),(640,384)],history,"cinema")[0],(960,544))
