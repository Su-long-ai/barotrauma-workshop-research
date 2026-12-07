# QOL / UI / campaign-convenience route — live state

Authority baseline: `latest-unrestricted-cn-2026-12-07` @ `22a6604ce6b97f2c7fc4f041d540a08f8030d233`.

Cross-route evidence is read from current integration/compat branches only when newer than the authority baseline. Historical `LOAD_ORDER_V2.csv` and the never-committed `OPTIONAL_QOL_V2.csv` are not fact sources.

## Inherited accepted baseline

- Barotrauma 1.15.34.1, Windows client, Simplified-Chinese-first.
- NEUTRAL V4 is the integration baseline.
- BetterHealthUI V4 is inherited **Windows CLIENT PASS**: 17/17 packages, medical/settings UI, Chinese, save reload and full restart passed, 0 material errors.
- BetterFabricatorUI 2811300302 is MAIN and already participates in accepted NEUTRAL V4.
- Improved Quick Interactions 3702794488 remains HOLD for proven C# compilation pollution.

## Primary lane

- ConditionBars fixed 3847124130: actual current source audited; local 4-key Simplified-Chinese delta built and static-gated; **client/fabricator regression gate remains**.
- Crew Health Display 3715230190: actual DLLs decompiled; HUD/update hooks are bounded but visible UI/status strings are hard-coded English; **CN-blocked + client performance/overlap gate**.
- BetterFabricatorUI: current 1.4.6 source/current payload audited; **MAIN**.

## Wave 2 completed cloud evidence

- 47891958983: 9/9 live Workshop packages downloaded and structurally parsed, PASS.
- 47893027726: source/decompile behavior audit, PASS.
- 47893320621: exact All Jobs/Wreck XML semantics, PASS.
- 47892953490 and 47893194946: QOL profile/exclusion/CN gates, PASS.

Strongest new candidates:
- Remove GUI Window Position Restrictions: **OPTIONAL_TEST_NEAR_MAIN**.
- QuickInventoryKeys: **OPTIONAL_TEST_HOTKEY_COLLISION**, isolate from toomanybaro first.
- More Orders: **OPTIONAL_TEST_COMMAND_LAYER_CN_PENDING**; current 1.2.2 payload no longer carries the historical AI-controller patch files.
- Wreck Locator: **OPTIONAL_TEST_CONTENT**.
- toomanybaro: useful and Chinese, but legacy build and shared Inventory.UpdateSlot target keep it isolated.

Holds/default exclusions:
- Sort Container UI: stale/crash-history HOLD.
- old All Jobs See Reports XML version: full five-order Override HOLD.
- More Informative Descriptions: default HOLD pending exact source/filelist capture; broad patch/background generation + no CN.
- Item Finder: optional only, CN-blocked.
- Crew Health: optional only, hard-coded English DLL.

See `evidence/QOL_WAVE2_DEEP_AUDIT_V1.md`, `QOL_CONFLICT_MATRIX_V1.md`, and `QOL_DECISIONS_V1.csv`.

## Active profiles

- ConditionBars fixed + QYZ CN delta
- Crew Health isolated
- accepted BHUI/Condition/Crew combined stress
- Remove GUI isolated
- QuickInventoryKeys isolated

## Work in flight

- exact current source capture for More Informative Descriptions / More Orders / QuickInventoryKeys;
- wave 3 actual-package audit from the current 145 manifest: Ammo Storage, IO Storage, Better XP Rates, JanitorPlus;
- Windows client acceptance remains required before promoting newly-added client plugins to MAIN.
