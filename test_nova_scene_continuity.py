import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from nova_scene_continuity import final_frame

@unittest.skipUnless(shutil.which("ffmpeg"),"FFmpeg unavailable")
class ContinuityTest(unittest.TestCase):
    def test_last_frame(self):
        with tempfile.TemporaryDirectory() as folder:
            video=Path(folder)/"clip.mp4"
            output=Path(folder)/"last.png"
            subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i","color=red:s=64x64:r=4:d=1","-f","lavfi","-i","color=blue:s=64x64:r=4:d=1","-filter_complex","[0:v][1:v]concat=n=2:v=1:a=0","-c:v","libx264","-pix_fmt","yuv420p",str(video)],check=True,timeout=30)
            final_frame(video,output)
            rgb=subprocess.check_output(["ffmpeg","-v","error","-i",str(output),"-f","rawvideo","-pix_fmt","rgb24","-"],timeout=30)
            self.assertGreater(rgb[2],200)
            self.assertLess(rgb[0],50)
if __name__=="__main__": unittest.main()
