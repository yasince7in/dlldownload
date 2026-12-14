import io
import json
import unittest
from nova_model_registry import resolve

class RegistryTest(unittest.TestCase):
    def test_metadata(self):
        rev="a"*40
        data={"sha":rev,"siblings":[{"rfilename":"video.safetensors","lfs":{"sha256":"b"*64,"size":123}}]}
        opener=lambda *a,**k:io.BytesIO(json.dumps(data).encode())
        result=resolve("owner/model",rev,"video.safetensors","models/video.safetensors",opener)
        self.assertEqual(result["size"],123)
        self.assertEqual(result["sha256"],"b"*64)
        with self.assertRaises(ValueError):
            resolve("owner/model","c"*40,"video.safetensors","models/video.safetensors",opener)
        with self.assertRaises(ValueError):
            resolve("owner/model","main","video.safetensors","models/video.safetensors",opener)
if __name__=="__main__": unittest.main()
