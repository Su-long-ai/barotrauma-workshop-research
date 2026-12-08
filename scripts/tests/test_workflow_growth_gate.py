import unittest
from scripts.validate_workflow_growth import growth_errors

class WorkflowGrowthTests(unittest.TestCase):
    def test_reuse_passes(self):
        self.assertEqual(growth_errors({"a.yml"},{"a.yml"},False), [])

    def test_maintenance_cannot_replace_workflow(self):
        errs=growth_errors({"a.yml"},{"b.yml"},False)
        self.assertTrue(any("maintenance" in e for e in errs))

    def test_product_can_replace_one_workflow(self):
        self.assertEqual(growth_errors({"a.yml"},{"b.yml"},True), [])

    def test_product_cannot_net_grow(self):
        errs=growth_errors({"a.yml"},{"a.yml","b.yml"},True)
        self.assertTrue(any("retire" in e for e in errs))

    def test_product_cannot_replace_many_at_once(self):
        errs=growth_errors({"a.yml","b.yml"},{"c.yml","d.yml"},True)
        self.assertTrue(any("at most one" in e for e in errs))

    def test_bootstrap_can_add_gate_once(self):
        self.assertEqual(growth_errors(set(),{"product-progress-gate.yml"},True,True), [])

if __name__=="__main__":
    unittest.main()
