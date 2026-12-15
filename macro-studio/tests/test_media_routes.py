import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app

class MacroStudioMediaRouteTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        app.DB_PATH = Path(self.temp.name) / "studio.sqlite3"
        app.database().close()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:%s" % self.server.server_port

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp.cleanup()

    def test_media_and_golden_army_pages_and_modules_are_served(self):
        for route, marker in (
            ("/media/", "GAIA // MEDIA STAGES"),
            ("/golden-army/", "GOLDEN ARMY PIPE-THROUGH"),
            ("/lattice/", "CORTEX LATTICE"),
            ("/runtime/GoldenArmy_Nexus_Integrated_Runtime_v1.js", "GoldenArmyIntegratedRuntime"),
        ):
            with self.subTest(route=route):
                with urlopen(self.base + route) as response:
                    self.assertEqual(response.status, 200)
                    self.assertIn(marker, response.read().decode("utf-8"))

    def test_media_page_exposes_receipt_history(self):
        with urlopen(self.base + "/media/") as response:
            page = response.read().decode("utf-8")
        self.assertIn('id="loadHistory"', page)
        self.assertIn('id="historyView"', page)

    def test_static_mount_rejects_path_traversal(self):
        with self.assertRaises(HTTPError) as error:
            urlopen(self.base + "/media/%2e%2e/app.py")
        self.assertEqual(error.exception.code, 403)

    def test_media_receipt_round_trip(self):
        receipt = {
            "schema": "gaia.media.receipt.v1",
            "createdAt": "2026-12-15T00:00:00Z",
            "operation": "canvas-image-transform",
            "source": {"name": "source.png", "mime": "image/png", "bytes": 12, "sha256": "a" * 64},
            "output": {"name": "source.gaia.png", "mime": "image/png", "bytes": 9, "sha256": "b" * 64},
            "parameters": {"brightness": 100, "contrast": 110, "saturation": 90},
        }
        request = Request(self.base + "/api/media/receipts", data=json.dumps(receipt).encode(), headers={"Content-Type": "application/json"}, method="POST")
        with urlopen(request) as response:
            saved = json.loads(response.read())
            self.assertEqual(response.status, 201)
            self.assertTrue(saved["saved"])
            self.assertEqual(len(saved["id"]), 32)
        with urlopen(self.base + "/api/media/receipts") as response:
            records = json.loads(response.read())["receipts"]
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["receipt"]["source"]["sha256"], "a" * 64)

    def test_optics_api_computes_dof_fov_focus_stack_and_exposure(self):
        payload = {
            "aperture_f_number": 5.6,
            "circle_of_confusion_mm": 0.03,
            "magnification": 1.0,
            "sensor_width_mm": 36,
            "sensor_height_mm": 24,
            "subject_depth_mm": 2,
            "overlap": 0.25,
            "from_f_number": 5.6,
            "to_f_number": 8,
        }
        request = Request(self.base + "/api/optics/estimate", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
        with urlopen(request) as response:
            result = json.loads(response.read())
        self.assertAlmostEqual(result["depth_of_field_mm"], 0.672)
        self.assertEqual(result["field_of_view_mm"], {"width_mm": 36.0, "height_mm": 24.0})
        self.assertEqual(result["focus_stack"]["frames"], 4)
        self.assertLess(result["exposure_compensation_stops"], 0)

    def test_media_receipt_rejects_invalid_digest(self):
        receipt = {
            "schema": "gaia.media.receipt.v1",
            "operation": "mediarecorder-trim",
            "source": {"name": "source.mp4", "bytes": 1, "sha256": "bad"},
            "output": {"name": "out.webm", "bytes": 1, "sha256": "b" * 64},
        }
        request = Request(self.base + "/api/media/receipts", data=json.dumps(receipt).encode(), headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(HTTPError) as error:
            urlopen(request)
        self.assertEqual(error.exception.code, 400)

if __name__ == "__main__":
    unittest.main()
