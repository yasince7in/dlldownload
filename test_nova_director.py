import unittest
from nova_director import validate,compile_production
class DirectorTest(unittest.TestCase):
    def test_plan(self):
        cast={"Riza":"Blue shirt"}
        plan={"scenes":[{"visual":"Room","camera":"Wide","lighting":"Soft","seconds":4,"dialogue":[{"character":"Riza","text":"Ne oluyor?"}]}]}
        template={"1":{"inputs":{"text":"","image":""}}}
        result=compile_production(plan,cast,template,{"prompt":["1","text"],"reference":["1","image"]},{"reference":""},"ref.png")
        self.assertIn("Blue shirt",result["scenes"][0]["values"]["prompt"])
        self.assertEqual(result["scenes"][0]["dialogue"][0]["text"],"Ne oluyor?")
        plan["scenes"][0]["dialogue"][0]["character"]="Unknown"
        with self.assertRaises(ValueError): validate(plan,cast)
if __name__=="__main__": unittest.main()
