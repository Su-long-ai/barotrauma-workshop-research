# B1 final release pipeline state

## Scope

Single existing private Steam collection `3852311895`. B0 remains the rollback baseline and is not mutated by revision-20 preparation.

## Current decision

**BLOCKED / RUNTIME_PASS.** B1 revision 20 is the exact 39-package MCFE-for-TSM composition SHA-256 `12e0aa5fa55b68c0f234f50e886d1cc0c25ff6a54e023a7ccae35b9e30e2082d` on Barotrauma `1.15.38.1`: 26 public Workshop packages + 13 owner-support packages.

Revision 20 is a one-for-one replacement: T.S.M + its CN delta are removed; More Content for Europa + QYZ More Content for Europa CN Runtime 1.1 are added. Package count does not grow.

## Machine gates closed

- MCFE natural coexistence: Actions run `48499841614` PASS.
- MCFE scripted G4 event: run `48501679614` PASS.
- MCFE G5 persistence: run `48500047087` PASS.
- MCFE CN runtime: run `48519745346` PASS; ItemLabel residual=0, CircuitBox residual=0.
- Frozen exact runtime + 8-cycle G7 + canonical SP1: run `48521649116` PASS.
- Frozen exact DTV-N G6 A→B→save→independent reload B→B→C: run `48521699003` PASS.
- Machine G8: `projects/product_candidate/runtime/b1_final_r20_mcfe_for_tsm_v1/G8_RESULT.json` PASS_EXACT_MACHINE.
- Dependency delta: 26 active public roots remain 26; MCFE introduces no Required Item.

Frozen changed payload trees:
- MCFE `d178fda3208c5d3afbf8121b304fc7d1b76fd0811156a945b74a9948d0e64949`
- MCFE CN Runtime 1.1 `0788a7c6c0c962ce8d1ba2f990e118c67338ac8b84ae1fa576c35ada515d3167`
- DTV-N `e5a6f7845fd10becf727ae20bcf3db908326f75a23c81bcf0a687101ec2c7afe`
- DTV-N CN Runtime 1.0 `185d472bbbe47fa0f83f3a10f05e53b820e25738330838d979858e2704256d64`

## Remaining release blockers

The fail-closed public Workshop byte lock is **PASS_EXACT**: Windows run `48532756237` freshly downloaded all 26 explicit public roots and reported 26/26 MATCH, drift=[], unavailable=[].

However, the separate **live Steam Required Items** layer is now **BLOCKED**. Anonymous Steam CM audit run `48545957399` queried `PublishedFile.GetDetails#1(includechildren=true)` for the full current set and found that New Wrecks (`2184257427`) currently requires Movable and Sellable Wrecks (`2772926011`). The recursive subscription closure is therefore 27 roots, not the 26 explicit roots in revision 20. The previous filelist-only dependency receipt did not cover this Steam metadata edge.

1. Resolve the live Required Item gap: qualify and explicitly include `2772926011`, or remove/replace the parent that requires it; then rerun the live Steam CM closure until missing_required_items=[].
2. Owner/private bind the exact DTV-N CN Runtime 1.0 and MCFE CN Runtime 1.1 payloads; verify both by DownloadAsync exact tree comparison without changing the collection.
3. Owner Windows graphical-client acceptance for the resulting exact composition.
4. Only then authorize mutation of existing private collection `3852311895` and perform double owner readback.

Steam write authorization is **false** until these gates close. No new collection is allowed.

## Canonical evidence

- Composition: `projects/product_candidate/B1_FINAL_V1.xml`
- Binding: `projects/product_candidate/B1_FINAL_V1_BINDING.json`
- Qualification: `projects/product_candidate/runtime/b1_final_r20_mcfe_for_tsm_v1/QUALIFICATION.json`
- G8: `projects/product_candidate/runtime/b1_final_r20_mcfe_for_tsm_v1/G8_RESULT.json`
- Dependency closure: `projects/product_candidate/runtime/b1_final_r20_mcfe_for_tsm_v1/DEPENDENCY_CLOSURE.json`
- Public byte lock: `release/b1-final/PUBLIC_WORKSHOP_LOCK_R20.json`
- Public byte proof: `projects/product_candidate/runtime/b1_final_r20_public_byte_v1/RESULT.json`
- Release plan: `release/b1-final/PUBLIC_RELEASE_PLAN.json`
- Owner-support preflight: `release/b1-final/OWNER_SUPPORT_PREFLIGHT_R20.json`
- B0 rollback: `projects/product_candidate/B0_BASELINE_V1.xml`
