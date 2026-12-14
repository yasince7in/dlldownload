import tempfile
import unittest
from pathlib import Path
from soundtrack import finish_soundtrack

class SoundtrackTests(unittest.TestCase):
    def test_resume(self):
        with tempfile.TemporaryDirectory() as d:
            movie=Path(d)/"movie.mp4"
            music=Path(d)/"music.wav"
            movie.write_bytes(b"movie")
            music.write_bytes(b"music")
            self.assertEqual(finish_soundtrack({},movie),movie)
            config={"soundtrack":str(music)}
            def mixer(v,m,o):
                o.write_bytes(b"mixed")
            output=finish_soundtrack(config,movie,mixer)
            self.assertEqual(finish_soundtrack(config,movie,lambda *a:self.fail("Already mixed")),output)
            music.write_bytes(b"changed")
            with self.assertRaises(RuntimeError):
                finish_soundtrack(config,movie,mixer)
