# World profile index V3

Target: Barotrauma 1.15.34.1.  
All profiles are repository-only candidates/test artifacts. None modifies the user's live configuration.

| Profile | Tier | Purpose | Save/runtime policy |
| --- | --- | --- | --- |
| `QYZ_WORLD_MAIN_V3.xml` | MAIN | Strict world baseline: T.S.M + Astrobiology + Barotraumatic + ADV Beacon; vanilla ruins while ARE is broken | Existing-save candidate; normal backup |
| `QYZ_WORLD_MAIN_TRIAL_V4.xml` | MAIN_TRIAL | MAIN V3 + New Wrecks + Movable/Sellable + Workshop LuaCs | Current 1.15.34.1 startup/Lua pass; disposable campaign-functional smoke remains |
| `QYZ_AA_EXPERIMENTAL_V2.xml` | EXPERIMENTAL_HIGH_VALUE | MAIN_TRIAL + Enhanced Armaments + Anomalous Artefacts + aggregate AA CN support | Current startup pass; gameplay + residual ~47-key CN delta remain |
| `QYZ_WORLD_BEACON_RICH_OPTIONAL_V2.xml` | OPTIONAL | MAIN V3 + older Beacons Extended for more beacon variety | Existing-save candidate; observe beacon density |
| `QYZ_WORLD_ADDITIVE_VARIETY_LAB_V2.xml` | EXPERIMENTAL | MAIN V3 + New Wrecks + multiple zero-override wreck/beacon packs | Disposable density/performance lab |
| `QYZ_WORLD_WRECK_LAB_V1.xml` | EXPERIMENTAL | Minimal New Wrecks dependency closure | Disposable |
| `QYZ_WORLD_WRECK_LAB_DERELICTS_V1.xml` | EXPERIMENTAL | Explicit Derelicts/New Wrecks `thalamusbrain1` order test | Disposable only |
| `QYZ_WORLD_ARE_DLC_FIX_PENDING_V1.xml` | EXPERIMENTAL | MAIN V3 + Artifacts and Ruins Enhanced | Wait for upstream Home & Harbor fix, then regress |
| `QYZ_MORE_CONTENT_DLC_EXPERIMENT_V2.xml` | EXPERIMENTAL | MAIN V3 + More Content for Europa | Disposable Home & Harbor fix-validation campaign |
| `QYZ_EMBER_ISOLATED_V1.xml` | EXPERIMENTAL_MAJOR_ALTERNATE | Europa Ember alternate story/world/armament ecosystem | Fresh disposable; explicit EA/T.S.M compat required before stacking |
| `QYZ_DE_DLC_RISK_MINIMAL_V1.xml` | EXPERIMENTAL_DLC_BLOCKED | Minimal DynamicEuropa route | Fresh disposable campaign only |
| `QYZ_DE_TSM_STRESS_V1.xml` | EXPERIMENTAL_DLC_BLOCKED | DynamicEuropa × T.S.M stress | Fresh disposable only |
| `QYZ_DE_EA_STRESS_V1.xml` | EXPERIMENTAL_DLC_BLOCKED | DynamicEuropa × Enhanced Armaments bridge stress | Fresh disposable only |
| `QYZ_DE_SFB_OFFICIAL_STRESS_V1.xml` | EXPERIMENTAL_DLC_BLOCKED | Official DE-SFB route | Fresh disposable only |
| `QYZ_DE_SFB_ENHANCED_STRESS_V1.xml` | EXPERIMENTAL_DLC_BLOCKED | Enhanced replacement DE-SFB route | Fresh disposable only |

## Superseded profiles

Do not use V1/V2 or the pre-runtime New Wrecks candidate profiles as defaults. They are retained only for provenance.

## Current promotion gates

### New Wrecks
Already closed:
- semantic collision gate;
- current 1.15.34.1 content-package startup;
- Workshop LuaCs initialization;
- Movable/Sellable C# assembly activation;
- Movable/Sellable Lua script execution.

Still open:
- New Wrecks visible-English closure: `QYZ_New_Wrecks_CN_Runtime_1.0` is under current-server validation;
- disposable campaign functional smoke: wreck spawn / Thalamus / move-recover-sell / level transition / save-reload.

### Artifacts and Ruins Enhanced
Blocked by current upstream Home & Harbor incompatibility. Vanilla ruins remain the stable MAIN fallback.

### Anomalous Artefacts
Current-stack startup passes on 1.15.34.1, but Steam still marks it incompatible and existing CN support covers only ~91.2% of current English keys. Treat as experimental until gameplay and the residual CN delta close.

### DynamicEuropa
Hard-blocked from MAIN by current DLC incompatibility and fresh-save/removal semantics regardless of static compatibility.

## Ownership boundary

This lane owns world/content tiering and world-specific compatibility. Inherited QOL/performance/armament entries remain governed by their specialist routes.
