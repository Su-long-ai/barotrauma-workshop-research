# QOL wave 4 deep audit V1

Evidence:
- live Workshop package audit: **47896121769 — PASS**
- deep current-package/source/decompile audit: **47897268857 — PASS**

All roots below are in the authoritative 1,488 candidate universe.

## 3342076717 — All Jobs See Reports (Lua)

Live package:
- 1.0.0; historical manifest gameversion 1.5.9.2
- three files
- one Lua patch only: `Barotrauma.OrderPrefab.HasSpecifiedJob`
- no hotkey
- no content definition or XML Override
- no user-facing prose

This is structurally much cleaner than old XML root 3169182250, which replaces five report orders and snapshots modded job IDs.

Decision: **OPTIONAL_TEST_NEAR_MAIN**. It becomes the preferred report-visibility candidate. Old 3169182250 stays HOLD and the two must never be co-enabled.

## 3748775860 — QoL - Medical icons

The live Workshop payload is newer than the earlier metadata snapshot:
- **2.1.1 / game 1.15.34.1**
- no content definitions or Overrides
- three C# source files plus modular client Lua/UI/assets
- hooks: `item.created`, `item.removed`, `stop`
- one pause-menu patch after `Barotrauma.GUI.TogglePauseMenu`
- current package ships English/Russian text only

The upstream repository is actively maintained and the mod's own UI is keyed under `medicalicons.ui.*`, making a pure-text Simplified-Chinese support layer plausible. The exact **live 2.1.1** text key set must be captured before generating it.

Semantic overlap:
- changes medical item appearance/icons and its own settings UI;
- does not replace BetterHealthUI's health/affliction UI;
- no XML definition collision was found.

Decision: **OPTIONAL_TEST_CN_SUPPORT_BUILD**. Build exact-key CN support, then isolated client startup/menu/item-created/item-removed/restart test.

## 3721049839 — Fabricator Stock Display

Live package:
- 1.7 / game 1.15.33.2
- client native DLL
- native Simplified Chinese
- zero content definitions/Overrides
- config stored in `fsd_config.json`

Exact Harmony targets:
- `Fabricator.DrawInputOverLay` Prefix
- `GUI.TogglePauseMenu` Postfix

Behavior:
- replaces the fabricator input-overlay rendering path;
- displays owned/required counts;
- scans submarine inventory through a cache updated at most once per second;
- includes items inside portable containers while excluding irrelevant loose/character-held contexts according to its logic;
- unpatches itself and removes pause-menu UI on dispose.

### Critical BetterFabricatorUI interaction

BetterFabricatorUI 1.4.6 also has a **Prefix on `Fabricator.DrawInputOverLay`**. Its prefix conditionally suppresses overlay drawing while the content-package dropdown is open.

Therefore these two are not statically independent. Even though they modify different user-facing features, they share the exact Harmony target and order/skip semantics matter.

Decision: **OPTIONAL_TEST_ALTERNATIVE_TO_BETTERFAB**.
1. Test Fabricator Stock Display with the NEUTRAL V4 stack **replacing** BetterFabricatorUI.
2. Preserve BetterFabricatorUI as current MAIN.
3. Only after both isolated baselines pass, run an explicit BFUI+FSD collision-stress client profile.
4. Do not promote FSD to a second MAIN merely from native-CN/current-version evidence.

## 2920200449 — Storage Icons

Live payload:
- 1.2 / game 1.0.21.0
- no content definitions/Overrides
- hooks `inventoryPutItem`, `roundStart`, `roundEnd`
- patches `Inventory.RemoveItem`, `RangedWeapon.Use`, `Inventory.DrawSlot`
- configuration is console-driven with extensive hard-coded English help/error text

Decision: **HOLD_DEFAULT_CN_OLD_API**. The idea is useful, but the API vintage + DrawSlot patch + English configuration cost lose against newer inventory candidates.

## 2954442228 — Repair Key

Live payload:
- 1.2.2222222 / game 1.0.13.2
- hooks `stop`, `think`, `item.interact`
- configurable repair key and autorepair behavior
- hard-coded English config GUI
- no content Overrides

Current public feedback contains a broken report. The linked numeric target in that comment is not a verified current repair fork.

Decision: **HOLD_BROKEN_OLD_API_CN**.

## 3497161557 — Order to Rest

Live package is XML-only and fully replaces order identifier `restandrecover`, with hard-coded job/target metadata and English/Russian text.

Decision: **HOLD_ORDER_OVERRIDE_CN_SCOPE**. More Orders already owns the command-convenience lane without replacing this vanilla order definition.

## 2754680120 — Richer Merchant

The tiny file count is misleading. Its single `locationtypes.xml` replaces five broad world/economy definitions:
- City
- Outpost
- Military
- Research
- Mine

Decision: **HOLD_GLOBAL_LOCATIONTYPE_OVERRIDE**. This belongs to world/economy ownership, not low-interference trading QOL.

## 3420322034 — Quick Swap Hand~Bag

Live package:
- two files
- one `keyUpdate` hook
- no text/definitions/Overrides
- fires on bare `LeftAlt`
- no in-game rebind

This collides semantically with More Orders' default LeftAlt broadcast modifier and adds another action to the already Alt-heavy ConditionBars/QuickInventory interaction scheme.

Decision: **HOLD_HOTKEY_COLLISION** by default.

## Wave 4 promotion summary

Near-main:
- All Jobs See Reports (Lua)

High-value but gated:
- Medical Icons: exact CN support + client gate
- Fabricator Stock Display: alternative/combo collision gate against BetterFabricatorUI

Hold:
- Storage Icons
- Repair Key
- Order to Rest
- Richer Merchant
- Quick Swap Hand~Bag
