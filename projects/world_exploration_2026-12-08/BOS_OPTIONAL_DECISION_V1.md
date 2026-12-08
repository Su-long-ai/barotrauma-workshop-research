# [BOS]Wrecks optional decision V1

Target: Barotrauma 1.15.34.1  
Workshop: 2776997644 — [BOS]Wrecks

## Decision

**Tier: OPTIONAL_WRECKS_ORDERED.**

BOS is current-runtime viable and adds real unique wreck variety, but it has two materially different internal-name collisions with MAIN New Wrecks. It is therefore an ordered optional extension, not a default MAIN addition.

## Positive evidence

Run **47983383331** on current Dedicated Server 1.15.34.1:
- 8/8 real rounds reached `Round started.`;
- New Wrecks loaded;
- BOS loaded;
- M&S absent;
- Workshop LuaCs loaded;
- QYZ New Wrecks CN runtime loaded;
- dependency errors: 0;
- severe errors: 0.

Natural BOS-unique generation was observed:
- `Herja_Wrecked`
- `Typhon2_Wrecked`
- `Orca2_Wrecked`

So BOS contributes actual generation value rather than merely loading unused definitions.

## Real overlap with New Wrecks

BOS contains 15 wreck names. 13 are unique against New Wrecks. Two collide:

### Berilia_Wrecked2
New Wrecks:
- raw bytes: 867,847
- semantic SHA-256: `12a6ec7715407d34c40a7ccb73e2a02a979a4ff6c78d446e0e062ff880247817`

BOS:
- raw bytes: 287,339
- semantic SHA-256: `6626fb1e9406c66f438cd570dafcee794a81c75a7533317bcf738e8d4d662352`

### Winterhalter_Wrecked
New Wrecks:
- raw bytes: 921,630
- semantic SHA-256: `2b8ba0485d5c65992bbc76ae29fe72c1f1844fe1a2d102acc4be806fb4c00a6b`

BOS:
- raw bytes: 482,122
- semantic SHA-256: `3bed7ebbee824f0be1855579857d3a75daef23e9b220a7ca586d6a081cb9e93c`

Both raw and normalized semantic hashes differ. These are real same-name alternate wreck definitions, not harmless duplicates.

## Localization

BOS includes a Simplified Chinese text package. Current high-confidence visible-text audit leaves only technical submarine internal names; no material English ItemLabel/description blocker remains for this route.

## Load-order policy

Profile:
- `profiles/QYZ_WORLD_BOS_OPTIONAL_V1.xml`

New Wrecks must remain **above** BOS in the selected profile, so the MAIN wreck route stays authoritative for the two colliding internal names. Do not reorder them casually.

SOFA'S WRECKS remains the preferred first additive wreck extension because it has zero internal-name overlap and adds station/beacon-style wrecks. BOS is the next ordinary-wreck variety option when more density is desired.

## Evidence

- `cloud_bos_optional/BOS_NW_IDENTITY_V1.json`
- `cloud_bos_optional/BOS_RUNTIME.json`
- run 47983383331
