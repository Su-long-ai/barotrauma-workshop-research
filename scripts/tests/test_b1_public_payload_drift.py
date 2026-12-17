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
            "product_revision": 20,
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
            "candidate": {"composition_sha256": "a" * 64, "active_workshop_count": 26, "product_revision": 20},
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

    def test_r23_count_is_bound_to_plan_not_hardcoded(self):
        with tempfile.TemporaryDirectory() as td:
            _, _, lock, plan = self.fixture(td)
            lock["workshop"].append({"id": "3723123456", "name": "new root", "tree_sha256": "c" * 64})
            lock.update(workshop_count=27, product_revision=23)
            plan["candidate"].update(active_workshop_count=27, product_revision=23)
            plan["active_order"]["workshop_ids"].append("3723123456")
            self.assertEqual(27, len(MOD.validate_lock(lock, plan)))
            plan["candidate"]["product_revision"] = 24
            with self.assertRaisesRegex(ValueError, "lock revision differs"):
                MOD.validate_lock(lock, plan)

    def test_pending_or_outside_lock_fails_closed(self):
        gate = {"required": True, "status": "PENDING_R23_REVALIDATION",
                "lock": "release/b1-final/PUBLIC_WORKSHOP_LOCK_R20.json"}
        plan = {"release_gates": {"public_workshop_byte_lock": gate}}
        with self.assertRaisesRegex(ValueError, "no accepted exact Workshop byte lock"):
            MOD.approved_lock_path(plan)
        gate.update(status="PASS_EXACT", lock="../../outside.json")
        with self.assertRaisesRegex(ValueError, "outside the release area"):
            MOD.approved_lock_path(plan)


if __name__ == "__main__":
    unittest.main()
