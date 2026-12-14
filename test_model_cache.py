import sys
import unittest
from unittest.mock import Mock, patch
from speech_quality import load_model, release_model

class ModelCacheTests(unittest.TestCase):
    def test_reuse(self):
        release_model()
        factory = Mock()
        module = Mock(WhisperModel=factory)
        try:
            with patch.dict(sys.modules, {"faster_whisper":module}):
                self.assertIs(load_model("local","cpu"),load_model("local","cpu"))
                factory.assert_called_once()
                release_model()
                load_model("local","cpu")
                self.assertEqual(factory.call_count,2)
        finally:
            release_model()
