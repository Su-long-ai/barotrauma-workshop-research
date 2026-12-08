import unittest
from scripts.validate_product_progress import classify, validate_transition

class ProductProgressGateTests(unittest.TestCase):
    def target(self, stage="SELECTED"):
        return {"batches":[{"id":"military-core","stage":stage,"registry_ids":["workshop:1"],"artifacts":{}}]}

    def state(self, rev, budget):
        return {"product_revision":rev,"max_consecutive_maintenance_prs":2,"maintenance_budget_remaining":budget}

    def test_stage_advance_is_product_delta(self):
        a = classify(self.target("SELECTED"), self.target("COMPOSED"))
        self.assertEqual(a, [("military-core","SELECTED","COMPOSED")])
        self.assertEqual(validate_transition(self.state(0,0), self.state(1,2), a), [])

    def test_maintenance_consumes_one_credit(self):
        a = classify(self.target(), self.target())
        self.assertEqual(a, [])
        self.assertEqual(validate_transition(self.state(3,2), self.state(3,1), a), [])

    def test_maintenance_fails_when_budget_exhausted(self):
        a = classify(self.target(), self.target())
        errs = validate_transition(self.state(3,0), self.state(3,0), a)
        self.assertTrue(any("exhausted" in e for e in errs))

    def test_selected_only_new_batch_is_not_progress(self):
        base = {"batches":[]}
        head = self.target("SELECTED")
        self.assertEqual(classify(base, head), [])

    def test_stage_regression_rejected(self):
        with self.assertRaises(ValueError):
            classify(self.target("RUNTIME_PASS"), self.target("COMPOSED"))

if __name__ == "__main__":
    unittest.main()
