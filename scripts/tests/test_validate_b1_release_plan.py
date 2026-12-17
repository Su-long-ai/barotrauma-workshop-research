import copy, json, tempfile, unittest
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
import validate_b1_release_plan as v

PLAN=ROOT/"release"/"b1-final"/"PUBLIC_RELEASE_PLAN.json"

class TestB1ReleasePlan(unittest.TestCase):
    def base(self): return json.loads(PLAN.read_text(encoding="utf-8"))
    def run_plan(self,p):
        with tempfile.TemporaryDirectory() as td:
            q=Path(td)/"plan.json"; q.write_text(json.dumps(p,ensure_ascii=False),encoding="utf-8")
            return v.validate(ROOT,q)
    def test_current_structure_and_declared_readiness_agree(self):
        p=self.base()
        r=self.run_plan(p)
        self.assertFalse(r["errors"])
        self.assertEqual(r["ready"], not r["blockers"] and r["candidate_stage"]=="READY")
        self.assertEqual(r["status"], "READY" if r["ready"] else "PASS_STRUCTURAL_NOT_READY")
        if p["decision"]["steam_update_allowed"] or r["steam_writes_authorized"]:
            self.assertTrue(r["ready"])

    def test_pending_runtime_receipt_still_blocks(self):
        p=self.base()
        p["release_gates"]["exact_final_runtime"]["status"]="PENDING_TEST"
        p["decision"]["ready"]=False
        p["decision"]["steam_update_allowed"]=False
        p["collection"]["steam_write_authorized"]=False
        r=self.run_plan(p)
        self.assertIn("EXACT_FINAL_RUNTIME",r["blockers"])
        self.assertFalse(r["ready"])

    def test_live_steam_required_items_gap_is_fail_closed(self):
        p=self.base()
        g=p["release_gates"]["live_steam_required_items"]
        g["status"]="BLOCKED"
        r=self.run_plan(p)
        self.assertIn("LIVE_STEAM_REQUIRED_ITEMS",r["blockers"])
        self.assertFalse(r["ready"])

    def test_hash_drift_fails(self):
        p=self.base(); p["candidate"]["composition_sha256"]="0"*64; self.assertIn("B1_HASH_DRIFT",self.run_plan(p)["errors"])
    def test_order_drift_fails(self):
        p=self.base(); p["active_order"]["workshop_ids"][0:2]=reversed(p["active_order"]["workshop_ids"][0:2]); self.assertIn("B1_WORKSHOP_ORDER_DRIFT",self.run_plan(p)["errors"])
    def test_count_drift_fails(self):
        p=self.base(); p["candidate"]["active_local_support_count"]+=1; self.assertIn("B1_SUPPORT_COUNT_DRIFT",self.run_plan(p)["errors"])
    def test_collection_drift_fails(self):
        p=self.base(); p["collection"]["id"]="3852311896"; self.assertIn("COLLECTION_ID_DRIFT",self.run_plan(p)["errors"])
    def test_premature_ready_fails(self):
        p=self.base(); p["decision"]["ready"]=True; self.assertIn("PREMATURE_READY_CLAIM",self.run_plan(p)["errors"])
    def test_dependency_receipt_type_drift_fails(self):
        p=self.base(); g=p["release_gates"]["subscription_dependency_closure"]
        g["status"]="PASS_EXACT"; g["evidence"]="release/b1-final/OWNER_SUPPORT_BINDING_PUBLIC.json"
        self.assertIn("DEPENDENCY_RECEIPT_SCHEMA",self.run_plan(p)["errors"])
    def test_dependency_member_count_drift_fails(self):
        p=self.base(); g=p["release_gates"]["subscription_dependency_closure"]
        g["status"]="PASS_EXACT"; g["evidence"]="release/b1-final/DEPENDENCY_CLOSURE_PUBLIC.json"; g["exact_collection_member_count"]=50
        self.assertIn("DEPENDENCY_RECEIPT_MEMBER_COUNT_DRIFT",self.run_plan(p)["errors"])
    def test_support_receipt_type_drift_fails(self):
        p=self.base(); g=p["release_gates"]["owner_private_support_bindings"]
        g["status"]="PASS_EXACT"; g["evidence"]="release/b1-final/DEPENDENCY_CLOSURE_PUBLIC.json"
        self.assertIn("SUPPORT_RECEIPT_SCHEMA",self.run_plan(p)["errors"])
    def test_runtime_receipt_list_drift_fails(self):
        p=self.base(); g=p["release_gates"]["exact_final_runtime"]
        g["status"]="PASS_EXACT"; g["evidence"]=[]
        self.assertIn("RUNTIME_RECEIPT_LIST_DRIFT",self.run_plan(p)["errors"])
    def test_server_perf_gate_cannot_be_disabled(self):
        p=self.base(); p["release_gates"]["exact_final_server_performance"]["required"]=False
        self.assertIn("SERVER_PERF_GATE_NOT_REQUIRED",self.run_plan(p)["errors"])
    def test_server_perf_pass_requires_exact_receipt(self):
        p=self.base()
        p["release_gates"]["exact_final_server_performance"]["status"]="PASS_EXACT"
        p["release_gates"]["exact_final_server_performance"]["evidence"]=[]
        self.assertIn("SERVER_PERF_RECEIPT_LIST",self.run_plan(p)["errors"])

    def test_public_workshop_byte_lock_is_release_blocker(self):
        p=self.base()
        p["release_gates"]["public_workshop_byte_lock"]["status"]="PENDING_REFRESH"
        r=self.run_plan(p)
        self.assertIn("PUBLIC_WORKSHOP_BYTE_LOCK",r["blockers"])

    def test_public_workshop_byte_lock_cannot_be_optional(self):
        p=self.base()
        p["release_gates"]["public_workshop_byte_lock"]["required"]=False
        self.assertIn("PUBLIC_WORKSHOP_BYTE_LOCK_NOT_REQUIRED",self.run_plan(p)["errors"])

if __name__=="__main__": unittest.main()
