import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "pack_g6_receipt", ROOT / "scripts" / "pack_g6_receipt.py"
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def valid_result():
    return {
        "schema": "qyz.g6.station-transition.v1",
        "pass": True,
        "phase1": {
            "phase_pass": True,
            "a_save": {"current_index": 10, "current": {"name": "A", "type": "Outpost"}},
            "b_save": {"current_index": 11, "current": {"name": "B", "type": "Outpost"}},
            "destination_ab_index": 11,
            "destination_ab_location": {"name": "B", "type": "Outpost"},
            "selected_destination_reached": True,
            "selection_ab_production_request": {"flag_consumed": True, "send_marker_seen": True},
            "leave_a_production_request": {"flag_consumed": True, "send_marker_seen": True},
            "selection_ab_permission": {"permission": "ManageMap", "explicit_rejection": False},
            "transition_signal_seen": True,
            "controlled_acceleration": "teleportsub endoutpost",
            "b_outpost_round_started": True,
            "client_initial_ingame": {"ingame": 1},
            "client_ab_ingame": {"ingame": 1},
            "client_initial_has_character": True,
            "client_has_character": True,
            "hard_errors": [],
        },
        "phase2": {
            "phase_pass": True,
            "b_save": {"current_index": 11, "current": {"name": "B", "type": "Outpost"}},
            "destination_bc_index": 12,
            "destination_bc_location": {"name": "C route", "type": "None"},
            "reload_location_matches": True,
            "selection_bc_production_request": {"flag_consumed": True, "send_marker_seen": True},
            "leave_b_production_request": {"flag_consumed": True, "send_marker_seen": True},
            "selection_bc_permission": {"permission": "ManageMap", "explicit_rejection": False},
            "transition_signal_seen": True,
            "bc_round_started": True,
            "client_reload_ingame": {"ingame": 1},
            "client_bc_ingame": {"ingame": 1},
            "client_reload_has_character": True,
            "hard_errors": [],
        },
        "save_receipt": [{"sha256": "a" * 64, "size": 123}],
    }


class TestG6ReceiptPacker(unittest.TestCase):
    def run_pack(self, identity_key):
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td)
            result = td / "RESULT.json"
            identity = td / "IDENTITY.json"
            runtime = td / "RUNTIME.json"
            out = td / "ACCEPTANCE.json"
            result.write_text(json.dumps(valid_result()), encoding="utf-8")
            identity.write_text(json.dumps({
                "profile_sha256": "b" * 64,
                "server_exe_sha256": "c" * 64,
                identity_key: [{
                    "type": "Workshop",
                    "id": "1234567890",
                    "name": "Synthetic",
                    "tree_sha256": "d" * 64,
                }],
            }), encoding="utf-8")
            runtime.write_text(json.dumps({
                "schema": "qyz.g6.runtime-log-identity.v2",
                "expected_version": "1.15.34.1",
                "expected_submarine": "Synthetic Vessel",
                "pass": True,
            }), encoding="utf-8")
            argv = [
                "pack_g6_receipt.py",
                "--result", str(result),
                "--identity", str(identity),
                "--runtime-log-identity", str(runtime),
                "--game-version", "1.15.34.1",
                "--submarine", "Synthetic Vessel",
                "--out", str(out),
            ]
            with mock.patch.object(sys, "argv", argv):
                rc = MOD.main()
            payload = json.loads(out.read_text(encoding="utf-8"))
            return rc, payload

    def test_accepts_runtime_v2_with_standard_packages(self):
        rc, payload = self.run_pack("packages")
        self.assertEqual(rc, 0)
        self.assertTrue(payload["pass"])
        self.assertEqual(payload["runtime_log_identity"]["schema"], "qyz.g6.runtime-log-identity.v2")

    def test_accepts_product_production_packages_identity(self):
        rc, payload = self.run_pack("production_packages")
        self.assertEqual(rc, 0)
        self.assertTrue(payload["pass"])
        self.assertEqual(payload["packages"][0]["id"], "1234567890")

    def run_generated_source_pack(self, *, profile_sha="b" * 64, proof_profile_sha=None, proof_version="1.15.34.1", proof_submarine="Generated Vessel"):
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td)
            result = td / "RESULT.json"
            identity = td / "IDENTITY.json"
            runtime = td / "RUNTIME.json"
            proof = td / "SOURCE_PROOF.json"
            out = td / "ACCEPTANCE.json"
            result.write_text(json.dumps(valid_result()), encoding="utf-8")
            identity.write_text(json.dumps({
                "profile_sha256": profile_sha,
                "server_exe_sha256": "c" * 64,
                "packages": [{
                    "type": "Local",
                    "id": None,
                    "name": "QYZ Generated Local",
                    "tree_sha256": "d" * 64,
                }],
            }), encoding="utf-8")
            runtime.write_text(json.dumps({
                "schema": "qyz.g6.runtime-log-identity.v2",
                "expected_version": "1.15.34.1",
                "expected_submarine": "Generated Vessel",
                "pass": True,
            }), encoding="utf-8")
            proof.write_text(json.dumps({
                "schema": "qyz.g6.generated-vessel-source-proof.v1",
                "pass": True,
                "game_version": proof_version,
                "source_workshop_id": "3724580862",
                "generated_package_name": "QYZ Generated Local",
                "generated_package_tree_sha256": "d" * 64,
                "submarine": proof_submarine,
                "profile_sha256": proof_profile_sha or profile_sha,
            }), encoding="utf-8")
            argv = [
                "pack_g6_receipt.py",
                "--result", str(result),
                "--identity", str(identity),
                "--runtime-log-identity", str(runtime),
                "--vessel-source-proof", str(proof),
                "--game-version", "1.15.34.1",
                "--submarine", "Generated Vessel",
                "--vessel-workshop-id", "3724580862",
                "--out", str(out),
            ]
            with mock.patch.object(sys, "argv", argv):
                rc = MOD.main()
            payload = json.loads(out.read_text(encoding="utf-8"))
            return rc, payload

    def test_generated_source_proof_must_match_profile_version_and_vessel(self):
        rc, payload = self.run_generated_source_pack()
        self.assertEqual(rc, 0)
        self.assertTrue(payload["pass"])

        rc, payload = self.run_generated_source_pack(proof_profile_sha="e" * 64)
        self.assertEqual(rc, 2)
        self.assertIn("vessel source proof profile SHA mismatch", payload["identity_validation_errors"])

        rc, payload = self.run_generated_source_pack(proof_version="1.15.33.0")
        self.assertEqual(rc, 2)
        self.assertIn("vessel source proof game version mismatch", payload["identity_validation_errors"])

        rc, payload = self.run_generated_source_pack(proof_submarine="Wrong Vessel")
        self.assertEqual(rc, 2)
        self.assertIn("vessel source proof submarine mismatch", payload["identity_validation_errors"])


if __name__ == "__main__":
    unittest.main()
