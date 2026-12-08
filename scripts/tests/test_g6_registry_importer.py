import csv
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "apply_g6_receipt_to_registry.py"


def receipt(status="PASS_PROFILE", vessel_id="", with_runtime=True):
    r = {
        "schema": "qyz.g6.acceptance-receipt.v1",
        "pass": True,
        "recommended_registry_status": status,
        "profile_sha256": "a" * 64,
        "game_version": "1.15.34.1",
        "submarine": "Test Sub",
        "packages": [{"id": "1234567890", "tree_sha256": "b" * 64}],
        "vessel_workshop_id": vessel_id,
        "state_proof": {"candidate": "exact"} if status == "PASS_EXACT" else None,
    }
    if with_runtime:
        r["runtime_log_identity"] = {
            "schema": "qyz.g6.runtime-log-identity.v1",
            "pass": True,
            "expected_version": "1.15.34.1",
            "expected_submarine": "Test Sub",
        }
    return r


def write_registry(path, route="world_exploration", state="PENDING"):
    fields = [
        "RegistryId", "WorkshopId", "Title", "PrimaryRoute",
        "RequiredServerGates", "G6_StationTransition", "Evidence",
    ]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerow({
            "RegistryId": "workshop:1234567890",
            "WorkshopId": "1234567890",
            "Title": "Fixture",
            "PrimaryRoute": route,
            "RequiredServerGates": "G5|G6|G7",
            "G6_StationTransition": state,
            "Evidence": "",
        })


class TestG6RegistryImporter(unittest.TestCase):
    def run_import(self, reg, rec, *extra):
        cmd = [
            sys.executable, str(SCRIPT),
            "--registry", str(reg),
            "--receipt", str(rec),
            "--registry-id", "workshop:1234567890",
            *extra,
        ]
        return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)

    def test_dry_run_is_non_mutating_and_passes(self):
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td)
            reg, rec = td / "registry.csv", td / "receipt.json"
            write_registry(reg)
            rec.write_text(json.dumps(receipt()), encoding="utf-8")
            before = hashlib.sha256(reg.read_bytes()).hexdigest()
            p = self.run_import(reg, rec)
            self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
            self.assertEqual(hashlib.sha256(reg.read_bytes()).hexdigest(), before)
            report = json.loads(p.stdout)
            self.assertTrue(report["pass"])
            self.assertEqual(report["updated_rows"][0]["after"], "PASS_PROFILE")

    def test_write_emits_hashed_receipt_token(self):
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td)
            reg, rec, out = td / "registry.csv", td / "receipt.json", td / "out.csv"
            write_registry(reg)
            rec.write_text(json.dumps(receipt()), encoding="utf-8")
            p = self.run_import(reg, rec, "--write", "--out", str(out))
            self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
            row = next(csv.DictReader(out.open(encoding="utf-8")))
            self.assertEqual(row["G6_StationTransition"], "PASS_PROFILE")
            self.assertIn("G6:", row["Evidence"])
            self.assertIn("#sha256=", row["Evidence"])
            self.assertIn(";profile=" + "a" * 64, row["Evidence"])
            self.assertIn(";status=PASS_PROFILE", row["Evidence"])

    def test_runtime_identity_is_mandatory(self):
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td)
            reg, rec = td / "registry.csv", td / "receipt.json"
            write_registry(reg)
            rec.write_text(json.dumps(receipt(with_runtime=False)), encoding="utf-8")
            p = self.run_import(reg, rec)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("runtime-log identity", p.stderr + p.stdout)

    def test_fleet_requires_matching_live_vessel(self):
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td)
            reg, rec = td / "registry.csv", td / "receipt.json"
            write_registry(reg, route="fleet")
            rec.write_text(json.dumps(receipt(vessel_id="9999999999")), encoding="utf-8")
            p = self.run_import(reg, rec)
            self.assertEqual(p.returncode, 2)
            report = json.loads(p.stdout)
            self.assertTrue(any("does not match live vessel" in e for e in report["errors"]))


    def test_generated_fleet_source_proof_can_map_disabled_source_workshop(self):
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td)
            reg, rec = td / "registry.csv", td / "receipt.json"
            write_registry(reg, route="fleet")
            r = receipt(vessel_id="1234567890")
            r["packages"] = [{
                "type": "Local",
                "name": "QYZ Generated Vessel",
                "tree_sha256": "c" * 64,
            }]
            r["vessel_source_proof"] = {
                "schema": "qyz.g6.generated-vessel-source-proof.v1",
                "pass": True,
                "source_workshop_id": "1234567890",
                "generated_package_name": "QYZ Generated Vessel",
                "generated_package_tree_sha256": "c" * 64,
            }
            rec.write_text(json.dumps(r), encoding="utf-8")
            p = self.run_import(reg, rec)
            self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
            report = json.loads(p.stdout)
            self.assertTrue(report["pass"])

    def test_generated_source_proof_cannot_map_wrong_workshop(self):
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td)
            reg, rec = td / "registry.csv", td / "receipt.json"
            write_registry(reg, route="fleet")
            r = receipt(vessel_id="1234567890")
            r["packages"] = [{
                "type": "Local",
                "name": "QYZ Generated Vessel",
                "tree_sha256": "c" * 64,
            }]
            r["vessel_source_proof"] = {
                "schema": "qyz.g6.generated-vessel-source-proof.v1",
                "pass": True,
                "source_workshop_id": "9999999999",
                "generated_package_name": "QYZ Generated Vessel",
                "generated_package_tree_sha256": "c" * 64,
            }
            rec.write_text(json.dumps(r), encoding="utf-8")
            p = self.run_import(reg, rec)
            self.assertEqual(p.returncode, 2)
            report = json.loads(p.stdout)
            self.assertTrue(any("absent from receipt profile identity" in e for e in report["errors"]))

    def test_exact_to_profile_downgrade_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td)
            reg, rec = td / "registry.csv", td / "receipt.json"
            write_registry(reg, state="PASS_EXACT")
            rec.write_text(json.dumps(receipt(status="PASS_PROFILE")), encoding="utf-8")
            p = self.run_import(reg, rec)
            self.assertEqual(p.returncode, 2)
            report = json.loads(p.stdout)
            self.assertTrue(any("downgrade" in e for e in report["errors"]))

    def test_profile_to_exact_upgrade_is_allowed_with_state_proof(self):
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td)
            reg, rec, out = td / "registry.csv", td / "receipt.json", td / "out.csv"
            write_registry(reg, state="PASS_PROFILE")
            rec.write_text(json.dumps(receipt(status="PASS_EXACT")), encoding="utf-8")
            p = self.run_import(reg, rec, "--write", "--out", str(out))
            self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
            row = next(csv.DictReader(out.open(encoding="utf-8")))
            self.assertEqual(row["G6_StationTransition"], "PASS_EXACT")


if __name__ == "__main__":
    unittest.main()
