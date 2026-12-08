# Barotraumatic representative G4 target contract — 2026-12-09

Authority:
- current Workshop 2518816103 / Barotraumatic 1.0.282 on Barotrauma 1.15.34.1;
- current authored event graph: `barotraumatic_event_structure/RESULT.json`;
- historical production reference audit: `audit/bt-production-spawn-2026-12-08`.

## Why this gate is narrow

Current Barotraumatic contains a very large authored event surface:
- 295 custom species in the current event-structure audit;
- 5,234 EventSet nodes;
- 13,749 MonsterEvent rows that resolve to BT-defined species in that audit.

A representative G4 should prove a **normal main-path production encounter**, not try to exhaust every cave/ruin/wreck/abyss branch.

The selected representative is the starting Cold Caverns main-path `Cold20` family:
- top-level Cold Caverns production set;
- `mainpathfish`;
- `MinDistanceTraveled=0.20`;
- one naturally selected MonsterEvent;
- no cave, ruin, wreck, beacon or abyss prerequisite.

The test may accelerate the player submarine along the already-selected real route until the engine's own `EventManager.distanceTraveled >= 0.20`. It must not issue an `event`, monster, or target-creature spawn command.

## Explicitly excluded broken historical references

Do **not** use the following as representative pass/fail targets:

- `Watcherold` — 15 current production references historically lacked a current registered exact species definition; the old author's separate retired creature pack contained an exact donor, but redistribution/enablement was deliberately not promoted.
- `Charybdisdol` — unresolved exact production reference; nearby names are not valid aliases.
- `WatcherWanderer` — historical production references lack the current exact registered species in the audited scope.
- `Yellowboy_hatchling` — current definition naming differs (`Yellowboyhatchling`), so it is a separate compatibility issue.

A failure to instantiate one of those references is not evidence that the whole current BT natural event system is broken, and restoring them is not required for the representative Cold20 G4.

## Current positive target pool

The live-client gate watches BT-defined Cold20 candidates that are present in the current package, including:
`Icecrab`, `Minoga`, `Whitefish`, `Crawlerold`, `Crawlersmart`, `Barahna`,
`Iceshark`, `Europantrout`, `Hammerhead_young`, `Hullfish`, `Scorpion`,
`Barracuda`, `Paralyticshark`, `Seaurchin`, `Seaurchinqueen`, `Icewhale`,
`Molochrandom`, `Praywhale`, `Endwormcoral`, `Giantcrabice`,
`Stonewandererice`, `Trichordate`, `Trichordatemetalvore`, and
`Stonewanderericelarge`.

Gate workflow:
`.github/workflows/hostile-barotraumatic-g4-liveclient.yml`

Pass requires:
1. a real campaign protocol client;
2. a real travel round;
3. engine `distanceTraveled >= 0.20`;
4. at least one target-pool species observed naturally in `Character.CharacterList`;
5. no event/monster/target spawn command;
6. no hard runtime error.

This representative G4 does not claim that every BT production reference is repaired; the historical unresolved-reference ledger remains separate.
