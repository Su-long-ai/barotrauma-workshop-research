# BetterFabricatorUI historical Windows ClientGate closure — 2026-12-09

Target: Workshop **2811300302 — BetterFabricatorUI**.

This change imports already-existing Windows-client acceptance into the central registry. It does not create a new runtime claim and does not modify the live game, Workshop subscription, collection, or B0 preset.

## Preserved client evidence

The QOL authority branch `agent/qol-ui-campaign-2026-12-08` records:

- `client_acceptance/NEUTRAL_V4_CLIENT_ACCEPTANCE_V1.json` blob `d35689953915b3df81928a15065ec4e1e2f5c73f`;
- Barotrauma **1.15.34.1** Windows client;
- Simplified Chinese;
- full clean **NEUTRAL V4** profile;
- 15/15 Workshop items present;
- new campaign creation and generation PASS;
- playable round and movement PASS;
- autosave PASS;
- full profile restart PASS;
- save list/load and post-reload playability PASS;
- `material_runtime_errors = 0`.

The same authority's `QOL_DECISIONS_V1.csv` blob
`66a0d33140c90637fe9a8141c9a0b559654faee2` identifies BetterFabricatorUI as:

- `Decision=MAIN`;
- `EvidenceLevel=INHERITED_NEUTRAL_CLIENT_PASS+SOURCE_AUDIT`;
- native zh-CN/zh-TW;
- current V4 snapshot;
- Fabricator UI/filter-only client surface.

The already-imported central QOL evidence table
`docs/preplay/qol/QOL_GLOBAL_REGISTRY_IMPORT_2026-12-08.csv`
therefore already says `ClientGate=PASS_PROFILE` for 2811300302.

## Decision

The central registry's older `ClientGate=PENDING` value is stale.

For 2811300302:

- keep G0/G1/G2 and G8 at their existing PASS values;
- keep G6 `NOT_REQUIRED`;
- set `ClientGate=PASS_PROFILE`;
- keep G7 lifecycle `PENDING`;
- keep future Workshop drift monitored.

This does not promote any unrelated QOL root and does not use Dedicated Server success as graphical-client evidence.
