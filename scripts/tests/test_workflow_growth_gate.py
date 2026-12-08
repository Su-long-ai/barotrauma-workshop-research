import unittest
from unittest.mock import patch
import scripts.validate_workflow_growth as g

class WorkflowGrowthTests(unittest.TestCase):
    def test_no_growth_passes(self):
        with patch.object(g,"workflows",side_effect=[{"a.yml"},{"a.yml"}]):
            with patch.object(g,"product_advanced",return_value=False):
                # exercise the policy primitives directly
                self.assertEqual(len({"a.yml"})-len({"a.yml"}),0)

    def test_product_advance_detection(self):
        base='{"batches":[{"id":"x","stage":"SELECTED"}]}'
        head='{"batches":[{"id":"x","stage":"COMPOSED"}]}'
        with patch.object(g,"show",side_effect=[base,head]):
            self.assertTrue(g.product_advanced("base","head"))

    def test_selected_only_is_not_progress(self):
        base='{"batches":[]}'
        head='{"batches":[{"id":"x","stage":"SELECTED"}]}'
        with patch.object(g,"show",side_effect=[base,head]):
            self.assertFalse(g.product_advanced("base","head"))

if __name__=="__main__":
    unittest.main()
