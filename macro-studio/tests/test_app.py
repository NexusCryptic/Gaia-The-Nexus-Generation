import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app

class MacroStudioTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        app.DB_PATH = Path(self.temp.name) / "test.sqlite3"
        app.database().close()

    def tearDown(self):
        self.temp.cleanup()

    def test_prompt_is_deterministic(self):
        scene = {"category":"insect","subject":"butterfly wing scales"}
        self.assertEqual(app.compose_prompt(scene), app.compose_prompt(scene))
        self.assertIn("butterfly wing scales", app.compose_prompt(scene))

    def test_invalid_category_rejected(self):
        with self.assertRaises(ValueError):
            app.validate_scene({"category":"unknown"})

    def test_prompt_rejects_oversized_field(self):
        with self.assertRaises(ValueError):
            app.validate_scene({"detail":"x" * 241})

    def test_preset_round_trip(self):
        scene = {"category":"botanical","subject":"moss"}
        result = app.save_preset("Moss study", scene)
        self.assertTrue(result["saved"])
        presets = app.list_presets()
        self.assertEqual(presets[0]["name"], "Moss study")
        self.assertEqual(presets[0]["scene"]["subject"], "moss")

    def test_duplicate_preset_name_is_database_constraint(self):
        app.save_preset("One", {"subject":"leaf"})
        with self.assertRaises(Exception):
            app.save_preset("One", {"subject":"flower"})

if __name__ == "__main__":
    unittest.main()
