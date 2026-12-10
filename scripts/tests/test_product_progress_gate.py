import unittest
from unittest.mock import patch
from scripts.validate_product_progress import (
    classify, classify_b0_release_progress, validate_transition,
    validate_execution_plan, validate_pr_contract, validate_advanced_artifacts,
    validate_curation_transition, baseline_replacement_maps,
)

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

    def test_stage_regression_rejected_without_revalidation_reset(self):
        with self.assertRaises(ValueError):
            classify(self.target("RUNTIME_PASS"), self.target("COMPOSED"))

    def test_product_change_may_reset_batch_to_composed(self):
        base = self.target("RUNTIME_PASS")
        head = self.target("COMPOSED")
        head["batches"][0]["registry_ids"] = ["workshop:2"]
        head["batches"][0]["revalidation_reset"] = {
            "from_stage":"RUNTIME_PASS",
            "to_stage":"COMPOSED",
            "reason":"Curation removed redundant or incompatible default content.",
            "trigger":"Exact composition changed and old runtime evidence hash no longer transfers."
        }
        self.assertEqual(classify(base, head), [("military-core","RUNTIME_PASS","COMPOSED")])

    def test_final_may_reset_to_composed_after_exact_hash_change(self):
        base = self.target("RUNTIME_PASS")
        head = self.target("RUNTIME_PASS")
        base["final_candidate"] = {"id":"B1_FINAL","stage":"RUNTIME_PASS"}
        head["final_candidate"] = {
            "id":"B1_FINAL","stage":"COMPOSED",
            "revalidation_reset":{
                "from_stage":"RUNTIME_PASS",
                "to_stage":"COMPOSED",
                "reason":"Final package membership changed during low-churn curation.",
                "trigger":"The exact B1 composition hash changed so prior runtime evidence is historical only."
            }
        }
        self.assertIn(("B1_FINAL","RUNTIME_PASS","COMPOSED"), classify(base, head))

    def test_version_migration_evidence_can_justify_reset_without_composition_change(self):
        base = self.target("RUNTIME_PASS")
        head = self.target("COMPOSED")
        base["game_version"] = "1.15.34.1"
        head["game_version"] = "1.15.38.1"
        base["batches"][0]["artifacts"] = {"composition":"same.xml","runtime_evidence":["old.json"]}
        head["batches"][0]["artifacts"] = {"composition":"same.xml","runtime_evidence":[]}
        head["batches"][0]["revalidation_reset"] = {
            "from_stage":"RUNTIME_PASS",
            "to_stage":"COMPOSED",
            "reason":"The supported Steam runtime version changed and old receipts are version-bound.",
            "trigger":"Observed current campaign saves report a newer runtime than the previous product target.",
            "evidence":"version-migration.json",
        }
        advanced = classify(base, head)
        self.assertEqual(advanced, [("military-core","RUNTIME_PASS","COMPOSED")])
        self.assertEqual(validate_advanced_artifacts(base, head, advanced, ["version-migration.json"]), [])

    def test_final_candidate_stage_is_product_progress(self):
        base = self.target("READY")
        head = self.target("READY")
        base["final_candidate"] = {"id":"B1_FINAL","stage":"NOT_COMPOSED"}
        head["final_candidate"] = {"id":"B1_FINAL","stage":"COMPOSED"}
        self.assertIn(("B1_FINAL","NOT_COMPOSED","COMPOSED"), classify(base, head))

    def test_selection_policy_revision_is_b1_final_product_delta(self):
        base = self.target("RUNTIME_PASS")
        head = self.target("RUNTIME_PASS")
        base["selection_policy_revision"] = 1
        head["selection_policy_revision"] = 2
        base["final_candidate"] = {"id":"B1_FINAL","stage":"RUNTIME_PASS"}
        head["final_candidate"] = {"id":"B1_FINAL","stage":"RUNTIME_PASS"}
        self.assertIn(("B1_FINAL","RUNTIME_PASS","RUNTIME_PASS"), classify(base, head))

    def test_same_stage_batch_content_change_is_product_progress(self):
        base = self.target("COMPOSED")
        head = self.target("COMPOSED")
        head["batches"][0]["support_additions"] = [{"kind":"Local","name":"QYZ support"}]
        self.assertEqual(classify(base, head), [("military-core","COMPOSED","COMPOSED")])

    def execution_plan(self):
        return {
            "schema":"qyz.product-execution-plan.v1",
            "active_product":"B1-candidate",
            "rollback_product":"B0",
            "policy":{
                "one_active_product_candidate":True,
                "one_maintained_steam_collection":True,
                "max_active_workstreams":6,
                "max_consecutive_maintenance_prs":2,
                "workflow_growth":"NO_NET_ADDITIONS",
                "candidate_pool":"UNRESTRICTED",
                "curation_mode":"REPLACEMENT_FIRST_WITH_EXCEPTIONS",
                "maintenance_mode":"LOW_CHURN",
                "soft_target_batch_budget":5,
                "soft_final_workshop_budget":30,
                "soft_final_local_support_budget":17,
                "soft_final_non_vanilla_budget":47,
                "net_workshop_growth_policy":"HIGH_VALUE_EXCEPTION_REQUIRED",
                "large_mod_exception_kind":"HIGH_VALUE_LARGE_MOD",
                "large_mod_exception_min_quality_dimensions":5,
                "broad_retest_on_unrelated_drift":False,
            },
            "steam_delivery":{
                "collection_id":"3852311895","visibility":"Private",
                "maintained_collection_count":1,"separate_optional_collection":False,
                "delivery_status":"NOT_SYNCED","owner_receipt":None,
            },
            "workstreams":[{
                "id":"fleet-military","batch_ids":["military-core"],
                "next_action":"Finish the selected fleet candidate and exact runtime proof.",
                "consumer":"B1 final composition",
                "exit_condition":"Exact composition, runtime and applicable client proof are complete.",
            }],
        }

    def test_execution_plan_requires_one_owner_per_batch(self):
        target = self.target("SELECTED")
        target["target_release"] = "B1-candidate"
        target["baseline_release"] = "B0"
        target["game_version"] = "1.15.34.1"
        target["final_candidate"] = {
            "id":"B1_FINAL","stage":"NOT_COMPOSED",
            "included_batches":["military-core"],
            "artifacts":{"composition":None,"runtime_evidence":[],"client_evidence":[],"g8_evidence":[]},
        }
        self.assertEqual(validate_execution_plan(target, self.execution_plan()), [])
        plan = self.execution_plan()
        plan["workstreams"].append({
            "id":"second-owner","batch_ids":["military-core"],
            "next_action":"Finish the selected fleet candidate and exact runtime proof.",
            "consumer":"B1 final composition",
            "exit_condition":"Exact composition, runtime and applicable client proof are complete.",
        })
        self.assertTrue(any("exactly one owning workstream" in e for e in validate_execution_plan(target, plan)))

    def test_execution_plan_rejects_curation_cap_relaxation(self):
        target = self.target("SELECTED")
        target["target_release"] = "B1-candidate"
        target["baseline_release"] = "B0"
        target["game_version"] = "1.15.34.1"
        target["final_candidate"] = {
            "id":"B1_FINAL","stage":"NOT_COMPOSED",
            "included_batches":["military-core"],
            "artifacts":{"composition":None,"runtime_evidence":[],"client_evidence":[],"g8_evidence":[]},
        }
        plan = self.execution_plan()
        plan["policy"]["soft_final_workshop_budget"] = 31
        errs = validate_execution_plan(target, plan)
        self.assertTrue(any("curation policy soft_final_workshop_budget" in e for e in errs))

    def large_mod_exception(self):
        return {
            "status":"ACTIVE",
            "kind":"HIGH_VALUE_LARGE_MOD",
            "candidate":"Example comprehensive overhaul candidate",
            "quality_dimensions":["COVERAGE","DEPTH","MATURITY","MAINTENANCE","UNIQUENESS"],
            "coverage_gain":"Adds a complete gameplay domain rather than a narrow item set.",
            "uniqueness":"Provides system-level content not already covered by the current roots.",
            "maintenance_delta":"Adds one maintained root with bounded dependencies and no recurring private patch burden.",
            "consolidation_plan":"Evaluate which narrower overlapping roots can be removed after exact-composition acceptance.",
            "review_trigger":"Review at the next product revision or major game-version compatibility event."
        }

    def test_replacement_first_requires_exception_for_net_workshop_growth(self):
        base = {"batches":[{"id":"military-core","stage":"SELECTED","registry_ids":["workshop:1"],"artifacts":{}}],
                "final_candidate":{"curation_exception":{"status":"NONE"}}}
        head = {"batches":[{"id":"military-core","stage":"SELECTED","registry_ids":["workshop:1","workshop:2"],"artifacts":{}}],
                "final_candidate":{"curation_exception":{"status":"NONE"}}}
        base_registry = {"workshop:1":{"Kind":"WORKSHOP","WorkshopId":"1"}}
        head_registry = {"workshop:1":{"Kind":"WORKSHOP","WorkshopId":"1"},"workshop:2":{"Kind":"WORKSHOP","WorkshopId":"2"}}
        errs = validate_curation_transition(base, head, base_registry, head_registry, self.execution_plan())
        self.assertTrue(any("curation exception is required" in e for e in errs))

    def test_high_value_exception_allows_net_workshop_growth(self):
        base = {"batches":[{"id":"military-core","stage":"SELECTED","registry_ids":["workshop:1"],"artifacts":{}}],
                "final_candidate":{"curation_exception":{"status":"NONE"}}}
        head = {"batches":[{"id":"military-core","stage":"SELECTED","registry_ids":["workshop:1","workshop:2"],"artifacts":{}}],
                "final_candidate":{"curation_exception":self.large_mod_exception()}}
        base_registry = {"workshop:1":{"Kind":"WORKSHOP","WorkshopId":"1"}}
        head_registry = {"workshop:1":{"Kind":"WORKSHOP","WorkshopId":"1"},"workshop:2":{"Kind":"WORKSHOP","WorkshopId":"2"}}
        self.assertEqual(validate_curation_transition(base, head, base_registry, head_registry, self.execution_plan()), [])

    def test_stale_exception_cannot_authorize_another_growth(self):
        exc=self.large_mod_exception()
        base = {"batches":[{"id":"military-core","stage":"SELECTED","registry_ids":["workshop:1"],"artifacts":{}}],
                "final_candidate":{"curation_exception":exc}}
        head = {"batches":[{"id":"military-core","stage":"SELECTED","registry_ids":["workshop:1","workshop:2"],"artifacts":{}}],
                "final_candidate":{"curation_exception":exc}}
        base_registry = {"workshop:1":{"Kind":"WORKSHOP","WorkshopId":"1"}}
        head_registry = {"workshop:1":{"Kind":"WORKSHOP","WorkshopId":"1"},"workshop:2":{"Kind":"WORKSHOP","WorkshopId":"2"}}
        errs=validate_curation_transition(base,head,base_registry,head_registry,self.execution_plan())
        self.assertTrue(any("fresh or revised curation_exception" in e for e in errs))

    def test_replacement_first_allows_one_for_one_replacement(self):
        base = {"batches":[{"id":"military-core","stage":"SELECTED","registry_ids":["workshop:1"],"artifacts":{}}]}
        head = {"batches":[{"id":"military-core","stage":"SELECTED","registry_ids":["workshop:2"],"artifacts":{}}]}
        base_registry = {"workshop:1":{"Kind":"WORKSHOP","WorkshopId":"1"}}
        head_registry = {"workshop:2":{"Kind":"WORKSHOP","WorkshopId":"2"}}
        self.assertEqual(validate_curation_transition(base, head, base_registry, head_registry, self.execution_plan()), [])


    def test_baseline_replacement_is_explicit_one_for_one_and_orderable(self):
        baseline = ["V", "W:1", "L:old-cn", "W:2"]
        final = {
            "baseline_replacements": [
                {
                    "remove": "W:1",
                    "add": "W:9",
                    "reason": "Replace an overlapping legacy root with a broader maintained world root.",
                    "evidence": "evidence.md",
                },
                {
                    "remove": "L:old-cn",
                    "add": "L:new-cn",
                    "reason": "Bind the replacement root to its bounded Chinese runtime support slot.",
                    "evidence": "evidence.md",
                },
            ]
        }
        with patch("scripts.validate_product_progress.path_exists_in_head", return_value=True):
            old_to_new, new_to_old, errs = baseline_replacement_maps(final, baseline)
        self.assertEqual(errs, [])
        self.assertEqual(old_to_new["W:1"], "W:9")
        self.assertEqual(new_to_old["L:new-cn"], "L:old-cn")

    def test_baseline_replacement_rejects_kind_change_and_unproven_evidence(self):
        baseline = ["V", "W:1"]
        final = {
            "baseline_replacements": [{
                "remove": "W:1",
                "add": "L:not-a-workshop",
                "reason": "This reason is deliberately long enough for the validator.",
                "evidence": "missing.md",
            }]
        }
        with patch("scripts.validate_product_progress.path_exists_in_head", return_value=False):
            _, _, errs = baseline_replacement_maps(final, baseline)
        self.assertTrue(any("preserve package kind" in e for e in errs))
        self.assertTrue(any("evidence is missing" in e for e in errs))

    def test_final_baseline_replacement_change_is_product_progress(self):
        base = self.target("RUNTIME_PASS")
        head = self.target("RUNTIME_PASS")
        base["final_candidate"] = {"id":"B1_FINAL","stage":"COMPOSED","baseline_replacements":[]}
        head["final_candidate"] = {
            "id":"B1_FINAL","stage":"COMPOSED",
            "baseline_replacements":[{
                "remove":"W:old","add":"W:new",
                "reason":"Replace a legacy root with a higher-value maintained root.",
                "evidence":"evidence.md",
            }],
        }
        self.assertIn(("B1_FINAL","COMPOSED","COMPOSED"), classify(base, head))

    def test_pr_contract_must_match_detected_batch_delta(self):
        plan = self.execution_plan()
        body = (
            "Product-Impact: military-core\n"
            "Workstream: fleet-military\n"
            "Next-Consumer: B1 final composition and exact client acceptance\n"
            "Outcome: Composed and validated the military candidate batch\n"
            "Merge-Intent: MERGE\n"
        )
        self.assertEqual(validate_pr_contract(body, [("military-core","SELECTED","COMPOSED")], [], plan), [])
        bad = body.replace("Product-Impact: military-core", "Product-Impact: NONE")
        self.assertTrue(validate_pr_contract(bad, [("military-core","SELECTED","COMPOSED")], [], plan))

    def test_draft_hold_is_not_blocked_by_maintenance_budget(self):
        plan = self.execution_plan()
        body = (
            "Product-Impact: NONE\n"
            "Workstream: fleet-military\n"
            "Next-Consumer: Split exact receipts into narrow product PRs for B1\n"
            "Outcome: Continue research without merging the long-lived branch\n"
            "Merge-Intent: HOLD\n"
        )
        self.assertEqual(validate_pr_contract(body, [], [], plan, is_draft=True), [])

    def test_hold_requires_draft_and_merge_requires_non_draft(self):
        plan = self.execution_plan()
        hold = (
            "Product-Impact: NONE\nWorkstream: fleet-military\n"
            "Next-Consumer: Split exact receipts into narrow product PRs for B1\n"
            "Outcome: Continue research without merging the long-lived branch\n"
            "Merge-Intent: HOLD\n"
        )
        self.assertTrue(validate_pr_contract(hold, [], [], plan, is_draft=False))
        merge = hold.replace("Merge-Intent: HOLD", "Merge-Intent: MERGE")
        self.assertTrue(validate_pr_contract(merge, [], [], plan, is_draft=True))

    def test_composed_stage_requires_composition_changed_in_same_pr(self):
        base = {"batches":[]}
        head = self.target("COMPOSED")
        head["batches"][0]["artifacts"]["composition"] = "candidate.xml"
        advanced = [("military-core",None,"COMPOSED")]
        self.assertTrue(validate_advanced_artifacts(base, head, advanced, []))
        self.assertEqual(validate_advanced_artifacts(base, head, advanced, ["candidate.xml"]), [])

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
