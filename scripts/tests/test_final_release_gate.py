import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "final_gate", ROOT / "scripts" / "validate_final_release_gate.py"
)
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)


def row(i, kind="WORKSHOP", role="B0_ACTIVE"):
    r = {
        "RegistryId": f"r{i}",
        "WorkshopId": str(1000 + i) if kind == "WORKSHOP" else "",
        "Title": f"Item {i}", "Kind": kind, "ReleaseRole": role,
        "DependencyState": "NO_GAPS_FOUND" if kind == "WORKSHOP" else "B0_PROFILE_CLOSED",
        "RequiredServerGates": "G0|G1|G2|G8",
        "G0_Package": "PASS_EXACT", "G1_Load": "PASS_PROFILE", "G2_Round": "PASS_PROFILE",
        "G3_Content": "NOT_REQUIRED", "G4_Behavior": "NOT_REQUIRED",
        "G5_Campaign": "NOT_REQUIRED", "G6_StationTransition": "NOT_REQUIRED",
        "G7_Lifecycle": "NOT_REQUIRED", "G8_FinalComposition": "PASS_PROFILE",
        "ClientRequired": "NO", "ClientGate": "NOT_REQUIRED",
        "DriftState": "MATCH_B0_PUBLIC_LOCK" if kind == "WORKSHOP" else "MONITORED",
        "EvidenceImportState": "CURRENT", "Blocker": "",
    }
    if role == "B0_SUB_ONLY":
        r["RequiredServerGates"] = "G0"
        for k in ("G1_Load", "G2_Round", "G3_Content", "G4_Behavior", "G5_Campaign",
                  "G6_StationTransition", "G7_Lifecycle", "G8_FinalComposition"):
            r[k] = "NOT_REQUIRED"
        r["DriftState"] = "DOWNLOAD_ONLY_PRESENT_B0_LOCK"
    return r


class FinalReleaseGateTests(unittest.TestCase):
    def fixture(self):
        rows = [row(i) for i in range(15)]
        rows += [row(100 + i, kind="PRIVATE_SUPPORT") for i in range(6)]
        rows += [row(200 + i, role="B0_SUB_ONLY") for i in range(2)]
        profile_hash = "a" * 64
        lock = {
            "collection": gate.EXPECTED_COLLECTION,
            "release": "B0",
            "game_version": gate.EXPECTED_GAME_VERSION,
            "profile_sha256": profile_hash,
            "active_public": [{"id": r["WorkshopId"]} for r in rows
                              if r["ReleaseRole"] == "B0_ACTIVE" and r["Kind"] == "WORKSHOP"],
            "subscribe_only_public_ids": [r["WorkshopId"] for r in rows
                                          if r["ReleaseRole"] == "B0_SUB_ONLY"],
        }
        target_hash = "b" * 64
        order_hash = "c" * 64
        owner = {
            "result": "APPLIED_OWNER_PRIVATE_VERIFIED_TWICE",
            "ownerVerified": True,
            "independentlyVerifiedAgain": True,
            "visibility": "Private",
            "collectionId": gate.EXPECTED_COLLECTION,
            "snapshotPlan": "B0",
            "privateIdentifiersIncluded": False,
            "actual": 23, "wanted": 23, "active": 21, "subscriptionOnly": 2,
            "missing": 0, "extra": 0, "duplicate": 0, "requiredExternal": 0,
            "explicitReorderActions": 0, "personalSubscriptionActions": 0,
            "itemContentEditorActions": 0, "publicVisibilityActions": 0,
            "relativeRetainedOrderPreserved": True,
            "fullTargetSHA": target_hash,
            "finalSteamOrderSHA": order_hash,
        }
        status = {
            "whole_collection": {
                "selected_first_release": {"source_profile_sha256": profile_hash},
                "current_release": {
                    "version": "B0", "members": 23, "active": 21,
                    "subscription_only": 2, "visibility": "Private",
                    "desired_member_set_sha256": target_hash,
                    "owner_readback_member_set_sha256": target_hash,
                    "owner_collection_order_sha256": order_hash,
                },
            }
        }
        return rows, lock, owner, status

    def test_exact_23_21_shape_can_pass(self):
        rows, lock, owner, status = self.fixture()
        report = gate.build_report(rows, lock, owner, status)
        self.assertTrue(report["ready"], report["blockers"])
        self.assertEqual(report["counts"]["b0_active"], 21)
        self.assertEqual(report["counts"]["b0_subscription_only"], 2)

    def test_required_g6_is_fail_closed(self):
        rows, lock, owner, status = self.fixture()
        rows[0]["RequiredServerGates"] = "G0|G1|G2|G6|G8"
        rows[0]["G6_StationTransition"] = "PENDING"
        report = gate.build_report(rows, lock, owner, status)
        self.assertFalse(report["ready"])
        self.assertIn("G6", report["counts"]["required_gate_blockers"])

    def test_mandatory_client_gate_blocks_but_conditional_only_warns(self):
        rows, lock, owner, status = self.fixture()
        rows[0]["ClientRequired"] = "YES"
        rows[0]["ClientGate"] = "PENDING"
        report = gate.build_report(rows, lock, owner, status)
        self.assertFalse(report["ready"])
        self.assertTrue(any(x["code"] == "CLIENT_GATE" for x in report["blockers"]))

        rows[0]["ClientRequired"] = "CONDITIONAL"
        report = gate.build_report(rows, lock, owner, status)
        self.assertTrue(report["ready"])
        self.assertTrue(any(x["code"] == "CONDITIONAL_CLIENT_GATE" for x in report["warnings"]))

    def test_owner_collection_readback_is_fail_closed(self):
        rows, lock, owner, status = self.fixture()
        owner["actual"] = 22
        report = gate.build_report(rows, lock, owner, status)
        self.assertFalse(report["ready"])
        self.assertTrue(any(x["code"] == "OWNER_B0_SHAPE" for x in report["blockers"]))

        rows, lock, owner, status = self.fixture()
        status["whole_collection"]["current_release"]["owner_readback_member_set_sha256"] = "d" * 64
        report = gate.build_report(rows, lock, owner, status)
        self.assertFalse(report["ready"])
        self.assertTrue(any(x["code"] == "OWNER_TARGET_HASH" for x in report["blockers"]))

    def test_public_lock_membership_mismatch_blocks(self):
        rows, lock, owner, status = self.fixture()
        lock["active_public"] = lock["active_public"][:-1]
        report = gate.build_report(rows, lock, owner, status)
        self.assertFalse(report["ready"])
        self.assertTrue(any(x["code"] == "ACTIVE_PUBLIC_MEMBERSHIP" for x in report["blockers"]))


if __name__ == "__main__":
    unittest.main()
