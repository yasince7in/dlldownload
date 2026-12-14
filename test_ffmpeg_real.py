import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from sound_mix import mix
from cinema import finish
@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg unavailable")
class MediaTests(unittest.TestCase):
    def test_real_media(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=blue:s=320x180:r=24","-f","lavfi","-i","sine=frequency=440","-t","1","-c:v","libx264","-c:a","aac",str(p/"a.mp4")],check=True)
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","sine=frequency=220","-t","0.5",str(p/"music.wav")],check=True)
            mix(p/"a.mp4",p/"music.wav",p/"mix.mp4")
            finish(p/"mix.mp4",p/"final.mp4","warm",720)
            subprocess.run(["ffmpeg","-v","error","-i",str(p/"final.mp4"),"-f","null","-"],check=True)
