import unittest
from scripts.validate_product_progress import classify, classify_b0_release_progress, validate_transition

class ProductProgressGateTests(unittest.TestCase):
    def target(self, stage="SELECTED"):
        return {"batches":[{"id":"military-core","stage":stage,"registry_ids":["workshop:1"],"artifacts":{}}]}

    def state(self, rev):
        return {"product_revision":rev,"max_consecutive_maintenance_prs":2}

    def test_stage_advance_is_product_delta(self):
        a = classify(self.target("SELECTED"), self.target("COMPOSED"))
        self.assertEqual(a, [("military-core","SELECTED","COMPOSED")])
        self.assertEqual(validate_transition(self.state(0), self.state(1), a, 99), [])

    def test_first_two_maintenance_prs_are_allowed(self):
        a = classify(self.target(), self.target())
        self.assertEqual(validate_transition(self.state(3), self.state(3), a, 0), [])
        self.assertEqual(validate_transition(self.state(3), self.state(3), a, 1), [])

    def test_third_maintenance_pr_fails(self):
        a = classify(self.target(), self.target())
        errs = validate_transition(self.state(3), self.state(3), a, 2)
        self.assertTrue(any("exhausted" in e for e in errs))

    def test_selected_only_new_batch_is_not_progress(self):
        base = {"batches":[]}
        head = self.target("SELECTED")
        self.assertEqual(classify(base, head), [])

    def test_stage_regression_rejected(self):
        with self.assertRaises(ValueError):
            classify(self.target("RUNTIME_PASS"), self.target("COMPOSED"))

    def registry_row(self, g3="NOT_PROVEN", client="PENDING", client_required="YES"):
        return {
            "ReleaseRole":"B0_ACTIVE",
            "RequiredServerGates":"G0|G3",
            "G0_Package":"PASS_EXACT",
            "G3_Content":g3,
            "ClientRequired":client_required,
            "ClientGate":client,
        }

    def test_b0_required_gate_closure_is_product_progress_without_b1_revision(self):
        base={"workshop:1":self.registry_row(g3="NOT_PROVEN")}
        head={"workshop:1":self.registry_row(g3="PASS_EXACT")}
        delta=classify_b0_release_progress(base,head)
        self.assertEqual(delta,[("workshop:1","G3","NOT_PROVEN","PASS_EXACT")])
        self.assertEqual(validate_transition(self.state(3),self.state(3),[],99,delta),[])

    def test_b0_mandatory_client_closure_is_product_progress(self):
        base={"workshop:1":self.registry_row(client="PENDING")}
        head={"workshop:1":self.registry_row(client="PASS_PROFILE")}
        delta=classify_b0_release_progress(base,head)
        self.assertEqual(delta,[("workshop:1","ClientGate","PENDING","PASS_PROFILE")])
        self.assertEqual(validate_transition(self.state(3),self.state(3),[],99,delta),[])

    def test_b0_gate_regression_is_rejected(self):
        base={"workshop:1":self.registry_row(g3="PASS_EXACT")}
        head={"workshop:1":self.registry_row(g3="NOT_PROVEN")}
        with self.assertRaises(ValueError):
            classify_b0_release_progress(base,head)

    def test_b0_contract_weakening_is_not_progress(self):
        base={"workshop:1":self.registry_row(client_required="YES")}
        head={"workshop:1":self.registry_row(client_required="CONDITIONAL")}
        with self.assertRaises(ValueError):
            classify_b0_release_progress(base,head)

if __name__ == "__main__":
    unittest.main()
