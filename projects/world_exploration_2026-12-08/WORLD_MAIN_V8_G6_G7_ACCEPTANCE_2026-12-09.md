# World MAIN V8 — exact G6 + G7 acceptance — 2026-12-09

Authority:
- `docs/governance/SERVER_ACCEPTANCE_GATES.md`
- `projects/world_exploration_2026-12-08/profiles/QYZ_WORLD_MAIN_V8.xml`
- `release/steam-ready-v1/profiles/QYZ_WORLD_MAIN_V8.xml`

## Exact profile identity

- profile file SHA-256: `0cea5e4440cd8180ebf93e88c0a2742316be53fc4ce97fbdf0d0b47f678a6d9d`
- semantic SHA-256: `869941c78eabc394137f8686dd129ebf44e00457783dd898e56a79c1b9a0d2c4`
- entries: 19
- canonical ADV Beacon support: `QYZ ADV Beacon CN Runtime 1.4`
- New Wrecks support: `QYZ New Wrecks CN Runtime 1.0`
- M&S remains outside MAIN.

V8 preserves the V7 content intent while freezing dependency order around LuaCs, performance/QOL roots, Astrobiology, Barotraumatic, New Wrecks, ADV Beacon, EA and T.S.M.

## G6 — PASS_PROFILE

Actions run **48142632141**, job **147748139825** — SUCCESS.

The exact V8 profile completed the production-protocol station-transition contract:
- A current location index: **25**
- selected station B: **64**
- production ManageMap request observed
- production ManageRound request observed
- A→B real travel round started
- campaign save advanced to B
- clean second DedicatedServer process reloaded B at **64**
- reload client obtained a live character
- B→C selection index: **36**
- B→C production ManageRound request observed
- B→C real travel round started
- reload location matched: true
- transition validation errors: **[]**
- overall receipt: **PASS_PROFILE**

Machine evidence was packed as `qyz.g6.acceptance-receipt.v1`; the run artifact is
`world-main-v8-g6-648fc18a44f819d9fb47d36499328cd5dc6ea5ec-1`.

This is real A→B→clean reload at B→depart toward C behavior, not a console-only location edit.

## G7 — PASS_PROFILE

Actions run **48142151125**, job **147746407465** — SUCCESS.

Exact identity:
- checked-out commit: `0d94ba5ccd3f577772721dbbcffc589cbd32d207`
- profile SHA-256: `0cea5e4440cd8180ebf93e88c0a2742316be53fc4ce97fbdf0d0b47f678a6d9d`
- load-plan SHA-256: `4be5edeb4ad4c46d0baa6eae8f52c556624998c54b37fd9980d41502f8c58ce8`
- materialized config SHA-256: `4579a35a1d0a88f151efcd808eabfa060e8f1d1973c8b500ad508ce3918c030a`
- server executable SHA-256: `0c202901fe846118fbf724e886a78119f6d1618ad71528b8ab2d20ff9c3c312b`

Lifecycle:
- fresh campaign + two exact same-save clean-process reloads
- three real campaign rounds
- **85.281 s + 85.281 s + 85.281 s = 255.843 s**
- every round: material errors = **[]**
- every round: actual submarine confirmed
- both reloads: listed save path/SHA matched before continuation

G7 itself intentionally did not synthesize a location transition; the separate exact G6 run above closes that contract on the same profile SHA.

## Promotion meaning

For World MAIN V8, G6 and G7 are now both exact-profile green on the same immutable profile bytes. Do not rerun these gates merely because candidate-local G3/G4 research continues.

Remaining world-route work is candidate semantics and final cross-route composition, especially:
- Astrobiology natural G3 instance proof;
- candidate-local semantics for experimental/HOLD roots when they are considered for promotion;
- final hostile + fleet/military + world G8 composition and client-scoped acceptance where required.

The exact V8 G6/G7 evidence is reusable by every V8 member for compatibility at the profile level, but it does not fabricate candidate-specific behavior evidence that was never observed.
