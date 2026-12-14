import hashlib
import io
import tempfile
import unittest
from pathlib import Path
from model_install import install_asset
class Response(io.BytesIO):
    def geturl(self): return "https://example.org/model"
class ModelTests(unittest.TestCase):
    def test_install(self):
        with tempfile.TemporaryDirectory() as d:
            a={"name":"model.bin","url":"https://example.org/model","sha256":hashlib.sha256(b"abc").hexdigest(),"bytes":3}
            path=install_asset(d,a,lambda *args,**kw:Response(b"abc"))
            self.assertEqual(path.read_bytes(),b"abc")
            self.assertEqual(install_asset(d,a),path)
            with self.assertRaises(ValueError): install_asset(d,dict(a,name="../bad"))
            with self.assertRaises(ValueError): install_asset(d,dict(a,name="bad.bin"),lambda *args,**kw:Response(b"xyz"))
            self.assertFalse((Path(d)/"bad.bin").exists())
