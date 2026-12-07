# Military-industrial route handoff V1

Branch: `agent/military-industrial-2026-12-08`
Target game: Barotrauma 1.15.34.1
Baseline: Enhanced Armaments 1.45

This is the single entry point for the weapon/equipment/military-industrial route. No live game configuration was modified.

## 1. MAIN V1

Recommended default military core:
- Enhanced Armaments
- S.A.F.S
- 先进装甲 AdvancedArmor
- Ssparky's Gunnery
- Ammo Storage
- LuaCsForBarotrauma as required by the managed/plugin route
- existing EA Chinese package + QYZ EA CN Delta 1.45
- BetterFabricatorUI as MAIN support outside the combat-definition core

Evidence:
- full composed runtime: **PASS**
- combined top-level Item IDs: **639 unique**
- cross-package duplicate Item IDs: **0**
- shared concrete Override targets: **0**
- current visible Chinese parity on non-EA additions: no material Chinese-specific deficit relative to their English text

Primary files:
- `MAIN_V1.md`
- `MAIN_COMPOSED_STATIC_V1.json`
- `MAIN_CN_AUDIT_V1.md`
- `MECHANICS_DEPENDENCIES_V1.md`
- profile: `profiles/QYZ_TEST_MIL_MAIN_COMPOSED_V1.xml`

## 2. High-value optional extensions

### FFE
- Enhanced Armaments Fuel for the Fire Expansion 1.6.12 / exact 1.15.34.1
- 112 items, 61 weapon-like
- exact EA Item-ID overlap 0
- three intentional EA↔FFE Job Override targets
- pre-delta visible CN gaps: 71
- QYZ FFE CN Delta 1.6.12 visible closure: **0 missing**
- runtime with current local CN delta: **PASS**

### Tidebreaker
- Tidebreaker Arsenals 1.0.59 / exact 1.15.34.1
- 117 items, 75 weapon-like, 46 ammo-like
- exact EA Item-ID overlap 0; exact EA Override-target overlap 0
- stale replacement package is no longer required by the new local text layer
- pre-delta current visible CN gaps: 56
- QYZ Tidebreaker CN Delta 1.0.59 visible closure: **0 missing**
- runtime with current local CN delta: **PASS**

### Expanded stack
MAIN + FFE + Tidebreaker:
- combined unique Item IDs: **868**
- duplicate Item IDs: **0**
- only shared concrete Override targets: the three intentional EA↔FFE Job integrations
- composed runtime: **PASS**
- profile: `profiles/QYZ_TEST_MIL_EXPANDED_OPTIONAL_V1.xml`

## 3. Alternative ecosystem

EK Remastered suite remains a coherent alternative:
- EK Armory Remastered
- EK Gunnery Remastered
- EK Utilities Remastered
- EK Dockyard Remastered
- strong project-local Chinese closure already exists
- Tidebreaker runtime on EK route: PASS
- Ssparky's Gunnery runtime on EK route: PASS

EK Definitive remains mutually exclusive with the Remastered-suite route.

## 4. HOLD / rejected

### Deep Diving Armory
- 0.5.205 / exact 1.15.34.1
- 1198 items; 879 weapon-like; 472 ammo-like; 141 armor-like
- strong native Chinese
- 278 concrete Override targets
- seven exact shared EA Job Override targets
- broad job/location/outpost-generation integration
- required VCE 2.1.0 is currently binary-incompatible with current server
- normal error chain: missing System.Collections.Immutable 9 -> after controlled injection, `Barotrauma.ItemPrefab.tags` ABI failure
- VCE metadata probe: **PENDING**
- transient ABI-rewrite diagnostic runtime: **PENDING/NOT_COMMITTED**

Decision: keep `HOLD_RUNTIME_BLOCKED` unless an upstream/current-API VCE build or a single maintainable exact ABI migration closes the dependency. Do not keep performing open-ended binary surgery through a chain of unrelated API breaks.

### Animated Arms
Startup with EA passes, but 2,842 direct Override targets plus C#/Lua make it a systemic combat engine layer. HOLD_SYSTEMIC.

### Unusual Guns
44 exact shared EA Override targets. Reject additive EA stacking.

### Spicetrauma Immersive Ammunition
EA startup passes but ammunition semantics duplicate/compete with EA and no CN. HOLD_DUPLICATE.

### DSW
EA runtime/structure clean, but current Chinese patch still leaves 101 English-visible items untranslated. OPTIONAL_ENGLISH / HOLD_CN, lower marginal value than FFE/Tide after MAIN closure.

## 5. Industrial support

Preferred:
- BetterFabricatorUI = MAIN support
- Immersive Repairs = OPTIONAL gameplay-depth
- Better Deconstruction = OPTIONAL QOL
- Craft From Containers vs NG Linking Pin = one-slot choice, not both
- Fabricator Stock Display = HOLD_REDUNDANT unless client testing shows a distinct advantage

Economy report: **COMMITTED**
Primary file: `ECONOMY_DECISIONS_V1.md` when available.

## 6. Known non-blocking EA warning

`smgmagazinedepletedfuel` variant has six fabrication RequiredItem entries without explicit `amount`, producing Barotrauma inheritance warnings. MAIN still starts with 0 material errors.

Files:
- `EA_RECIPE_WARNING_V1.md`
- `EA_RECIPE_WARNING_PATCH_PROPOSAL.diff`

The proposed explicit `amount="1"` patch is deliberately not enabled without a client fabrication check or upstream confirmation.

## 7. Core decision tables

- `CANDIDATES_V1.csv`
- `COMPAT_MATRIX_V2.csv`
- `FUNCTIONAL_DEDUP_V1.csv`
- `MILITARY_ECOSYSTEM_V1.csv`
- `SUPPLEMENTAL_FRONTIER_V1.csv`
- `PROFILE_INDEX_V1.md`
- `TRANSLATION_STATE_V1.md`
- `INDUSTRIAL_SUPPORT_DECISIONS_V1.md`
- `STATE_V1.md`
- `DECISIONS_V1.md`

## 8. Remaining client-only gates

Headless/static work does not prove:
- AdvancedArmor ballistic/durability feel
- Ssparky turret visuals, balance and hardpoint/submarine fit
- Ammo Storage physical rack fit and long-campaign upgrade behavior
- total economy/progression pacing with FFE/Tide enabled
- client AI behavior for systemic combat mods

Those are the only reasons the validated high-content route is not blindly promoted to the default live collection.
