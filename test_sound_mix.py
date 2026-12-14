import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from sound_mix import mix

class SoundMixTests(unittest.TestCase):
    @patch("sound_mix.subprocess.run")
    def test_mix(self,run):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            video=root/"video.mp4"
            music=root/"music.wav"
            output=root/"final.mp4"
            video.touch()
            music.touch()
            def fake(args,**kwargs):
                self.assertIn("sidechaincompress",args[args.index("-filter_complex")+1])
                Path(args[-1]).write_bytes(b"mixed")
            run.side_effect=fake
            self.assertEqual(mix(video,music,output).read_bytes(),b"mixed")
            with self.assertRaises(FileExistsError):
                mix(video,music,output)
