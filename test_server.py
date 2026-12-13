import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from server import Handler

class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.base = "http://127.0.0.1:" + str(cls.server.server_port)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def post(self, data, origin=None):
        headers = {"Content-Type": "application/json"}
        if origin:
            headers["Origin"] = origin
        return urlopen(Request(self.base + "/api/plan", data=json.dumps(data).encode(), headers=headers), timeout=5)

    def test_health(self):
        with urlopen(self.base + "/api/health", timeout=5) as response:
            self.assertEqual(json.load(response)["status"], "ok")

    def test_plan(self):
        with self.post({"character": "Riza", "voice": "Turkish", "scenes": ["Walks"]}) as response:
            self.assertEqual(json.load(response)["scenes"][0]["id"], 1)

    def test_invalid(self):
        with self.assertRaises(HTTPError) as error:
            self.post({"character": "Riza"})
        self.assertEqual(error.exception.code, 400)
        error.exception.close()

    def test_cross_origin(self):
        with self.assertRaises(HTTPError) as error:
            self.post({}, "https://example.com")
        self.assertEqual(error.exception.code, 403)
        error.exception.close()

if __name__ == "__main__":
    unittest.main()
