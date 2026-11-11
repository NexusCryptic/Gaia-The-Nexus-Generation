import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import optics, archive, workflows

class OpticsTests(unittest.TestCase):
    def test_macro_dof_known_value(self):
        self.assertAlmostEqual(optics.macro_depth_of_field_mm(8, 0.03, 1), 0.96)
    def test_fov_at_one_to_one(self):
        self.assertEqual(optics.field_of_view_mm(36, 24, 1), {"width_mm":36.0,"height_mm":24.0})
    def test_exposure_stops(self):
        self.assertAlmostEqual(optics.exposure_compensation_stops(2.8, 4), -1.0291463457, places=6)
    def test_focus_stack(self):
        result = optics.focus_stack_estimate(2, 0.5, 0.2)
        self.assertEqual(result["frames"], 5)
    def test_reject_invalid_optics(self):
        with self.assertRaises(ValueError):
            optics.macro_depth_of_field_mm(0, 0.03, 1)

class ArchiveTests(unittest.TestCase):
    def test_register_and_verify_then_detect_change(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "assets"; root.mkdir()
            db = Path(temp) / "archive.sqlite3"
            (root / "sample.bin").write_bytes(b"gaia")
            archive.init_archive(db)
            record = archive.register_asset(root, db, "sample.bin")
            self.assertTrue(archive.verify_asset(root, record)["valid"])
            (root / "sample.bin").write_bytes(b"changed")
            self.assertFalse(archive.verify_asset(root, record)["valid"])
    def test_reject_path_escape(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "assets"; root.mkdir()
            with self.assertRaises(ValueError):
                archive.register_asset(root, Path(temp) / "db.sqlite", "../outside")

class WorkflowTests(unittest.TestCase):
    def test_deterministic_topological_plan(self):
        wf = {"nodes":[{"id":"render"},{"id":"capture"},{"id":"review"}],
              "edges":[{"from":"capture","to":"render"},{"from":"render","to":"review"}]}
        self.assertEqual(workflows.validate_workflow(wf)["order"], ["capture","render","review"])
        self.assertEqual(workflows.plan_workflow(wf)["execution"], "not_started")
    def test_cycle_rejected(self):
        wf = {"nodes":[{"id":"a"},{"id":"b"}],
              "edges":[{"from":"a","to":"b"},{"from":"b","to":"a"}]}
        with self.assertRaises(ValueError):
            workflows.validate_workflow(wf)

if __name__ == "__main__":
    unittest.main()
