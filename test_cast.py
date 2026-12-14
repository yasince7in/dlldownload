import tempfile
import unittest
from pathlib import Path
from project_pipeline import run_project

class CastTests(unittest.TestCase):
    def test_cast(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            asset=root/"engine"
            asset.touch()
            cast={}
            for name in ("a","b"):
                voice=root/(name+".onnx")
                ref=root/(name+".png")
                for p in (voice,ref,Path(str(voice)+".json")):
                    p.write_bytes(name.encode())
                cast[name]={"voice_model":str(voice),"reference":str(ref)}
            config={k:str(asset) for k in ("render_engine","lip_engine","quality_engine")}
            config.update(characters=cast,thresholds={},scenes=[{"character":n,"prompt":"scene","dialogue":"hello"} for n in cast])
            seen=[]
            def produce(render,dialogue,voice,ref,lip,quality,thresholds,target):
                seen.append((voice.stem,ref.stem))
                target.write_bytes(b"clip")
                return {"accepted":True}
            def assemble(clips,target):
                target.write_bytes(b"movie")
            self.assertTrue(run_project(config,root/"work",produce,assemble)["completed"])
            self.assertEqual(seen,[("a","a"),("b","b")])
