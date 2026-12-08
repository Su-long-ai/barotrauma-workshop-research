# Barotrauma 1.15.34.1 — World / Missions / Exploration lane

Branch: `agent/world-exploration-ecosystem-20261208`

Scope: regions, map/location generation, ruins, wrecks, outposts, beacons, missions, events, story/world ecology and compatibility.

The live game configuration is **not** modified by this branch. All XML profiles here are repository-only candidates or disposable test profiles.

## Baseline under this lane

- T.S.M MISSIONS - 问君此去几时还
- Artifacts and Ruins Enhanced
- Astrobiology
- Barotraumatic

Conservative stable profile: `profiles/QYZ_WORLD_MAIN_V3.xml`.

Current integrated world profile: `profiles/QYZ_WORLD_MAIN_V6.xml` (**New Wrecks content-only**, no M&S). Separate salvage lab: `profiles/QYZ_WORLD_OPTIONAL_SALVAGE_V1.xml` (V6 + M&S only). V5 is retained as provenance, not current coupling authority.

## Current tier direction

### MAIN
- T.S.M
- Artifacts and Ruins Enhanced
- Astrobiology
- Barotraumatic
- ADV Beacon Stations

### MAIN / OPTIONAL split
- **New Wrecks + Workshop LuaCs + QYZ New Wrecks CN Runtime** — current 1.15.34.1 natural-generation, fresh campaign, real round and separate-process save/reload are proven **without M&S**; this is the current V6 path.
- **Movable/Sellable Wrecks** — OPTIONAL_SALVAGE only. Current startup/compile/Lua execution and API surface are reusable evidence, but move/recovery/sale persistence, multiplayer synchronization and client interaction remain open. It is not a New Wrecks dependency.

### OPTIONAL
- [BOS] Wrecks — preferred small additive wreck extension.
- Ssparky's Reduxed Wreck Collection — secondary additive wreck extension.
- Astra's Wrecks / SOFA'S WRECKS — variety-lab candidates.
- Beacons Extended — moved out of strict MAIN; older but additive.
- Facehurt / SIN / Beacon Variety — beacon-density lab candidates.
- Wreck Locator / Display Ruin Map — QOL handoff, not world roots.

### EXPERIMENTAL
- DynamicEuropa — current Home & Harbor blocker; fresh disposable campaign only.
- More Content for Europa — structurally clean, but current Home & Harbor issue tracking blocks MAIN/OPTIONAL promotion.
- Europa Ember (BETA) — major alternate story/world/armament ecosystem; semantic integration probe active.
- Frith's Biomes — levelgen route, especially risky with DE.
- Derelicts — explicit `thalamusbrain1` collision with New Wrecks.
- Even More Wrecks — static-clean but runtime/performance history requires isolation.
- DE bridge variants / SFB variants — only in dedicated fresh-save profiles.

### HOLD
Legacy/superseded/broken roots include Into The Abyss, More Level Content [Swan Song], MoreMissionsMod, Simplified Wrecks, Shipwrecks Extended, old More-* component roots, old EA-DE Patch Fix, RAID Outposts, old beacon packs and broken/stale DE extensions. See the decision ledgers for exact reasons.

## Strong findings

1. **Artifacts and Ruins Enhanced is temporarily out of strict MAIN.** The current Workshop state and Dec 2–3 comments show a DLC break under active repair; no older artifact/ruin root in the frozen candidate pool is a safe current replacement. Vanilla ruins remain the stable fallback.\n2. **New Wrecks is current enough to test on 1.15.34.1.** Its stale filelist header is not treated as a rejection by itself. The current Workshop author confirms current/new-expansion use, and its support mod is actively maintained.
3. **New Wrecks and Movable/Sellable are separate promotion objects.** Their two docking-definition overlaps remain understood, but V6 proves New Wrecks without M&S. Use `QYZ_WORLD_OPTIONAL_SALVAGE_V1.xml` only for the opt-in salvage layer.
4. **New Wrecks ↔ Derelicts** both fully override `thalamusbrain1` with materially different values; use an explicit load-order lab, never assume merge semantics.
5. **More Content for Europa** has zero Override roots and no baseline top-level collision in the V2 audit, but public Home & Harbor bug reports make it DLC-fix-pending EXPERIMENTAL.
6. **DynamicEuropa** remains a separate ecosystem, not a MAIN expansion: its current page warns of DLC incompatibility, requires a new campaign and unsafe removal can destroy the map state.
7. **Europa Ember** is a 98 MiB / 450-file major package with story, missions, location/outpost generation, NPC sets, Lua and a large weapons surface. It is treated as an alternate ecosystem until the reference-safe definition probe closes.
8. The first broad sweep of the frozen 1,488-root universe is saturated for this lane. Future work should be semantic integration, runtime validation and newly updated roots, not another indiscriminate search.

## Evidence

- `cloud_static_v2/`: 22/22 first-line packages, semantic top-level/Override audit.
- `cloud_wave2/`: 26/26 second-wave packages.
- `cloud_wave3/`: 19/19 third-wave roots.
- `collision_probe/`: exact XML semantics for known collisions.
- `cloud_cross_shortlist/`: current baseline + additive wreck/beacon shortlist cross-audit.
- `bridge_compare/`: DE bridge alternative file-tree and normalized XML comparison.
- `cloud_ember_cross/`: Europa Ember first cross-stack package audit.
- `ember_semantic_probe/`: broad reference-sensitive Ember probe (useful as a warning, not final conflict count).
- `ember_definition_probe_v2/`: reference-safe Ember definition probe; cloud result pending.
- `cloud_runtime_smoke/`: official Dedicated Server startup/content parse attempt; current run pending.
- `profile_lint/`: dependency/exclusion lint; cloud run pending.

See `CLOUD_VALIDATION_LEDGER_V1.md`, `PROFILE_INDEX_V2.md`, `WORLD_CANDIDATES_V2.csv`, `DE_BRIDGE_DECISIONS_V1.md`, and `WORLD_LANE_SATURATION_LEDGER_V1.md`.


## Current authority

Use `QYZ_WORLD_MAIN_V6.xml`, `QYZ_WORLD_OPTIONAL_SALVAGE_V1.xml`, `WORLD_CANDIDATES_V2.csv`, and `OPTIONAL_SALVAGE_V1.md` for the current New-Wrecks/M&S split. `FINAL_WORLD_TIERS_V5.md` and `PROFILE_INDEX_V4.md` remain provenance for earlier tier decisions and must not re-couple M&S into MAIN.
