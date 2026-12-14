import unittest
from types import SimpleNamespace
from nova_wan_generate import graph,compatible_graph

class WanGraphTest(unittest.TestCase):
    def test_graph(self):
        g=graph("A cinematic street","ref.png")
        self.assertEqual(g["8"]["inputs"]["start_image"],["7",0])
        self.assertEqual(g["11"]["inputs"]["fps"],24)
        self.assertNotIn("start_image",graph("A street")["8"]["inputs"])
        for kwargs in ({"width":641},{"frames":48}):
            with self.assertRaises(ValueError): graph("test",**kwargs)
    def test_schema(self):
        g={"1":{"class_type":"SaveVideo","inputs":{"video":["2",0],"filename_prefix":"Nova","format":"mp4","codec":"h264"}}}
        schema={"SaveVideo":{"input":{"required":{"video":["VIDEO"],"filename_prefix":["STRING"],"format":[["auto","mp4"]],"format.codec":[["auto","h264"]]}}}}
        engine=SimpleNamespace(capabilities=lambda:schema)
        result=compatible_graph(engine,g)
        self.assertEqual(result["1"]["inputs"]["format.codec"],"auto")
        self.assertNotIn("codec",result["1"]["inputs"])
        with self.assertRaises(ValueError): compatible_graph(engine,{"1":{"class_type":"Missing","inputs":{}}})
if __name__=="__main__": unittest.main()
