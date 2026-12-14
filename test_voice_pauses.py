import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from voice import synthesize
class VoicePauseTests(unittest.TestCase):
    def test_segments(self):
        with tempfile.TemporaryDirectory() as d:
            with patch("voice._synthesize") as render,patch("voice.join_segments") as join:
                synthesize("Rıza… Ne yaptın... Söyle!", "model",Path(d)/"out.wav")
                self.assertEqual([c.args[0] for c in render.call_args_list],["Rıza","Ne yaptın","Söyle!"])
                self.assertEqual([p for _,p in join.call_args.args[0]],[0.35,0.35,0])
