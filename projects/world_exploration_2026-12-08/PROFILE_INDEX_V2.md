# World profile index V2

All profiles are repository-only test/configuration artifacts. None of them mutates the user's live Barotrauma configuration.

| Profile | Tier | Purpose | Save policy |
| --- | --- | --- | --- |
| QYZ_WORLD_MAIN_V2.xml | SUPERSEDED | Pre-DLC-evidence strict profile; superseded after current ARE incompatibility evidence. | Do not use as default |\n| QYZ_WORLD_MAIN_V3.xml | MAIN | Current strict world baseline: T.S.M + Astrobiology + Barotraumatic + ADV Beacon. ARE is isolated pending its DLC fix. | Existing-save candidate; ordinary backup recommended |
| QYZ_WORLD_MAIN_PLUS_NEW_WRECKS_CANDIDATE_V2.xml | SUPERSEDED | Candidate based on old MAIN V2 | Do not use as default |\n| QYZ_WORLD_MAIN_PLUS_NEW_WRECKS_CANDIDATE_V3.xml | SUPERSEDED | Pre-runtime candidate profile | Use V4 trial profile instead |\n| QYZ_WORLD_MAIN_TRIAL_V4.xml | MAIN_TRIAL | MAIN V3 + dependency-closed New Wrecks + M&S + current Workshop LuaCs; 1.15.34.1 startup/Lua pass | Disposable campaign-functional smoke, then promote to MAIN if save/reload and wreck hooks pass |
| QYZ_WORLD_BEACON_RICH_OPTIONAL_V1.xml | SUPERSEDED | Optional beacon profile based on old MAIN V2 | Do not use as default |\n| QYZ_WORLD_BEACON_RICH_OPTIONAL_V2.xml | OPTIONAL | MAIN V3 + older Beacons Extended for extra beacon variety | Existing-save candidate; watch beacon generation bugs |\n| QYZ_WORLD_ARE_DLC_FIX_PENDING_V1.xml | EXPERIMENTAL | MAIN V3 + Artifacts and Ruins Enhanced while upstream is repairing the DLC break | Disposable save until upstream fix |
| QYZ_WORLD_ADDITIVE_VARIETY_LAB_V1.xml | SUPERSEDED | Old maximum-variety lab inherited the now-isolated ARE baseline | Do not use |\n| QYZ_WORLD_ADDITIVE_VARIETY_LAB_V2.xml | EXPERIMENTAL | MAIN V3 + dependency-closed New Wrecks + multiple static-clean wreck/beacon packs | Disposable density/performance lab |
| QYZ_WORLD_WRECK_LAB_V1.xml | EXPERIMENTAL | Minimal New Wrecks dependency closure | Disposable save |
| QYZ_WORLD_WRECK_LAB_DERELICTS_V1.xml | EXPERIMENTAL | Explicit thalamusbrain1 load-order test | Disposable save |
| QYZ_WORLD_RICH_EXPERIMENTAL_V1.xml | SUPERSEDED | Older More Content experiment inherited ARE | Do not use |\n| QYZ_MORE_CONTENT_DLC_EXPERIMENT_V2.xml | EXPERIMENTAL | MAIN V3 + More Content for Europa only | Disposable Home & Harbor fix-validation save |
| QYZ_EMBER_ISOLATED_V1.xml | EXPERIMENTAL_MAJOR | Europa Ember isolated major ecosystem | Fresh disposable save |
| QYZ_DE_DLC_RISK_MINIMAL_V1.xml | EXPERIMENTAL | Minimal DynamicEuropa DLC-risk route | Fresh disposable save only |
| QYZ_DE_TSM_STRESS_V1.xml | EXPERIMENTAL | DynamicEuropa × T.S.M integration stress | Fresh disposable save only |
| QYZ_DE_EA_STRESS_V1.xml | EXPERIMENTAL | DynamicEuropa × Enhanced Armaments bridge stress | Fresh disposable save only |
| QYZ_DE_SFB_OFFICIAL_STRESS_V1.xml | EXPERIMENTAL | Official DE-SFB route | Fresh disposable save only |
| QYZ_DE_SFB_ENHANCED_STRESS_V1.xml | EXPERIMENTAL | Enhanced replacement DE-SFB route | Fresh disposable save only |

## World-only interpretation

The strict world decision in MAIN V2 is:
- keep T.S.M, Astrobiology and Barotraumatic;\n- keep Artifacts and Ruins Enhanced as a baseline reference but isolate it until the current DLC break is fixed;
- use maintained ADV Beacon Stations as the default beacon expansion;
- move Beacons Extended out of strict MAIN into an OPTIONAL rich-beacon profile;
- keep New Wrecks as a dependency-closed MAIN candidate until runtime/content startup validation closes;
- never enable Movable and Sellable Wrecks without New Wrecks + LuaCs.

The inherited performance/QOL/armaments entries are not endorsements by this lane; their owning lanes retain authority.
