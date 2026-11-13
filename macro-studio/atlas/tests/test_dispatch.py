import unittest

from atlas.dispatch import dispatch_local


class DispatchTests(unittest.TestCase):
    def test_local_airfoil_operation_executes(self):
        result = dispatch_local("airfoil.naca4", {"designation": "0012", "points": 11})
        self.assertEqual(result["status"], "succeeded")
        self.assertEqual(result["result"]["designation"], "0012")

    def test_local_io_decode_executes(self):
        result = dispatch_local("io.decode", {"kind": "text", "value": "GAIA"})
        self.assertEqual(result["status"], "succeeded")
        self.assertEqual(result["result"]["value"], "GAIA")

    def test_missing_operation_is_rejected(self):
        result = dispatch_local(None, {})
        self.assertEqual(result["status"], "rejected")

    def test_unregistered_operation_is_rejected(self):
        result = dispatch_local("shell.exec", {"command": "whoami"})
        self.assertEqual(result["status"], "rejected")

    def test_remote_operation_is_blocked(self):
        result = dispatch_local("audio.transcribe", {"value": "not sent"})
        self.assertEqual(result["status"], "blocked")

    def test_declared_but_unimplemented_operation_is_not_faked(self):
        result = dispatch_local("scene.validate", {"scene": {}})
        self.assertEqual(result["status"], "unimplemented")


if __name__ == "__main__":
    unittest.main()
