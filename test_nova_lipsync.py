import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from nova_lipsync import synchronize

class LipSyncTest(unittest.TestCase):
    def test_sync(self):
        class Engine:
            def generate(self,workflow,path):
                path.write_bytes(b"simulated video")
                return path
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            video=root/"source.mp4"
            audio=root/"voice.wav"
            output=root/"output.mp4"
            video.touch()
            audio.touch()
            args=(Engine(),{"1":{"inputs":{"video":"","audio":""}}},{"video":["1","video"],"audio":["1","audio"]},{},video,audio,output,lambda p:p.name)
            with patch("nova_lipsync.duration",side_effect=[3,2,3]):
                self.assertEqual(synchronize(*args),output)
            with patch("nova_lipsync.duration",side_effect=[3,2,4]):
                with self.assertRaises(ValueError): synchronize(*args)
            self.assertEqual(output.read_bytes(),b"simulated video")
if __name__=="__main__": unittest.main()
