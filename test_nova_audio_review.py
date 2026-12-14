import unittest,tempfile,shutil,subprocess
from pathlib import Path
from nova_audio_review import inspect,warnings

@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
class AudioReviewTest(unittest.TestCase):
    def test_silence(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"silent.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=s=96x64:d=2","-f","lavfi","-i","anullsrc=r=16000:cl=mono","-t","2","-c:v","libx264","-c:a","aac",str(p)],check=True)
            m=inspect(p)
            self.assertTrue(m["has_audio"])
            self.assertGreater(m["silent_fraction"],.95)
            self.assertTrue(warnings(m,{"dialogue":[{"text":"Merhaba"}]}))
            self.assertFalse(warnings(m,{}))
    def test_missing(self):
        self.assertTrue(warnings({"has_audio":False},{"dialogue":["Merhaba"]}))
