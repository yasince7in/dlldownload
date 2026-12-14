import hashlib
import io
import tempfile
import unittest
from pathlib import Path
from nova_model_installer import install

class Response(io.BytesIO):
    def geturl(self): return "https://example.com/model"

class InstallerTest(unittest.TestCase):
    def test_install_and_cache(self):
        data=b"test model"
        asset={"path":"models/test.safetensors","url":"https://example.com/model","size":len(data),"sha256":hashlib.sha256(data).hexdigest()}
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(install(root,asset,lambda *a,**k:Response(data))["status"],"installed")
            self.assertEqual(install(root,asset,None)["status"],"cached")
            with self.assertRaises(ValueError):
                install(root,{**asset,"sha256":"0"*64},lambda *a,**k:Response(data))
            self.assertEqual((Path(root)/asset["path"]).read_bytes(),data)
            with self.assertRaises(ValueError):
                install(root,{**asset,"path":"../escape"},None)
if __name__=="__main__": unittest.main()
