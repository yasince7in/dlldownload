import unittest,tempfile,shutil,subprocess
from pathlib import Path
from nova_motion_review import inspect,warnings

@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
class MotionReviewTest(unittest.TestCase):
    def test_static(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"static.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=gray:s=96x64:r=24:d=2","-c:v","libx264",str(p)],check=True)
            m=inspect(p)
            self.assertGreater(m["freeze_seconds"],1)
            self.assertTrue(warnings(m,{"expect_motion":True}))
            self.assertFalse(warnings(m,{}))
