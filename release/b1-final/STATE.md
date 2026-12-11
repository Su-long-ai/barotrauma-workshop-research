# B1 final release pipeline state

## Scope

Single existing private Steam collection `3852311895`. B0 remains the rollback baseline.

## Current decision

**RELEASED / OWNER_OVERRIDE.** B1 revision 20 is the exact 39-package MCFE-for-TSM composition SHA-256 `12e0aa5fa55b68c0f234f50e886d1cc0c25ff6a54e023a7ccae35b9e30e2082d` on Barotrauma `1.15.38.1`: 26 active public Workshop packages + 13 owner-support packages.

Revision 20 is a one-for-one product replacement: T.S.M + its CN delta are removed; More Content for Europa + QYZ More Content for Europa CN Runtime 1.1 are added. The enabled package count remains 39.

On 2026-12-10 the owner explicitly authorized immediate revision-20 collection release before the pending Windows graphical-client gate. That gate is **WAIVED_BY_OWNER_FOR_RELEASE**, not inferred as PASS.

## Released Steam shape

The existing private collection `3852311895` was updated in place; no new collection was created.

- Core release shape: 40 members at R20 release time.
- Enabled product: 39 non-vanilla packages.
- Subscription-only Required Item: 1 (`2772926011`, Movable and Sellable Wrecks); it is not present in the enabled profile.
- Visibility: **Private**.
- Core release owner readback: missing=0, extra=0, duplicate=0 on both readbacks.

Public release receipt: `release/b1-final/OWNER_RELEASE_R20_PUBLIC.json`.

## Post-release fleet library

**FROZEN / OWNER_CLOSEOUT.** After R20 release, the existing collection was expanded with validated playable submarines while keeping the 39-package core composition unchanged.

- Final collection member count: **81**.
- Core composition SHA-256 remains `12e0aa5fa55b68c0f234f50e886d1cc0c25ff6a54e023a7ccae35b9e30e2082d`.
- Latest promoted vessels: XH-Star-繁星母舰 and Project ATLAS - ADFS-II 日蚀, both with repeated SP1 PASS evidence.
- Remaining HOLD/unpromoted candidates are retired from active expansion.
- New vessel discovery/promotion is stopped by owner instruction.
- Reopen fleet expansion only for a reproduced regression requiring replacement, a Workshop removal/incompatibility, or an explicit owner request.

Closure receipt: `release/b1-final/R20_FLEET_LIBRARY_CLOSURE_2026-12-11.json`.

## Owner/private support binding

The two revision-20 support payloads that were previously pending were published/bound as Private Workshop items before collection mutation.

Both were independently downloaded through Steamworks `DownloadAsync` and compared recursively by filename and per-file SHA-256 against the selected local payload:

- QYZ DTV-N CN Runtime 1.0: 3/3 files exact, missing=0, extra=0, diff=0.
- QYZ More Content for Europa CN Runtime 1.1: 4/4 files exact, missing=0, extra=0, diff=0.

Private Workshop identifiers remain omitted from the public repository receipt.

## Machine gates closed

- MCFE natural coexistence: Actions run `48499841614` PASS.
- MCFE scripted G4 event: run `48501679614` PASS.
- MCFE G5 persistence: run `48500047087` PASS.
- MCFE CN runtime: run `48519745346` PASS; ItemLabel residual=0, CircuitBox residual=0.
- Frozen exact runtime + 8-cycle G7 + canonical SP1: run `48521649116` PASS.
- Frozen exact DTV-N G6 A→B→save→independent reload B→B→C: run `48521699003` PASS.
- Machine G8: `projects/product_candidate/runtime/b1_final_r20_mcfe_for_tsm_v1/G8_RESULT.json` PASS_EXACT_MACHINE.
- Public Workshop byte lock: PASS_EXACT for all 26 active public roots.
- Live Steam Required Items: PASS_EXACT, explicit=27, recursive=27, missing_required_items=[].

Frozen changed payload trees:
- MCFE `d178fda3208c5d3afbf8121b304fc7d1b76fd0811156a945b74a9948d0e64949`
- MCFE CN Runtime 1.1 `0788a7c6c0c962ce8d1ba2f990e118c67338ac8b84ae1fa576c35ada515d3167`
- DTV-N `e5a6f7845fd10becf727ae20bcf3db908326f75a23c81bcf0a687101ec2c7afe`
- DTV-N CN Runtime 1.0 `185d472bbbe47fa0f83f3a10f05e53b820e25738330838d979858e2704256d64`

## Canonical evidence

- Composition: `projects/product_candidate/B1_FINAL_V1.xml`
- Binding: `projects/product_candidate/B1_FINAL_V1_BINDING.json`
- Qualification: `projects/product_candidate/runtime/b1_final_r20_mcfe_for_tsm_v1/QUALIFICATION.json`
- G8: `projects/product_candidate/runtime/b1_final_r20_mcfe_for_tsm_v1/G8_RESULT.json`
- Dependency closure: `projects/product_candidate/runtime/b1_final_r20_mcfe_for_tsm_v1/DEPENDENCY_CLOSURE.json`
- Public byte lock: `release/b1-final/PUBLIC_WORKSHOP_LOCK_R20.json`
- Public byte proof: `projects/product_candidate/runtime/b1_final_r20_public_byte_v1/RESULT.json`
- Release plan: `release/b1-final/PUBLIC_RELEASE_PLAN.json`
- Owner release receipt: `release/b1-final/OWNER_RELEASE_R20_PUBLIC.json`
- Fleet closeout: `release/b1-final/R20_FLEET_LIBRARY_CLOSURE_2026-12-11.json`
- B0 rollback: `projects/product_candidate/B0_BASELINE_V1.xml`
