import unittest
from nova_video_workflow import bind_workflow

class WorkflowTest(unittest.TestCase):
    def test_binding(self):
        template={"1":{"class_type":"CLIPTextEncode","inputs":{"text":"old","clip":["2",0]}}}
        result=bind_workflow(template,{"prompt":["1","text"]},{"prompt":"cinematic portrait"})
        self.assertEqual(result["1"]["inputs"]["text"],"cinematic portrait")
        self.assertEqual(template["1"]["inputs"]["text"],"old")
        self.assertEqual(result["1"]["inputs"]["clip"],["2",0])
        with self.assertRaises(ValueError):
            bind_workflow(template,{"prompt":["1","clip"]},{"prompt":"broken"})
        with self.assertRaises(ValueError):
            bind_workflow(template,{"prompt":["1","text"]},{})
if __name__=="__main__": unittest.main()
