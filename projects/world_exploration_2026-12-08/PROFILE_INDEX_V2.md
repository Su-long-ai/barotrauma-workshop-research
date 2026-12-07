# World profile index V2

All profiles are repository-only test/configuration artifacts. None of them mutates the user's live Barotrauma configuration.

| Profile | Tier | Purpose | Save policy |
| --- | --- | --- | --- |
| QYZ_WORLD_MAIN_V2.xml | MAIN | Strict maintained world baseline: T.S.M + ARE + Astrobiology + Barotraumatic + ADV Beacon. Existing non-world stack is inherited but not reclassified here. | Existing-save candidate; ordinary backup recommended |
| QYZ_WORLD_MAIN_PLUS_NEW_WRECKS_CANDIDATE_V2.xml | MAIN_CANDIDATE | MAIN + dependency-closed New Wrecks + Movable/Sellable + LuaCs | Disposable/runtime smoke first; then normal campaign |
| QYZ_WORLD_BEACON_RICH_OPTIONAL_V1.xml | OPTIONAL | MAIN + older Beacons Extended for extra beacon variety | Existing-save candidate; watch beacon generation bugs |
| QYZ_WORLD_ADDITIVE_VARIETY_LAB_V1.xml | EXPERIMENTAL | Maximum additive wreck/beacon density stress lab | Disposable save |
| QYZ_WORLD_WRECK_LAB_V1.xml | EXPERIMENTAL | Minimal New Wrecks dependency closure | Disposable save |
| QYZ_WORLD_WRECK_LAB_DERELICTS_V1.xml | EXPERIMENTAL | Explicit thalamusbrain1 load-order test | Disposable save |
| QYZ_WORLD_RICH_EXPERIMENTAL_V1.xml | EXPERIMENTAL | More Content for Europa DLC-fix observation | Disposable save |
| QYZ_EMBER_ISOLATED_V1.xml | EXPERIMENTAL_MAJOR | Europa Ember isolated major ecosystem | Fresh disposable save |
| QYZ_DE_DLC_RISK_MINIMAL_V1.xml | EXPERIMENTAL | Minimal DynamicEuropa DLC-risk route | Fresh disposable save only |
| QYZ_DE_TSM_STRESS_V1.xml | EXPERIMENTAL | DynamicEuropa × T.S.M integration stress | Fresh disposable save only |
| QYZ_DE_EA_STRESS_V1.xml | EXPERIMENTAL | DynamicEuropa × Enhanced Armaments bridge stress | Fresh disposable save only |
| QYZ_DE_SFB_OFFICIAL_STRESS_V1.xml | EXPERIMENTAL | Official DE-SFB route | Fresh disposable save only |
| QYZ_DE_SFB_ENHANCED_STRESS_V1.xml | EXPERIMENTAL | Enhanced replacement DE-SFB route | Fresh disposable save only |

## World-only interpretation

The strict world decision in MAIN V2 is:
- keep T.S.M, Artifacts and Ruins Enhanced, Astrobiology, Barotraumatic;
- use maintained ADV Beacon Stations as the default beacon expansion;
- move Beacons Extended out of strict MAIN into an OPTIONAL rich-beacon profile;
- keep New Wrecks as a dependency-closed MAIN candidate until runtime/content startup validation closes;
- never enable Movable and Sellable Wrecks without New Wrecks + LuaCs.

The inherited performance/QOL/armaments entries are not endorsements by this lane; their owning lanes retain authority.
