import tempfile
import unittest
import json
from pathlib import Path
from unittest.mock import patch
from musetalk_runner import run

class MuseTalkTests(unittest.TestCase):
    @patch("musetalk_runner.subprocess.run")
    def test_local_task(self, execute):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            video, audio, python = [root / n for n in ("video.mp4","audio.wav","python")]
            for p in (video,audio,python):
                p.touch()
            def fake(args, **kwargs):
                task = json.loads(Path(args[args.index("--inference_config")+1]).read_text())
                self.assertEqual(task["task_0"]["audio_path"],str(audio))
                results = Path(args[args.index("--result_dir")+1])
                (results / "result.mp4").write_bytes(b"test")
            execute.side_effect = fake
            target = root / "output.mp4"
            run(video,audio,target,{"checkout":str(root),"python":str(python)})
            self.assertEqual(target.read_bytes(),b"test")
