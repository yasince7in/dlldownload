import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from foley import mix_effects
@unittest.skipUnless(shutil.which("ffmpeg"),"FFmpeg unavailable")
class FoleyTests(unittest.TestCase):
    def test_mix(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=s=320x180:r=24","-f","lavfi","-i","sine=frequency=440","-t","1","-c:v","libx264","-c:a","aac",str(p/"v.mp4")],check=True)
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","sine=frequency=220","-t","0.2",str(p/"e.wav")],check=True)
            mix_effects(p/"v.mp4",[{"file":str(p/"e.wav"),"start":0.4}],p/"out.mp4")
            subprocess.run(["ffmpeg","-v","error","-i",str(p/"out.mp4"),"-f","null","-"],check=True)
            with self.assertRaises(FileExistsError): mix_effects(p/"v.mp4",[{}],p/"out.mp4")
