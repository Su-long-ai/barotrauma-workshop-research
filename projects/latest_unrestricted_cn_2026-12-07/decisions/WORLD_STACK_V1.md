# World/content stack V1

## Default rich-world test stack

Keep all of these for the first integrated smoke test:

- 2518816103 — Barotraumatic
- 2852411866 — T.S.M MISSIONS
- 3218219821 — Artifacts and Ruins Enhanced
- 2772926011 — Movable and Sellable Wrecks
- 2389600483 — Beacons Extended
- 2544952900 — ADV Beacon Stations

### Why both beacon packs survive V1

This is deliberately not a premature dedupe.

- ADV Beacon Stations advertises 54 additive beacon stations and says it can be used with other mods.
- Beacons Extended advertises 56 additive beacon stations and says it is compatible with other basic beacon mods unless filenames conflict.
- Current Barotraumatic ecosystem collections commonly carry both.
- Their overlap is thematic rather than obviously substitutive: more station designs is direct content gain.
- Therefore the global-benefit decision is test both together first, not remove one just because they occupy the same category.

Reject one only if smoke testing finds duplicate prefab/file-name errors, broken beacon generation, meaningful campaign bloat/performance cost, or a clearly inferior station set.

### T.S.M + Barotraumatic

T.S.M says it is compatible with most mods and only gives a special map-order rule: if another mod changes map size, load T.S.M below it.

Barotraumatic says it is generally safe near the top of the load order. Mods that edit creature spawn lists, EventManagerSettings or vanilla afflictions must be loaded below it.

No special BT/T.S.M EventSet bridge is part of the neutral default. The current BT-EW-T.S.M EventSet ALPHA is specifically an integration for a larger EuropaWar/Enhanced Husks stack; adopting it would silently force extra gameplay directions into the neutral default.

### Artifacts and Ruins Enhanced

Keep in default V1: additive/reworked exploration loop; Simplified Chinese credited in the root; semi-compatible with other artifact mods.

Respect its explicit order: Enhanced Reactors (if used) -> Artifacts and Ruins Enhanced -> Robotrauma / Extract It / other ruin-item overrides (if used). None of those downstream override mods are part of the initial neutral default.

### Wreck content

Movable and Sellable Wrecks stays because it changes what the player can do with wrecks rather than merely adding another pack of wreck layouts.

Additional large wreck packs remain optional until the first test proves the base world stack is stable; this avoids growing the initial smoke surface without losing the candidates from the collection.

## Result

No world-content candidate above is removed at this stage. The first integrated runtime test deliberately maximizes complementary content while avoiding known stack-level overhauls.
