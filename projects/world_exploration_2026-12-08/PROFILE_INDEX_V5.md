# World Profile Index V5

Target: Barotrauma 1.15.34.1.  
All profiles are repository/test artifacts; they do not modify the user's live game by themselves.

| Profile | Tier | Purpose | Policy |
| --- | --- | --- | --- |
| `QYZ_WORLD_MAIN_V6.xml` | **MAIN** | Current default world stack; New Wrecks content + QYZ CN runtime, **without M&S** | Fresh campaign, real round, save and second-process reload PASS |
| `QYZ_WORLD_OPTIONAL_SALVAGE_V1.xml` | OPTIONAL | MAIN V6 + Movable and Sellable Wrecks | Enable only when towing/recovery/sale gameplay is wanted; multiplayer sync/client acceptance remains |
| `QYZ_AA_EXPERIMENTAL_V3.xml` | EXPERIMENTAL_HIGH_VALUE | MAIN V6 + Enhanced Armaments + Anomalous Artefacts + aggregate CN + QYZ AA delta | Chinese composed closure complete; current-version gameplay/persistence remains |
| `QYZ_WORLD_BEACON_RICH_OPTIONAL_V2.xml` | OPTIONAL | Extra beacon variety | Watch density/generation behavior |
| `QYZ_WORLD_ADDITIVE_VARIETY_LAB_V2.xml` | EXPERIMENTAL | High-density wreck/beacon lab | Disposable save |
| `QYZ_WORLD_ARE_DLC_FIX_PENDING_V1.xml` | EXPERIMENTAL | ARE current-DLC regression profile | Wait for upstream fix |
| `QYZ_MORE_CONTENT_DLC_EXPERIMENT_V2.xml` | EXPERIMENTAL | More Content for Europa DLC check | Disposable |
| `QYZ_EMBER_ISOLATED_V1.xml` | EXPERIMENTAL_MAJOR | Europa Ember alternate ecosystem | Fresh disposable |
| `QYZ_DE_DLC_RISK_MINIMAL_V1.xml` | EXPERIMENTAL_DLC_BLOCKED | DynamicEuropa minimal | Fresh disposable |
| `QYZ_DE_TSM_STRESS_V1.xml` | EXPERIMENTAL_DLC_BLOCKED | DE × T.S.M | Fresh disposable |
| `QYZ_DE_EA_STRESS_V1.xml` | EXPERIMENTAL_DLC_BLOCKED | DE × EA | Fresh disposable |

## Current default

Use **QYZ_WORLD_MAIN_V6.xml** as the world-route authority.

New Wrecks is MAIN because the no-M&S stack has now passed:
1. package/runtime load;
2. multi-seed natural generation;
3. actual CN runtime label hit;
4. fresh campaign creation;
5. real round start;
6. save creation;
7. second-process save reload;
8. campaign status/current location;
9. zero severe errors.

M&S is not removed from the project; it is isolated in the optional salvage profile because its towing/sale mechanics are separable from the wreck-content benefit.

## Historical profiles

`QYZ_WORLD_MAIN_READY_V5.xml`, `QYZ_WORLD_MAIN_TRIAL_V4.xml`, pre-runtime New Wrecks candidates and older V2/V3 profiles are provenance, not defaults.
