# World / Missions / Exploration tiers V3

Target: Barotrauma 1.15.34.1.  
Branch: `agent/world-exploration-ecosystem-20261208`.

This is the current authoritative world-lane tier snapshot. It supersedes earlier V1/V2 tier notes where current Home & Harbor evidence changed the answer.

## MAIN

### T.S.M MISSIONS — 2852411866
Primary mission/event/outpost/wreck story baseline.

### Astrobiology — 3745737955
Current package header matches 1.15.34.1. Its spawn/event model is additive rather than a vanilla spawn replacement, and cloud semantic scans find no current world-baseline definition collision.

### Barotraumatic — 2518816103
Primary hostile-biome/event ecology baseline.

### ADV Beacon Stations — 2544952900
Current maintained beacon expansion and the default beacon pack in strict MAIN. Prefer it over older Beacons Extended.

### Vanilla ruins/artifacts
Temporary deliberate fallback. Artifacts and Ruins Enhanced is isolated until its current post-Home-&-Harbor fix lands; audited legacy artifact packs are not safer replacements.

Authoritative strict profile:
- `profiles/QYZ_WORLD_MAIN_V3.xml`

## MAIN_CANDIDATE

### New Wrecks + Movable and Sellable Wrecks + LuaCs
IDs:
- New Wrecks 2184257427
- Movable and Sellable Wrecks 2772926011
- LuaCsForBarotrauma 2559634234

Treat these as one dependency-closed unit.

Evidence:
- New Wrecks current author confirmation for the new expansion;
- M&S actively maintained after the update;
- no semantic top-level collision with strict world baseline;
- only two shared definitions between New Wrecks and M&S, both intended wreck docking definitions;
- `dockingportwrecked` is byte-identical;
- `dockinghatchwrecked` is identical after whitespace normalization.

Remaining gate:
- real LuaCs/runtime campaign smoke, because cloud Dedicated Server installation was blocked before mod loading.

Profile:
- `profiles/QYZ_WORLD_MAIN_PLUS_NEW_WRECKS_CANDIDATE_V3.xml`

## OPTIONAL

### [BOS] Wrecks — 2776997644
Preferred small additive wreck extension after New Wrecks. Zero Override roots in cloud package scan and no modeled baseline collision.

### Ssparky's Reduxed Wreck Collection — 3050033928
Secondary additive wreck extension; zero Override roots.

### Astra's Wrecks — 2552778989
Additive variety-lab candidate; do not increase wreck pool density by default without runtime/quality sampling.

### SOFA'S WRECKS — 2497415213
Same role as Astra: optional variety, not default density.

### Beacons Extended — 2389600483
Older but additive; moved out of strict MAIN. Use only in beacon-rich optional profile.

### Facehurt's / SIN / Beacon Variety
Static-clean optional beacon density candidates; the current MAIN already has ADV, so zero conflict alone is not enough reason to enable all of them.

### Wreck Locator / Display Ruin Map
Useful exploration QOL handoff, not world-content roots.

## EXPERIMENTAL

### Artifacts and Ruins Enhanced — 3218219821
**DLC_FIX_PENDING.**
Current Workshop state is incompatible after the new update and the author is actively repairing it. Keep as the conceptual ruin baseline but isolate it until a current fix passes the existing audits.

Profile:
- `profiles/QYZ_WORLD_ARE_DLC_FIX_PENDING_V1.xml`

### DynamicEuropa — 2532991202
**DLC_BLOCKED.**
Current author warning says not yet compatible with the DLC. Requires fresh campaign; removal can destroy map state. Never add to an established campaign.

Only use the dedicated DE profiles.

### More Content for Europa — 3696204435
Static structure is surprisingly clean: zero Override roots in the modeled scan and near-complete Simplified-Chinese text. However, current Home & Harbor issue tracking and DLC-specific reports block promotion.

### Europa Ember — 3791977913
**EXPERIMENTAL_MAJOR_ALTERNATE.**
Major standalone story/world/armament ecosystem. Reference-safe probe finds real override conflicts with Enhanced Armaments on seven job definitions plus two NPC sets, and with T.S.M on `outpostnpcs1`.

Use `QYZ_EMBER_ISOLATED_V1.xml` until a deliberate nine-identifier compatibility layer is built.

### Frith's Biomes — 2020332046
Level-generation route with broad Override footprint. DynamicEuropa overlap includes a real `piezocrystal` conflict; only test with the dedicated compatibility patch.

### Derelicts — 3022590499
Real `thalamusbrain1` collision with New Wrecks. Both packages supply materially different full overrides. Only use the explicit ordered wreck lab.

### Even More Wrecks — 3245829510
Static-clean candidate, but runtime/performance/corruption history makes runtime behavior the gate.

### BT-EW-T.S.M EventSet ALPHA — 3146260597
High-intensity cross-lane event ecosystem with 47 Override roots. Not a stable world addition.

## HOLD / SUPERSEDED

- Into The Abyss — old paused overhaul.
- More Level Content [Swan Song] — DLC-discontinued.
- MoreMissionsMod — author states vanilla-oriented and mission-mod conflicts likely.
- Simplified Wrecks — current incompatibility evidence plus broad definition replacement.
- Shipwrecks Extended — legacy/redundant against maintained wreck packs.
- old More Outposts / More Wrecks / More Beacons roots — replaced by More Content for Europa; never stack old and new family.
- legacy beacon packs: BOS Beacons, AeonBeaconStations, Timid's.
- project shipwrecks — ancient header, no current advantage.
- Wreck Corpses variants — current incompatibility/override collision.
- RAID Outposts — waiting on DLC repair.
- broken/stale DynamicEuropa side extensions documented in DE bridge ledger.
- old EA-DE Patch Fix 3371111639 — its author points users to maintained 3588062852.
- More Arts (AOCS), AOCS balanced fork, Artifacts extended, revived Artifacts extended — audited as unsafe/legacy ruin fallbacks.

## Save / profile policy

- MAIN V3: existing-save candidate; ordinary backup still recommended.
- New Wrecks candidate: disposable smoke first, then normal campaign after Lua runtime passes.
- ARE fix-pending: disposable until upstream current fix.
- DynamicEuropa: fresh disposable campaign only.
- More Content: disposable DLC test campaign.
- Europa Ember: isolated fresh/disposable profile during integration work.
- Derelicts + New Wrecks: explicit collision lab only.

## Cloud evidence summary

Successful:
- 47874594044 — primary 22-package semantic audit
- 47875635837 — 26-package wave 2
- 47876026333 — exact collision semantics
- 47876336199 — shortlist cross-stack audit
- 47877458330 — DynamicEuropa bridge comparison
- 47877574827 — 19-package wave 3
- 47878924226 — Europa Ember cross-stack
- 47879489801 — broad Ember semantic probe
- 47880075554 — reference-safe Ember definition probe
- 47880868252 — current MAIN V3/profile dependency lint
- 47880979707 — ruin fallback audit

Cloud runtime server install:
- blocked at infrastructure layer before any mod load; see `CLOUD_RUNTIME_BLOCKED_V1.md`.

## Next high-value successors

1. close New Wrecks + M&S Lua/runtime campaign smoke through a materially different runtime path;
2. monitor and retest the next Artifacts and Ruins Enhanced DLC-fix update;
3. if Europa Ember is desired as a combined stack, build the nine-identifier EA/T.S.M compatibility layer instead of relying on load order;
4. runtime-sample BOS/Ssparky wreck density before promoting any second wreck pack;
5. keep DynamicEuropa isolated until upstream explicitly closes the DLC blocker.
