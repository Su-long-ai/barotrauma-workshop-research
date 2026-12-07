# World profile index V4

Target: Barotrauma 1.15.34.1.

| Profile | Tier | Purpose | Current evidence |
| --- | --- | --- | --- |
| `QYZ_WORLD_MAIN_V3.xml` | MAIN | Stable world baseline | Current static/runtime basis; vanilla ruins fallback |
| `QYZ_WORLD_MAIN_READY_V5.xml` | MAIN_READY | MAIN + New Wrecks/M&S/LuaCs + QYZ New Wrecks CN support | Current server/Lua + fresh campaign + round + save + visible-text support gates pass |
| `QYZ_AA_EXPERIMENTAL_V2.xml` | EXPERIMENTAL_HIGH_VALUE | MAIN-ready-era stack + EA + AA + aggregate AA CN | Current startup pass; 52 potential CN residues + gameplay gate |
| `QYZ_WORLD_BEACON_RICH_OPTIONAL_V2.xml` | OPTIONAL | MAIN + Beacons Extended | Additive density option |
| `QYZ_WORLD_ADDITIVE_VARIETY_LAB_V2.xml` | EXPERIMENTAL | Multiple wreck/beacon families | Disposable density/performance lab |
| `QYZ_WORLD_WRECK_LAB_DERELICTS_V1.xml` | EXPERIMENTAL | Derelicts/New Wrecks collision | Explicit order test only |
| `QYZ_WORLD_ARE_DLC_FIX_PENDING_V1.xml` | EXPERIMENTAL | ARE regression slot | Wait for upstream Home & Harbor fix |
| `QYZ_MORE_CONTENT_DLC_EXPERIMENT_V2.xml` | EXPERIMENTAL | More Content DLC validation | Disposable campaign |
| `QYZ_EMBER_ISOLATED_V1.xml` | EXPERIMENTAL_MAJOR_ALTERNATE | Europa Ember ecosystem | Explicit EA/T.S.M compat required |
| `QYZ_DE_DLC_RISK_MINIMAL_V1.xml` | EXPERIMENTAL_DLC_BLOCKED | Minimal DE | Fresh disposable only |
| `QYZ_DE_TSM_STRESS_V1.xml` | EXPERIMENTAL_DLC_BLOCKED | DE×T.S.M | Fresh disposable only |
| `QYZ_DE_EA_STRESS_V1.xml` | EXPERIMENTAL_DLC_BLOCKED | DE×EA | Fresh disposable only |
| `QYZ_DE_SFB_OFFICIAL_STRESS_V1.xml` | EXPERIMENTAL_DLC_BLOCKED | Official DE-SFB | Fresh disposable only |
| `QYZ_DE_SFB_ENHANCED_STRESS_V1.xml` | EXPERIMENTAL_DLC_BLOCKED | Enhanced DE-SFB replacement | Fresh disposable only |

## Superseded
V1/V2 profiles, `QYZ_WORLD_MAIN_TRIAL_V4.xml`, and pre-CN New Wrecks candidates remain provenance only. Use MAIN V3 for conservative play or MAIN_READY V5 for the preferred next integrated world build.

## Machine gates
- `scripts/lint_world_profiles.py` enforces dependency closure and exclusion policy.
- `scripts/validate_new_wrecks_cn_support.py` enforces 10 description keys + 26 exact labels + runtime hook scope.
- `NEW_WRECKS_VISIBLE_TEXT_CLOSURE_V1.json` defines support-aware semantics for global compatibility.
