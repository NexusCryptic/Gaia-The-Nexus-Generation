import os
import unittest
from unittest.mock import patch

import ecosystem_api


class EcosystemOpenAITests(unittest.TestCase):
    def test_status_never_exposes_key(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "secret-test-value"}):
            result = ecosystem_api.status()
        self.assertTrue(result["configured"])
        self.assertNotIn("secret-test-value", repr(result))
        self.assertEqual(result["key_location"], "server_environment_only")

    def test_context_rejects_wrong_types(self):
        with self.assertRaises(ValueError):
            ecosystem_api._context({"stats": [], "logs": []})

    def test_context_limits_log_items(self):
        result = ecosystem_api._context({
            "stats": {"plant": 4, "herbivore": 2, "carnivore": 1},
            "logs": ["event-%d" % i for i in range(20)],
        })
        self.assertIn("event-7", result)
        self.assertNotIn("event-8", result)

    def test_unknown_operation_rejected_without_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                ecosystem_api.handle("not-a-route", {})

    def test_event_modifiers_are_bounded(self):
        with patch.object(ecosystem_api, "_generate", return_value={
            "eventName": "Invalid event", "description": "out of range",
            "plantGrowthModifier": 9, "animalDecayModifier": 1,
        }):
            with self.assertRaises(RuntimeError):
                ecosystem_api.handle("event", {"stats": {}, "logs": []})

    def test_evolution_color_is_validated(self):
        with patch.object(ecosystem_api, "_generate", return_value={
            "newName": "Unsafe", "newColor": "red; background:url(x)",
            "speedMultiplier": 1, "description": "invalid color",
        }):
            with self.assertRaises(RuntimeError):
                ecosystem_api.handle("evolution", {
                    "species": "herbivore", "currentName": "Herbivore",
                })


if __name__ == "__main__":
    unittest.main()
