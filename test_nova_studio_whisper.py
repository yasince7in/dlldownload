import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import nova_studio as studio

class WhisperConfigTest(unittest.TestCase):
    def test_default_and_explicit_model(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(studio,"ROOT",Path(tmp)), patch.dict(os.environ,{},clear=True):
            self.assertIsNone(studio.local_whisper_model())
            model=Path(tmp)/"models"/"whisper"
            model.mkdir(parents=True)
            with self.assertRaises(ValueError):
                studio.local_whisper_model()
            (model/"model.bin").touch()
            with patch("importlib.util.find_spec",return_value=None):
                with self.assertRaises(ValueError):
                    studio.local_whisper_model()
            with patch("importlib.util.find_spec",return_value=object()):
                self.assertEqual(studio.local_whisper_model(),model.resolve())
                with patch.dict(os.environ,{"NOVA_WHISPER_MODEL":str(model/"missing")}):
                    with self.assertRaises(ValueError):
                        studio.local_whisper_model()

if __name__=="__main__":
    unittest.main()
