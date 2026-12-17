import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import nova_motion_workflow as n

DATA = {"summary":{"frames":2,"fps":10,"face_detected_frames":2,
                   "pose_detected_frames":2,"hands_detected_frames":0},
        "frames":[{},{}]}

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.video = self.root/"driver.mp4"
        self.video.write_bytes(b"source")
        self.drive = self.root/"drive"
        self.drive.mkdir()
        self.calls=[]
    def fake_run(self,*args):
        self.calls.append(args)
        if any(str(a).endswith("nova_motion_probe.py") for a in args):
            Path(args[-1]).write_text(json.dumps(DATA))
        elif any(str(a).endswith("nova_motion_stabilizer.py") for a in args):
            Path(args[-1]).write_bytes(b"stabilized")
    @patch.object(n,"has_gpu",return_value=False)
    @patch.object(n,"video_info",return_value={"width":10,"height":10})
    def test_cpu_and_resume(self,info,gpu):
        with patch.object(n,"run",side_effect=self.fake_run):
            report = n.workflow(self.video,self.drive,self.root)
            self.assertEqual(report["status"],"waiting_for_gpu")
            self.assertEqual(len(self.calls),3)
            self.assertIn("--prepare-only",self.calls[0])
            again = n.workflow(self.video,self.drive,self.root)
            self.assertEqual(again["job"],report["job"])
            self.assertEqual(len(self.calls),4)
            self.assertEqual(json.loads((Path(report["job"])/"status.json").read_text())["status"],"waiting_for_gpu")

    @patch.object(n,"has_gpu",return_value=True)
    @patch.object(n,"video_info",return_value={"width":10,"height":10})
    def test_gpu_without_character(self,info,gpu):
        with patch.object(n,"run",side_effect=self.fake_run):
            r=n.workflow(self.video,self.drive,self.root)
            self.assertEqual(r["status"],"waiting_for_character")
            self.assertIn("--prepare-only",self.calls[0])

    @patch.object(n,"has_gpu",return_value=True)
    @patch.object(n,"video_info",return_value={"width":10,"height":10})
    def test_prepare_only_with_character(self,info,gpu):
        char=self.root/"character.png"
        char.write_bytes(b"image")
        with patch.object(n,"run",side_effect=self.fake_run):
            r=n.workflow(self.video,self.drive,self.root,char,True)
            self.assertEqual(r["status"],"prepared")

    @patch.object(n,"has_gpu",return_value=False)
    def test_failure_recorded(self,gpu):
        with patch.object(n,"run",side_effect=RuntimeError("install error")):
            with self.assertRaises(RuntimeError):
                n.workflow(self.video,self.drive,self.root)
        r=json.loads(next(self.drive.rglob("status.json")).read_text())
        self.assertEqual(r["status"],"failed")

    @patch.object(n,"has_gpu",return_value=True)
    @patch.object(n,"video_info",return_value={"width":10,"height":10})
    def test_render_two_variants_and_resume(self,info,gpu):
        import sys
        from types import SimpleNamespace
        from unittest.mock import Mock
        char=self.root/"character.png"
        char.write_bytes(b"image")
        def animate(character,source,target,**kw):
            Path(target).write_bytes(b"render")
        mock_animate=Mock(side_effect=animate)
        def compare(left,right,output):
            output.write_bytes(b"comparison")
        with patch.dict(sys.modules,{"nova_portrait_adapter":SimpleNamespace(animate=mock_animate)}), patch.object(n,"run",side_effect=self.fake_run), patch.object(n,"make_comparison",side_effect=compare):
            report=n.workflow(self.video,self.drive,self.root,char)
            self.assertEqual(report["status"],"comparison_ready")
            self.assertEqual(mock_animate.call_count,2)
            self.assertEqual(mock_animate.call_args_list[0].args[1],self.video)
            self.assertTrue(str(mock_animate.call_args_list[1].args[1]).endswith("stabilized_driver.mp4"))
            n.workflow(self.video,self.drive,self.root,char)
            self.assertEqual(mock_animate.call_count,2)

    def test_quality(self):
        q=n.quality(DATA)
        self.assertEqual(q["coverage_percent"]["hands"],0)
        self.assertEqual(len(q["warnings"]),2)

    def test_hash_changes(self):
        a=n.digest(self.video)
        self.video.write_bytes(b"different")
        self.assertNotEqual(a,n.digest(self.video))


if __name__=="__main__":
    unittest.main()
