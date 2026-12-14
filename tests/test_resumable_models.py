import hashlib
import io
import tempfile
import unittest
from pathlib import Path
from nova_model_installer import install_resumable

class Response(io.BytesIO):
    def __init__(self,data,status=200,headers=None):
        super().__init__(data)
        self.status=status
        self.headers=headers or {}
    def getcode(self):return self.status
    def geturl(self):return "https://example.org/model"

class ResumeTests(unittest.TestCase):
    def test_resume(self):
        data=b"abcdef"
        asset={"path":"model.bin","url":"https://example.org/model","size":len(data),"sha256":hashlib.sha256(data).hexdigest()}
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(OSError):
                install_resumable(root,asset,lambda *a,**k:Response(data[:3]))
            def resume(req,**kwargs):
                self.assertEqual(req.get_header("Range"),"bytes=3-")
                return Response(data[3:],206,{"Content-Range":"bytes 3-5/6"})
            install_resumable(root,asset,resume)
            self.assertEqual((Path(root)/"model.bin").read_bytes(),data)
    def test_bad_hash_preserves_original(self):
        asset={"path":"model.bin","url":"https://example.org/model","size":3,"sha256":hashlib.sha256(b"abc").hexdigest()}
        with tempfile.TemporaryDirectory() as root:
            dest=Path(root)/"model.bin"
            dest.write_bytes(b"old")
            with self.assertRaises(ValueError):
                install_resumable(root,asset,lambda *a,**k:Response(b"bad"))
            self.assertEqual(dest.read_bytes(),b"old")
            self.assertFalse(list(Path(root).glob("*.part")))

    def test_invalid_range_preserves_partial(self):
        data=b"abcdef"
        asset={"path":"model.bin","url":"https://example.org/model","size":6,"sha256":hashlib.sha256(data).hexdigest()}
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(OSError):
                install_resumable(root,asset,lambda *a,**k:Response(data[:3]))
            with self.assertRaises(ValueError):
                install_resumable(root,asset,lambda *a,**k:Response(data[3:],206,{"Content-Range":"bytes 2-4/6"}))
            self.assertEqual(next(Path(root).glob("*.part")).read_bytes(),data[:3])
    def test_server_ignores_range(self):
        data=b"abcdef"
        asset={"path":"model.bin","url":"https://example.org/model","size":6,"sha256":hashlib.sha256(data).hexdigest()}
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(OSError):
                install_resumable(root,asset,lambda *a,**k:Response(data[:3]))
            install_resumable(root,asset,lambda *a,**k:Response(data))
            self.assertEqual((Path(root)/"model.bin").read_bytes(),data)

    def test_retry_resumes_without_redownloading(self):
        from nova_model_installer import install_with_retry
        data=b"abcdef"
        asset={"path":"model.bin","url":"https://example.org/model","size":6,"sha256":hashlib.sha256(data).hexdigest()}
        calls=[]
        waits=[]
        def opener(req,**kwargs):
            calls.append(req.get_header("Range"))
            return Response(data[:3]) if len(calls)==1 else Response(data[3:],206,{"Content-Range":"bytes 3-5/6"})
        with tempfile.TemporaryDirectory() as root:
            install_with_retry(root,asset,opener,sleep=waits.append)
            self.assertEqual(calls,[None,"bytes=3-"])
            self.assertEqual(waits,[1])
            self.assertEqual((Path(root)/"model.bin").read_bytes(),data)
    def test_integrity_error_not_retried(self):
        from nova_model_installer import install_with_retry
        asset={"path":"model.bin","url":"https://example.org/model","size":3,"sha256":hashlib.sha256(b"abc").hexdigest()}
        calls=[]
        def opener(*args,**kwargs):
            calls.append(1)
            return Response(b"bad")
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(ValueError):
                install_with_retry(root,asset,opener,sleep=lambda _:None)
            self.assertEqual(len(calls),1)
