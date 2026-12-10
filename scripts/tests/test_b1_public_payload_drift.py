import importlib.util
import pathlib
import tempfile
import unittest

MODULE_PATH = pathlib.Path(__file__).parents[1] / "verify_b1_public_payload.py"
SPEC = importlib.util.spec_from_file_location("verify_b1_public_payload", MODULE_PATH)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class B1PublicPayloadTests(unittest.TestCase):
    def fixture(self, td):
        content = pathlib.Path(td) / "content"
        package = content / "123456789"
        package.mkdir(parents=True)
        (package / "filelist.xml").write_text('<contentpackage name="X"/>', encoding="utf-8")
        (package / "payload.txt").write_bytes(b"abc")
        tree = MOD.treehash(package)
        lock = {
            "product_revision": 19,
            "game_version": "1.15.38.1",
            "composition_sha256": "a" * 64,
            "workshop_count": 26,
            "workshop": [{"id": "123456789", "name": "X", "tree_sha256": tree}]
            + [
                {"id": str(200000000 + i), "name": f"F{i}", "tree_sha256": "b" * 64}
                for i in range(25)
            ],
        }
        plan = {
            "candidate": {"composition_sha256": "a" * 64, "active_workshop_count": 26},
            "active_order": {"workshop_ids": [row["id"] for row in lock["workshop"]]},
        }
        return content, package, lock, plan

    def test_tree_match(self):
        with tempfile.TemporaryDirectory() as td:
            content, package, lock, plan = self.fixture(td)
            row = MOD.inspect([content], lock["workshop"][0])
            self.assertEqual("MATCH", row["result"])

    def test_tree_drift(self):
        with tempfile.TemporaryDirectory() as td:
            content, package, lock, plan = self.fixture(td)
            (package / "payload.txt").write_bytes(b"changed")
            row = MOD.inspect([content], lock["workshop"][0])
            self.assertEqual("DRIFT", row["result"])

    def test_lock_shape_is_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            _, _, lock, plan = self.fixture(td)
            MOD.validate_lock(lock, plan)
            lock["workshop"].pop()
            with self.assertRaises(ValueError):
                MOD.validate_lock(lock, plan)

    def test_release_plan_order_mismatch_is_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            _, _, lock, plan = self.fixture(td)
            plan["active_order"]["workshop_ids"][0] = "987654321"
            with self.assertRaises(ValueError):
                MOD.validate_lock(lock, plan)


if __name__ == "__main__":
    unittest.main()
