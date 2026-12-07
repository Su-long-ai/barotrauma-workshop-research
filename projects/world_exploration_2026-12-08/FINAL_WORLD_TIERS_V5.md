# World / Missions / Exploration tiers V5

Target: Barotrauma 1.15.34.1.  
Branch: `agent/world-exploration-ecosystem-20261208`.

This supersedes earlier tier snapshots for current world-lane decisions.

## MAIN

### T.S.M MISSIONS — 2852411866
Mission/event/outpost/story baseline.

### Astrobiology — 3745737955
Current package matches 1.15.34.1 and remains additive against the chosen world stack.

### Barotraumatic — 2518816103
Hostile biome/event ecology baseline.

Chinese closure is not open work here: localization branch evidence gives current visible coverage 422/422 using the upstream CN layer plus QYZ delta.

### ADV Beacon Stations — 2544952900
Default maintained beacon expansion.

### Vanilla ruins/artifacts
Intentional temporary fallback while Artifacts and Ruins Enhanced is being repaired for Home & Harbor.

Authoritative stable profile:
- `profiles/QYZ_WORLD_MAIN_V3.xml`

## MAIN_READY

### New Wrecks + Movable and Sellable Wrecks + Workshop LuaCs + QYZ New Wrecks CN Runtime

IDs:
- New Wrecks 2184257427
- Movable and Sellable Wrecks 2772926011
- LuaCsForBarotrauma 2559634234

Support:
- `generated_support/QYZ_New_Wrecks_CN_Runtime_1.0`

Closed evidence:
- semantic collision analysis;
- intended New Wrecks/M&S docking-definition overlap proven equivalent;
- Dedicated Server 1.15.34.1 startup;
- Workshop LuaCs initialization;
- M&S C# plugin compilation/activation;
- M&S three Lua scripts execute;
- 10/10 wreck-description CN keys;
- 26/26 confirmed high-value ItemLabel runtime mappings;
- support script loads on current server with zero severe errors;
- fresh campaign creation;
- initial campaign round start/end;
- campaign object remains active after round;
- real multiplayer campaign save written: 82,522 bytes, SHA-256 D5ECA2D4C05D3AE3969D8E348AD94A4AF3561E31775D2EA1A43D5C469F1A786C.

Still open before calling this unconditional MAIN:
- observe a mapped New Wrecks target in a generated round and a positive runtime ItemLabel hit;
- M&S move/recover/sell user interaction;
- cross-level progression with a living client.

Preferred candidate profile:
- `profiles/QYZ_WORLD_MAIN_READY_V5.xml`

## OPTIONAL

- [BOS] Wrecks — preferred second additive wreck family after New Wrecks.
- Ssparky's Reduxed Wreck Collection — secondary additive wreck extension.
- Astra's Wrecks / SOFA'S WRECKS — variety-lab only until density/performance value is demonstrated.
- Beacons Extended — older additive pack; kept outside strict MAIN.
- Facehurt / SIN / Beacon Variety — optional density lab, not default.
- Wreck Locator / Display Ruin Map — QOL handoff, not world roots.

## EXPERIMENTAL_HIGH_VALUE

### Anomalous Artefacts — 3169653196
Current 1.15.34.1 MAIN_READY-era stack startup passes with Enhanced Armaments, but:
- Steam still marks the root incompatible;
- existing 2861028841 aggregate CN support covers 546/593 root English keys and only 541/593 with Han-valued text;
- precise localization audit target is 47 absent root keys + 5 overlapping non-Han values;
- anomaly missions/effects/campaign persistence are not yet gameplay-proven.

Profile:
- `profiles/QYZ_AA_EXPERIMENTAL_V2.xml`

Dedicated EA CN layers must remain above the aggregate AA/EA translation pack.

## EXPERIMENTAL / DLC-FIX-PENDING

### Artifacts and Ruins Enhanced — 3218219821
Conceptual ruin/artifact baseline, currently broken after Home & Harbor and under active upstream repair.

### More Content for Europa — 3696204435
Structurally clean in static audit but current DLC-specific issue tracking blocks promotion.

### Even More Wrecks — 3245829510
Static-clean candidate with historical runtime/performance/corruption concerns.

### Derelicts — 3022590499
Real full `thalamusbrain1` override conflict with New Wrecks; explicit ordered lab only.

### Frith's Biomes — 2020332046
Large level-generation override surface; DE overlap includes real `piezocrystal` conflict.

## EXPERIMENTAL_MAJOR_ALTERNATE

### Europa Ember — 3791977913
Major alternate story/world/armament ecosystem. Reference-safe conflict surface is only nine unique identifiers, but those are material:
- seven EA job overrides;
- `abandonedoutpostnpcs`;
- `outpostnpcs1`;
- T.S.M also conflicts on `outpostnpcs1`.

Keep isolated until a deliberate compatibility layer is built.

## EXPERIMENTAL_DLC_BLOCKED

### DynamicEuropa — 2532991202
Current upstream DLC incompatibility remains a hard MAIN blocker. Fresh disposable campaign only; unsafe removal semantics remain.

Use only dedicated DE profiles/bridges.

## HOLD / SUPERSEDED

Legacy, broken, redundant or explicitly superseded roots remain HOLD, including:
- Into The Abyss;
- More Level Content [Swan Song];
- MoreMissionsMod;
- Simplified Wrecks;
- Shipwrecks Extended;
- old More Outposts/Wrecks/Beacons roots;
- legacy beacon packs;
- project shipwrecks;
- Wreck Corpses variants;
- RAID Outposts;
- old DE side extensions;
- obsolete EA-DE fix 3371111639;
- old AOCS / Artifacts extended fallback family.

## Current cloud authority

Strong current evidence includes:
- 22/22 primary semantic package audit;
- 26/26 second wave;
- 19/19 third wave;
- targeted collision semantics;
- current shortlist cross-stack audit;
- DE bridge comparison;
- Ember reference-safe overlap;
- current Windows server/Lua plugin startup;
- current AA startup/translation audit;
- New Wrecks CN support gate 47894890045;
- fresh campaign + real round + save run 47894775539;
- multi-seed generated-wreck matrix currently tracked separately.

## Promotion policy

Do not demote MAIN_READY merely because source .sub files still contain English. The selected profile provides support-aware native text/Lua closure.

Do not promote MAIN_READY to unconditional MAIN until the remaining gameplay-specific evidence above is closed or explicitly accepted as a manual-play gate.
