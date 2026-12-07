# Europa Ember integration decision V2

Target: Barotrauma 1.15.34.1  
Package: 3791977913 — 木卫2余烬（BETA测试） / Europa Ember  
Cloud evidence: runs 47878924226, 47879489801, 47880075554.

## Decision

**Tier: EXPERIMENTAL_MAJOR_ALTERNATE.**

Europa Ember is not a clean additive content pack for the current T.S.M + Enhanced Armaments stack. Keep it as an **alternate major ecosystem** unless a deliberate compatibility layer is enabled.

Its current `filelist.xml` declares no Workshop dependency. It directly ships its own weapons/ammunition, jobs, NPC sets, missions, random events, location types, outpost generation, non-player submarines and outpost modules.

## Package footprint

- modversion 0.712
- filelist gameversion 1.15.33.2
- 450 files / about 98 MiB in the cloud snapshot
- Simplified Chinese and English text included
- first-pass V2: 274 modeled top-level definitions, 8 Override roots
- reference-safe V2: 484 outermost identifier-bearing definitions

## Real conflicts after removing false reference matches

The first broad identifier probe intentionally over-counted nested references such as `<Item identifier="wrench" />`. The reference-safe V2 treats only the outermost identifier-bearing elements as definitions.

That leaves only **10 pairwise conflict records / 9 unique identifiers** involving Europa Ember.

### Enhanced Armaments ↔ Europa Ember

Both packages Override:
- `job:assistant`
- `job:captain`
- `job:engineer`
- `job:mechanic`
- `job:medicaldoctor`
- `job:securityofficer`
- `job:watchman`
- `npcset:abandonedoutpostnpcs`
- `npcset:outpostnpcs1`

These are material conflicts. Ember changes PvP skill values and job gear, while the NPC-set definitions also differ in weapons, ammunition and armor.

### T.S.M ↔ Europa Ember

Both Override:
- `npcset:outpostnpcs1`

The NPC composition/loadout data differs materially.

### No true outermost-definition overlap found in the same probe

Against Astrobiology, Barotraumatic, New Wrecks, More Content for Europa, ADV Beacon Stations or Artifacts and Ruins Enhanced.

That does not by itself promote those combinations: runtime/Lua/save/DLC gates remain independent.

## Compatibility-layer design

A future `QYZ Ember + EA + TSM Compat` package is feasible because the real collision surface is only **9 unique identifiers**. It must load above Ember, Enhanced Armaments and T.S.M and provide one final Override for each selected identifier.

Do not generate a mechanical last-file-wins patch.

For the seven jobs, choose one coherent PvE base, choose one PvP skill progression, merge item sets only when all referenced items exist, and preserve preview sprites plus autonomous/appropriate orders.

For `outpostnpcs1`, preserve T.S.M mission/faction NPC assumptions while selecting one coherent ordinary-outpost equipment ecosystem. Ember NPC variants may be added only when their item dependencies are present.

For `abandonedoutpostnpcs`, preserve encounter difficulty and role coverage while using only guaranteed item identifiers.

Until that merge is deliberately built and runtime-tested, `QYZ_EMBER_ISOLATED_V1.xml` is the authoritative Ember profile.

## DynamicEuropa

Do not combine Ember with DynamicEuropa merely because community compatibility work exists. DynamicEuropa itself remains blocked by current Home & Harbor compatibility warnings, so Ember×DE is lower priority than closing Ember×EA×T.S.M semantics.
