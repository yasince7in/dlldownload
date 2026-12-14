import tempfile,unittest,subprocess,shutil,json
from pathlib import Path
from nova_autopilot import run
from nova_audio_assembly import assemble
from nova_audio_review import inspect
from nova_spoken_film import duration

@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
class IntegrationTest(unittest.TestCase):
    def test_film(self):
        with tempfile.TemporaryDirectory() as tmp:
            def generate(scene,work,previous,feedback):
                p=work/"clip.mp4"
                cmd=["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=s=96x64:r=24:d=2"]
                if scene["sound"] and feedback:
                    cmd+=["-f","lavfi","-i","sine=frequency=440:duration=2","-c:a","aac"]
                subprocess.run(cmd+["-c:v","libx264","-t","2",str(p)],check=True)
                return p
            def review(scene,clip,previous):
                ok=not scene["sound"] or inspect(clip)["has_audio"]
                return {"accepted":ok,"feedback":"" if ok else "Missing audio"}
            film=run({"scenes":[{"sound":True},{"sound":False}]},tmp,generate,review,assemble)
            self.assertAlmostEqual(duration(film),4,delta=.2)
            self.assertTrue(inspect(film)["has_audio"])
            state=json.loads((Path(tmp)/"progress.json").read_text())
            self.assertEqual(state["status"],"completed")
            self.assertEqual(len(state["scenes"][0]["attempts"]),2)
