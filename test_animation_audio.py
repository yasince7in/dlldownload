import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from animation_audio import mux

@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
class AudioTests(unittest.TestCase):
    def test_mux(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            video=p/"silent.mp4"
            tone=p/"tone.wav"
            out=p/"mixed.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=s=64x64:r=16:d=2","-c:v","libx264",str(video)],check=True)
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","sine=frequency=440:duration=0.5",str(tone)],check=True)
            mux(video,out,[{"file":tone,"start":0.5},{"file":tone,"start":1.0,"gain":0.3}],2)
            info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(out)]))
            self.assertEqual({s["codec_type"] for s in info["streams"]},{"video","audio"})
            self.assertEqual(next(s["codec_name"] for s in info["streams"] if s["codec_type"]=="audio"),"aac")
