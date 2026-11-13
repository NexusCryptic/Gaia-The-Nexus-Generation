import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen

from atlas.server import Handler


class AtlasHttpSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = "http://127.0.0.1:" + str(cls.httpd.server_address[1])

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join(timeout=2)

    def get(self, path):
        with urlopen(self.base + path, timeout=3) as response:
            return response.status, response.headers.get("Content-Type", ""), response.read()

    def post(self, path, payload):
        data = json.dumps(payload).encode("utf-8")
        request = Request(self.base + path, data=data,
                          headers={"Content-Type": "application/json"},
                          method="POST")
        with urlopen(request, timeout=3) as response:
            return response.status, json.loads(response.read().decode("utf-8"))

    def test_health_and_dependency_endpoints(self):
        status, content_type, raw = self.get("/api/atlas/health")
        self.assertEqual(status, 200)
        self.assertIn("application/json", content_type)
        self.assertTrue(json.loads(raw)["ok"])

        status, _, raw = self.get("/api/atlas/dependencies")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(raw)["valid_graph"])

    def test_singularity_assets_are_served_with_accessible_markup(self):
        status, content_type, raw = self.get("/singularity/")
        html = raw.decode("utf-8")
        self.assertEqual(status, 200)
        self.assertIn("text/html", content_type)
        self.assertIn('aria-live="polite"', html)
        self.assertIn("S.O.S", html)
        self.assertIn("Cryptic", html)

        status, content_type, raw = self.get("/singularity/app.js")
        self.assertEqual(status, 200)
        self.assertIn("javascript", content_type)
        self.assertIn("/api/atlas/health", raw.decode("utf-8"))

        status, content_type, raw = self.get("/singularity/manifest.json")
        self.assertEqual(status, 200)
        self.assertIn("json", content_type)
        self.assertEqual(json.loads(raw)["start_url"], "/singularity/")

    def test_webtv_page_is_served(self):
        status, content_type, raw = self.get("/webtv/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", content_type)
        self.assertIn("GAIA", raw.decode("utf-8"))

    def test_native_airfoil_dispatch_round_trip(self):
        status, result = self.post("/api/atlas/dispatch", {
            "operation": "airfoil.naca4",
            "payload": {"designation": "0012", "points": 11}
        })
        self.assertEqual(status, 200)
        self.assertEqual(result["status"], "succeeded")
        self.assertEqual(result["result"]["designation"], "0012")

    def test_unknown_operation_is_rejected_over_http(self):
        request = Request(self.base + "/api/atlas/dispatch",
                          data=json.dumps({"operation": "shell.exec", "payload": {}}).encode(),
                          headers={"Content-Type": "application/json"},
                          method="POST")
        with self.assertRaises(Exception) as context:
            urlopen(request, timeout=3)
        self.assertIn("422", str(context.exception))


if __name__ == "__main__":
    unittest.main()
