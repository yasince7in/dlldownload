import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from nova_avatar_v2 import avatar_frame,background,stage_point,run,hand_points,depths_for
from PIL import Image

def fixture():
    p={0:(.5,.18),2:(.48,.17),5:(.52,.17),7:(.46,.18),8:(.54,.18),9:(.49,.2),10:(.51,.2),
       11:(.4,.3),12:(.6,.3),13:(.3,.44),14:(.72,.4),15:(.25,.53),16:(.79,.27),
       23:(.44,.52),24:(.56,.52),25:(.43,.72),26:(.57,.73),27:(.44,.91),28:(.57,.91),
       29:(.43,.94),30:(.57,.94),31:(.48,.95),32:(.63,.95)}
    return {"pose":[[[*p.get(i,(.5,.5)),0] for i in range(33)]],
            "pose_visibility":[[.98 if i in p else 0 for i in range(33)]],
            "pose_presence":[[.98]*33],"hands":[]}

class AvatarV2Test(unittest.TestCase):
    def test_safe_stage(self):
        self.assertAlmostEqual(stage_point((0,0),800,480)[0],112)
        self.assertAlmostEqual(stage_point((0,0),800,480)[1],72)
        x,y=stage_point((1,1),800,480)
        self.assertLess(x,700);self.assertLess(y,420)
    def test_empty_pose(self):
        base=background(854,480)
        self.assertEqual(avatar_frame(base,{},[]).tobytes(),base.tobytes())
    def test_hand_validation(self):
        self.assertEqual(hand_points([[.1,.2,0],[1.1,.1,0],[float("nan"),.2,0]]),{0:(.1,.2)})
    def test_depth(self):
        self.assertEqual(depths_for(fixture(),{11:(.4,.3)}),{11:0})
    def test_render(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); src=root/"src.mp4";motion=root/"motion.json"; out=root/"out.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=red:s=320x240:r=25",
                            "-frames:v","5","-threads","1","-c:v","libx264",str(src)],check=True)
            motion.write_text(json.dumps({"summary":{"fps":25},"frames":[fixture() for _ in range(5)]}))
            result=run(src,motion,out)
            self.assertEqual(result["frames"],5)
            self.assertTrue(out.stat().st_size>0)
            probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
                "-show_entries","stream=width,height,nb_frames","-of","json",str(out)]))["streams"][0]
            self.assertEqual((probe["width"],probe["height"],int(probe["nb_frames"])),(1280,480,5))
            with self.assertRaises(FileExistsError):run(src,motion,out)
            motion.write_text(json.dumps({"summary":{"fps":25},"frames":[fixture()]}))
            with self.assertRaises(ValueError):run(src,motion,root/"bad.mp4")
            self.assertFalse((root/"bad.mp4").exists())

if __name__=="__main__":unittest.main()
