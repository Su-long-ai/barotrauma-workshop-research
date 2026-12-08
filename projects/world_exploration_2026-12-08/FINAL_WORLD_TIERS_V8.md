# Final World Tiers V8

Target: **Barotrauma 1.15.34.1**  
Authority date: **2026-12-09**

This supersedes `FINAL_WORLD_TIERS_V6.md` and the V7 transition note for current world-route decisions. Historical files remain provenance only.

## MAIN — current exact profile

Authority profile: `profiles/QYZ_WORLD_MAIN_V8.xml`  
Exact SHA-256: `0cea5e4440cd8180ebf93e88c0a2742316be53fc4ce97fbdf0d0b47f678a6d9d`

World/content roots:
- **2852411866 — T.S.M MISSIONS**
- **3745737955 — Astrobiology**
- **2518816103 — Barotraumatic**
- **2544952900 — ADV Beacon Stations**
- **2184257427 — New Wrecks For Barotrauma**
- **2559634234 — LuaCsForBarotrauma**

World support:
- **QYZ Barotraumatic CN Delta 1.0.282**
- **QYZ New Wrecks CN Runtime 1.0**
- **QYZ ADV Beacon CN Runtime 1.4**

V8 also inherits the current integrated performance/QOL/military roots already present in the exact profile. Those entries remain owned by their specialist routes; world tiering does not re-adjudicate them.

### Current profile gates

- dependency/order lint: **PASS**
- G5 campaign/save-reload lineage: **PASS_PROFILE**
- G6 A→station B→clean reload B→depart toward C: **PASS_PROFILE**, Actions **48142632141**
- G7 fresh campaign + two clean-process exact reloads, three 85.281 s rounds: **PASS_PROFILE**, Actions **48142151125**
- exact G6/G7 evidence: `WORLD_MAIN_V8_G6_G7_ACCEPTANCE_2026-12-09.md`

The same immutable profile bytes passed both G6 and G7. Do not replay those gates merely because a candidate-local semantic gate remains open.

## MAIN candidate-specific semantics

### New Wrecks — closed for MAIN

Retain as MAIN. Existing evidence already proves:
- no hard dependency on Movable and Sellable Wrecks;
- natural wreck content on current game;
- real mapped ItemLabel plus production CN patch hit;
- campaign save/reload;
- exact V8 G6/G7 coexistence.

Movable and Sellable Wrecks remains separate.

### ADV Beacon — closed at server/profile layer

Retain as MAIN with **QYZ ADV Beacon CN Runtime 1.4**.
- natural beacon generation already proven;
- campaign persistence already proven;
- canonical 1.4 support independently validated;
- V7 substitution save/reload passed;
- exact V8 G6/G7 now pass with 1.4 in the profile.

Graphical/client-visible acceptance remains a LOCAL_GATE where required; it is not a reason to revert the server profile to 1.0.

### Astrobiology — MAIN ecosystem role, natural G3 proof in progress

The package remains valuable as the non-hostile ecosystem layer and coexists with the current exact V8 profile.

Current authored structure includes seven species. The master additive EventSet is already `campaign=true` upstream. Its child milestones are distance/time alternatives: **0.15 / 120 s**, **0.40 / 300 s**, **0.60 / 480 s**, **0.80 / 720 s**.

The six-seed matrix run 48151231475 is a clean negative sample (6/6 clean, 0/6 target hits), but it did not observe the engine's pathfinder-derived `distanceTraveled`; straight-line submarine interpolation cannot be assumed to equal route progress. It therefore does not prove an Astrobiology defect.

Current decisive gate is the observation-only EventManager runtime probe documented in `ASTROBIOLOGY_NATURAL_G3_DIAGNOSIS_2026-12-09.md`. It observes real pending/active EventSets, internal distance, round time, cooldown and intensity without issuing event/spawn commands.

Until a naturally authored species is observed, do not fabricate a G3 PASS from profile G6/G7.

### Barotraumatic

Retain as the broad encounter-pressure baseline. Existing world/hostile profile evidence establishes runtime and persistence compatibility. Candidate-specific semantic pressure evidence remains distinct from merely loading the package; no new test is required solely because V8 changed support/order bytes.

## OPTIONAL

### Movable and Sellable Wrecks — 2772926011
**OPTIONAL_SALVAGE**, not a New Wrecks dependency.

Keep separate until towing/movement/sale/multiplayer/client lifecycle is proven on current game. MAIN V8 intentionally does not contain it.

### AVP Aliens / Predators
Hostile-route OPTIONAL layers. Their exact representative G4, G5 and G7 evidence is owned by hostile ecology; they are not silently pulled into World MAIN.

### High Difficulty Hunting
Hostile-route OPTIONAL. Exact authored G4 and G7 are already available; no reason to convert the world baseline into a constant high-pressure profile.

### Beacons Extended — 2389600483
OPTIONAL richer beacon variety. ADV Beacon remains the current stable MAIN beacon layer.

## EXPERIMENTAL_HIGH_VALUE

### Anomalous Artefacts — 3169653196
Keep experimental/high-value:
- current package loads;
- representative authored psimoss MonsterMission G4 is exact-pass;
- G5 and G7 candidate lifecycle evidence exists;
- exact final G6/G8 composition remains separate;
- legacy manifest/client/sub-text concerns remain reasons not to silently fold it into MAIN.

### Artifacts and Ruins Enhanced — 3218219821
HOLD/experimental despite G3/G5/G7 evidence. Public incompatibility/fix warning and final exact-composition work remain.

### More Content for Europa — 3696204435
EXPERIMENTAL. Natural G3, G5 and G7 are available; structured subtext/client surfaces and final exact composition remain open.

## Isolated / alternate

- DynamicEuropa: fresh disposable/alternate campaigns only while current DLC/version risks remain.
- Europa Ember: major alternate ecosystem; explicit EA/T.S.M compatibility required.
- XCOM:TFTA: hostile-route isolated campaign, not an additive MAIN world layer.
- broad wreck-density labs remain experiments.

## Promotion discipline

1. Reuse exact V8 G6/G7 for members whose relevant relationship is unchanged.
2. Candidate-specific G3/G4 is still required when natural generation or behavior is the value being claimed.
3. Do not turn probability misses into compatibility failures.
4. Do not promote OPTIONAL/EXPERIMENTAL roots merely because they survive startup.
5. Final G8 is the frozen **cross-route** composition, not a rename of World MAIN V8.
