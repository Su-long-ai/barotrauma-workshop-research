# Recommended QOL staging dedicated runtime V1

GitHub Actions run **47978560576** validated the full recommended staging composition on Barotrauma **1.15.34.1 Dedicated Server** using current Workshop payloads.

Tested commit: `90f7b4c943ce60faff06700ef439580e416d8f71`

Profile:
- `QYZ_TEST_QOL_STAGING_RECOMMENDED_V1.xml`

The workflow downloaded the full current Workshop dependency closure, materialized all six QYZ local support packages, started a campaign on Dugong and required a real `Round started` signal.

## Result

- server started: **PASS**
- true round start: **PASS**
- compile/package errors: **0**
- start rejections: **0**
- probe error: **none**

The local-support composition loaded in the probe included:
- QYZ Barotraumatic CN Delta 1.0.282
- QYZ BetterHealthUI CN Delta 2.3.0.2
- QYZ ConditionBars Fixed CN Delta 1.1
- QYZ EA CN Delta 1.45
- QYZ Medical Icons CN Delta 2.1.1
- QYZ More Orders CN Delta 1.2.2

Artifact:
- name: `qol-staging-runtime`
- ID: `16130994709`
- SHA-256: `4b530714946f0897ee6068f0afbe25539673927dd09119d025fd5ff3687e1d7d`

## What this closes

The current recommended stack is now proven to coexist through:
- current Workshop acquisition and dependency closure;
- content-package materialization;
- C#/Lua/package load;
- campaign server startup;
- true round start.

## What remains open

This is **not** Windows-client acceptance. The remaining decisive gate is the real client stack:
- BetterHealthUI medical/settings UI and CN persistence;
- ConditionBars interaction labels, planter behavior and fabricator regression;
- Remove GUI window dragging and cleanup;
- QuickInventoryKeys controls;
- All Jobs report visibility;
- Medical Icons CN display;
- More Orders LeftAlt/order UI and CN;
- Press R on representative Enhanced Armaments weapons;
- Simple Scannable Plants scanner visibility and detach cleanup;
- BetterFabricatorUI regression under the full stack;
- save/reload, full restart, longer-round frame/input cross-talk.

Neutral V4 remains unchanged until that client gate passes.
