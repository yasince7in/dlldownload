import unittest
from unittest.mock import patch
from comfy_adapter import submit
from job_status import status

class AdapterTests(unittest.TestCase):
    @patch("comfy_adapter.request")
    def test_submit(self, request):
        request.return_value = {"prompt_id": "example"}
        workflow = {"6": {"class_type": "CLIPTextEncode", "inputs": {"text": "old"}}}
        self.assertEqual(submit(workflow, "6", "new")["prompt_id"], "example")
        self.assertEqual(workflow["6"]["inputs"]["text"], "old")
        self.assertEqual(request.call_args.args[1]["prompt"]["6"]["inputs"]["text"], "new")

    @patch("comfy_adapter.request")
    def test_invalid_node(self, request):
        with self.assertRaises(ValueError):
            submit({"6": {"class_type": "Other"}}, "6", "new")
        request.assert_not_called()

    @patch("job_status.request")
    def test_missing_history(self, request):
        request.return_value = {}
        self.assertEqual(status("12345678-1234-1234-1234-123456789abc")["state"], "not_in_history")

if __name__ == "__main__":
    unittest.main()
