import unittest

from atlas.dependencies import DEPENDENCIES, dependency_snapshot, plan_operation, validate_graph


class DependencyTests(unittest.TestCase):
    def test_graph_is_acyclic(self):
        self.assertTrue(validate_graph()["valid"])

    def test_cycle_is_rejected(self):
        self.assertFalse(validate_graph({"a": ("b",), "b": ("a",)})["valid"])

    def test_unknown_dependency_is_rejected(self):
        self.assertFalse(validate_graph({"a": ("missing",)})["valid"])

    def test_remote_provider_is_not_ready_just_because_configured(self):
        registry = {"providers": [
            {"provider": "atlas", "state": "local"},
            {"provider": "omniaudio_ava", "state": "configured", "endpoint_configured": True},
        ]}
        rows = {row["provider"]: row for row in dependency_snapshot(registry)["providers"]}
        self.assertEqual(rows["atlas"]["state"], "ready")
        self.assertEqual(rows["omniaudio_ava"]["state"], "configured_unverified")

    def test_operation_is_fail_closed(self):
        registry = {"providers": [{"provider": "atlas", "state": "local"}]}
        plan = plan_operation("audio.transcribe", registry)
        self.assertTrue(plan["accepted"])
        self.assertFalse(plan["executable"])
        self.assertEqual(plan["owner"], "omniaudio_ava")

    def test_unknown_operation_is_rejected(self):
        self.assertFalse(plan_operation("shell.exec", {"providers": []})["accepted"])


if __name__ == "__main__":
    unittest.main()
