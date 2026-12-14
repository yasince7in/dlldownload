import unittest
from nova_lip_repair import prefer_candidate

def verdict(a,b,accepted=True,n=20):
    return {"accepted":accepted,"av_alignment":{"status":"measured","speech_motion_fraction":a,"silence_motion_fraction":b,"speech_samples":n,"silence_samples":n}}

class LipRepairTests(unittest.TestCase):
    def test_improvement(self):
        self.assertTrue(prefer_candidate(verdict(.4,.3),verdict(.8,.2)))
    def test_rejected_candidate(self):
        self.assertFalse(prefer_candidate(verdict(.4,.3),verdict(.8,.2,False)))
    def test_insufficient_evidence(self):
        self.assertFalse(prefer_candidate(verdict(.4,.3),verdict(.8,.2,n=3)))
    def test_regression(self):
        self.assertFalse(prefer_candidate(verdict(.8,.2),verdict(.4,.3)))
    def test_unknown(self):
        self.assertFalse(prefer_candidate(verdict(.4,.3),{"accepted":True}))


class RepairWorkspaceTests(unittest.TestCase):
    def test_failed_render_preserves_original(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from nova_lip_repair import trial
        with TemporaryDirectory() as d:
            source=Path(d)/"original.mp4"
            source.write_bytes(b"original")
            def render(staged,candidate):
                staged.write_bytes(b"changed")
                raise RuntimeError("render failed")
            with self.assertRaises(RuntimeError):
                trial(source,verdict(.4,.3),render,lambda p: verdict(.8,.2))
            self.assertEqual(source.read_bytes(),b"original")
            self.assertEqual(list(Path(d).iterdir()),[source])

    def test_candidate_preserved(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from nova_lip_repair import trial
        with TemporaryDirectory() as d:
            source=Path(d)/"original.mp4"
            source.write_bytes(b"original")
            candidate,_=trial(source,verdict(.4,.3),lambda s,p:p.write_bytes(b"candidate"),lambda p:verdict(.8,.2))
            self.assertEqual(candidate.read_bytes(),b"candidate")
            self.assertEqual(source.read_bytes(),b"original")
            self.assertFalse((candidate.parent/"source.mp4").exists())
