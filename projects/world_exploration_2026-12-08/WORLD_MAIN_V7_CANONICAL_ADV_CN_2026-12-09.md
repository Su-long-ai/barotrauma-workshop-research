# World MAIN V7 — canonical ADV Beacon CN 1.4 campaign proof — 2026-12-09

## Candidate identity

- profile: `projects/world_exploration_2026-12-08/profiles/QYZ_WORLD_MAIN_V7.xml`
- SHA-256: `ed6becb1f3945a0547c137b11c1780854c2d1c883fd1c37f0a89382b8ee46c8f`
- relationship: V6 content shape preserved; ADV Beacon CN runtime is upgraded from 1.0 to canonical 1.4.
- Movable and Sellable Wrecks remains absent from MAIN.

## Gates closed

Actions run **48132574933** passed the dedicated Windows current-server campaign gate.

Observed:
- fresh campaign started: true
- real round started: true
- campaign save artifact created
- independent second process reloaded the same campaign: true
- QYZ New Wrecks CN Runtime loaded
- QYZ ADV Beacon CN Runtime **1.4** loaded
- superseded ADV CN Runtime **1.0** absent
- M&S absent
- severe errors: none
- result: PASS

Machine receipt:
`projects/world_exploration_2026-12-08/cloud_world_main_v7_campaign/MAIN_V7_CAMPAIGN_GATE.json`

World profile lint run **48132673181** also passed. Superseded historical experiment profiles remain preserved for provenance but no longer block the current MAIN gate; current MAIN/OPTIONAL profiles retain hard dependency checks.

## Promotion meaning

This closes the V7 substitution risk at the server/campaign layer: canonical ADV CN 1.4 can replace the old 1.0 support in the current world MAIN candidate without changing the rest of the V6 world content shape.

This does **not** claim the whole world route is G8. Remaining shared blockers include:
- mandatory generic G6 A→B→reload B→C station transition;
- exact final cross-route composition after hostile/fleet/military integration;
- client-visible/local graphical acceptance where required.

Existing candidate-specific G3/G4/G5/G7 evidence remains reusable and should not be rerun merely because the support layer moved from 1.0 to 1.4 unless the changed layer can affect that gate.
