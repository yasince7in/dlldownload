import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from postproduction import finish_effects
class EffectsTests(unittest.TestCase):
    def test_resume(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            movie=p/"movie.mp4"
            sound=p/"effect.wav"
            movie.write_bytes(b"movie")
            sound.write_bytes(b"sound")
            config={"effects":[{"file":str(sound),"start":0.2}]}
            with patch("postproduction.mix_effects",side_effect=lambda v,e,o:o.write_bytes(b"mixed")) as mix:
                output=finish_effects(config,movie)
                self.assertEqual(finish_effects(config,movie),output)
                self.assertEqual(mix.call_count,1)
                sound.write_bytes(b"changed")
                with self.assertRaises(RuntimeError): finish_effects(config,movie)
