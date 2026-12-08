import unittest
from scripts.validate_product_progress import classify, validate_transition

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

if __name__ == "__main__":
    unittest.main()
