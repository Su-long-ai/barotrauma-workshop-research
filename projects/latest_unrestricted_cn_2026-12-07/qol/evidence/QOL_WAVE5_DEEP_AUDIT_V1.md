# QOL wave 5 alternatives deep audit V1

Evidence:
- live-package alternatives audit: **47897621149 — PASS**
- deep source/decompile/XML audit: **47899041352 — PASS**
- all eleven roots verified inside the authoritative 1,488 candidate universe

## Progression alternatives

### 3725585101 — Level Catchup Crew

Current strongest Chinese-first catch-up candidate:
- 2.0.6 / game 1.15.34.1
- native Simplified Chinese
- requires LuaCs
- no XML Override
- roundStart / roundEnd / missionCompleted / think / stop surfaces
- tunable leader/minimum EXP, new/trusted player percentages and level gaps, bot gap and low-missing-EXP behavior

Decision: **OPTIONAL_TEST_PREFERRED_PROGRESSION_CN**.

This does **not** make Better XP Rates semantically obsolete: Level Catchup Crew is a long-campaign catch-up/balancing system, whereas Better XP Rates is a direct multiplier. For the default Chinese-first campaign profile, however, Level Catchup has the better current-version/localization/maintenance tradeoff. It still needs save, late-join, bot and long-round runtime validation.

### 2652506080 — Better XP Rates

Keep as **OPTIONAL_TEST_CN_BLOCKED** rather than deleting it. Its multiplier semantics are still useful when explicitly wanted, but the hard-coded English settings DLL makes it a worse default.

### 3651612324 — XP Catchup

- 1.2 / game 1.12.7.0
- pure additive XML: afflictions/events/talents
- no code and no Override

Decision: **OPTIONAL_TEST_CONTENT_LEGACY**. Low interference, but lower default value than current/native-CN Level Catchup Crew.

### 3574385658 — Gain XP for doing your job

Broad XML ownership including navterminal/shuttlenavterminal and event/talent content.

Decision: **HOLD_BROAD_OVERRIDE_PROGRESSION**.

### 2778526865 — More XP

Very old C# plus root SkillSettings Override.

Decision: **HOLD_GLOBAL_SKILLSETTINGS_OVERRIDE**.

### 2962582697 — ExtraXP

Technically tiny: one Lua patch on `CharacterInfo.GiveExperience`. But current public feedback reports helm skill gain breakage, multiplayer/save problems and excessive bot XP.

Decision: **HOLD_BROKEN_BALANCE_MP**. A narrow code surface does not outweigh current behavioral risk.

## Inventory alternatives

### 3786457288 — Grid Inventory

- 1.0.1 / game 1.13.5.0
- no XML definitions/Overrides
- roughly 32 reflection/Harmony surfaces across inventory UI

Decision: **HOLD_DEFAULT_MAJOR_INVENTORY_CN**. It is a replacement-scale UI mod, not low-interference QOL.

### 3788673654 — Advanced Personnal Inventory

- 2.1.0 / game 1.13.4.0
- native Simplified Chinese
- additive `apistorage` item, no Override
- 16 broad client/server reflection/Harmony surfaces spanning Item, ItemContainer, CharacterInventory, Character, Inventory, Pickable, CharacterHUD, CharacterHealth, Wearable, Limb, LightComponent and spawn/network paths

Decision: **HOLD_DEFAULT_OPTIONAL_MAJOR_PROFILE**. Retain as a future major-inventory profile, not in default QOL.

### 3406279065 — ItemIO BetterMergeStack

Exact targets include:
- `Fabricator.DrawInputOverLay`
- `ItemContainer.MergeStacks`
- `ItemContainer.CreateGUI`

It becomes a **third** participant on the Fabricator overlay target already shared by BetterFabricatorUI and Fabricator Stock Display.

Decision: **HOLD_DEFAULT_SHARED_FABRICATOR_TARGET**.

## Repair/status alternative

### 3755568522 — Extra Info Repair Markers

Strong Wave5 winner:
- 1.0.0 / game 1.15.34.1
- client-side C#
- native Simplified + Traditional Chinese and other languages
- no content definition or XML Override
- repair marker HUD/draw behavior through GameScreen/GUI/CharacterHUD-related surfaces
- configurable display options and show key
- default show key is LeftAlt

Decision: **OPTIONAL_TEST_NEAR_MAIN**.

The default LeftAlt is not an automatic rejection because the key is configurable. Isolation profile uses its default; before any combined profile with More Orders, rebind Repair Markers away from LeftAlt and test the actual merged key plan.

## Locator/medical alternatives

### 3476781710 — Duffelbag Locator

- native Simplified Chinese
- no code
- full Override of vanilla `duffelbag`

Decision: **OPTIONAL_TEST_CONTENT_OVERRIDE**, lower priority than additive Wreck Locator.

### 3189828754 — Unconscious Healthbars

- one think hook plus `Character.DrawFront` patch
- no user-facing prose
- very old declared game 1.2.8.0
- overlaps the already-strong BetterHealthUI / Crew Health / medical HUD lane

Decision: **HOLD_DEFAULT_LEGACY_HEALTH_OVERLAP**.

## Wave5 global-value outcome

New active test candidates:
1. Extra Info Repair Markers — near-MAIN client/status QOL.
2. Level Catchup Crew — preferred Chinese-first campaign catch-up option.

Retained but lower-priority option:
- XP Catchup — low-interference legacy content approach.

Default holds:
- Gain XP for doing your job
- More XP
- ExtraXP
- Grid Inventory
- Advanced Personnal Inventory
- ItemIO BetterMergeStack
- Unconscious Healthbars

Duffelbag Locator stays optional but behind Wreck Locator because it replaces a common vanilla item definition.
