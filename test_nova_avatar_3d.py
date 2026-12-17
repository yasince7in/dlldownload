import json,math,struct,subprocess,tempfile,unittest
from pathlib import Path
from nova_avatar_3d import export, transform, coordinates, poses
from test_nova_avatar_v2 import fixture

class ThreeDTest(unittest.TestCase):
    def test_quaternion(self):
        for b in ((0,1,0),(0,-1,0),(1,0,0),(0,0,1)):
            t,q,s=transform((0,0,0),b,.1)
            self.assertAlmostEqual(sum(v*v for v in q),1)
            self.assertGreater(s[1],.5)
    def test_missing_hidden(self):
        self.assertTrue(all(x[2]==(0.,0.,0.) for x in poses({})))
    def test_depth(self):
        f=fixture();f["pose"][0][11][2]=-.1
        self.assertGreater(coordinates(f,1.5)[11][2],0)
    def test_glb(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);v=p/"v.mp4";m=p/"m.json";o=p/"o.glb"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=s=160x120:r=25","-frames:v","2",
                           "-threads","1","-c:v","libx264",str(v)],check=True)
            a=fixture();b=fixture();b["pose"][0][15][0]+=.1
            m.write_text(json.dumps({"summary":{"fps":25},"frames":[a,b]}))
            result=export(m,v,o)
            raw=o.read_bytes()
            magic,version,size=struct.unpack_from("<4sII",raw)
            self.assertEqual((magic,version,size),(b"glTF",2,len(raw)))
            n,kind=struct.unpack_from("<I4s",raw,12)
            self.assertEqual(kind,b"JSON")
            g=json.loads(raw[20:20+n])
            self.assertEqual(len(g["nodes"]),result["nodes"])
            self.assertEqual(len(g["animations"][0]["channels"]),3*result["nodes"])
            self.assertEqual(g["accessors"][3]["count"],2)
            with self.assertRaises(FileExistsError):export(m,v,o)

if __name__=="__main__":unittest.main()
