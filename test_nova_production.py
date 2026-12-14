import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from nova_production import assemble

@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg tools unavailable")
class ProductionTest(unittest.TestCase):
    def test_assembly(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            clips=[]
            for i,size in enumerate(("64x64","96x64")):
                clip=root/f"{i}.mp4"
                subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",f"color=blue:s={size}:r=12:d=1","-c:v","libx264",str(clip)],check=True,timeout=30)
                clips.append(clip)
            output=assemble(clips,root/"film.mp4")
            import json
            info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(output)],timeout=30))
            self.assertEqual(info["streams"][0]["width"],1280)
            self.assertEqual(info["streams"][0]["height"],720)
            self.assertAlmostEqual(float(info["format"]["duration"]),2,places=1)
if __name__=="__main__": unittest.main()
