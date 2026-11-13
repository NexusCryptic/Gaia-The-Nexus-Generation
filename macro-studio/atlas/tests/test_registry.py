import unittest
from unittest.mock import patch

from atlas.registry import snapshot


class RegistryTests(unittest.TestCase):
    def test_github_is_connector_only_not_local_execution(self):
        providers = {item["provider"]: item for item in snapshot()["providers"]}
        self.assertEqual(providers["github"]["state"], "connector_only")
        self.assertFalse(providers["github"]["execution_enabled"])

    def test_configured_remote_endpoint_is_not_execution_enabled(self):
        with patch.dict("os.environ", {"GAIA_OMNIAUDIO_ENDPOINT": "https://provider.example/api"}):
            providers = {item["provider"]: item for item in snapshot()["providers"]}
            self.assertEqual(providers["omniaudio_ava"]["state"], "configured")
            self.assertTrue(providers["omniaudio_ava"]["endpoint_configured"])
            self.assertFalse(providers["omniaudio_ava"]["execution_enabled"])


if __name__ == "__main__":
    unittest.main()
