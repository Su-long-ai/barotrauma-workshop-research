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

The fail-closed public Workshop byte lock remains **PASS_EXACT** for the 26 active public roots.

The separate **live Steam Required Items** layer is now also **PASS_EXACT**. Steam CM run `48553165159` audited the 26 active Workshop roots plus subscription-only Movable and Sellable Wrecks (`2772926011`): explicit=27, recursive=27, missing_required_items=[], errors=[]. Movable stays **subscription-only** and is not added to the enabled B1 profile, so revision-20 runtime identity, loading order, G6/G7/SP1/G8 evidence and composition SHA remain unchanged.

1. Owner/private bind the exact DTV-N CN Runtime 1.0 and MCFE CN Runtime 1.1 payloads; verify both by DownloadAsync exact tree comparison without changing the collection.
2. Owner Windows graphical-client acceptance for the same exact revision-20 enabled composition.
3. Only then authorize mutation of existing private collection `3852311895` to the **40-member subscription target** (26 active public roots + 1 subscription-only Required Item + 13 owner-support items) and perform double owner readback.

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
