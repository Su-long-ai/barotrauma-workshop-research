# INSTALL_TEST_PLAN_V1 — Barotrauma 1.15.34.1 Chinese-first collection

## Preconditions

- Game: Barotrauma 1.15.34.1.
- Target DLC profile: Home & Harbor Expansion owned/enabled separately.
- Steam Workshop mods must be subscribed/installed from Workshop; current vanilla code-mod security requires code mods to be installed from Workshop rather than downloaded ad-hoc from a server.
- Do not install legacy executable-replacement Lua/C# workflows from old guides. Companion Update added vanilla code-mod support; current LuaCs works through the current plugin path.
- Do not add standalone old CsForBarotrauma merely because an old page lists it. Current LuaCs/C# ecosystem has absorbed that old split for the selected current mods.

## Neutral smoke profile

Use `QYZ_LATEST_CN_RICH_CAMPAIGN_V2.xml` in the game's `ModLists` directory.

Target enabled stack is intentionally small:
1. Barotraumatic汉化
2. Enhanced Armaments完全汉化 (provisional text-delta candidate)
3. LuaCsForBarotrauma
4. Rebound Guard
5. Shadow Culling
6. Enhanced Loading
7. BetterFabricatorUI
8. 显示物品属性-可显示详细信息
9. Improved Quick Interactions
10. Barotraumatic
11. Artifacts and Ruins Enhanced
12. Movable and Sellable Wrecks
13. Beacons Extended
14. ADV Beacon Stations
15. Enhanced Armaments
16. T.S.M MISSIONS

## Smoke sequence

### 1. Boot / plugin layer
- Start game with only Vanilla + LuaCs + selected code/performance/QOL mods.
- Confirm no startup exception or repeated console spam.
- Confirm code-mod warning/approval flow is expected and no old executable replacement is requested.
- Open Lua/C# settings for mods that require it; verify the expected modules load exactly once.

### 2. Chinese/UI sanity
- Set language to Simplified Chinese.
- Check BetterFabricatorUI search/filter UI.
- Check item detail panel from 3783463427.
- Check Improved Quick Interactions; confirm interaction UI remains visible with the selected item-details Lua mod.
- Spot-check EA settings/items/ammo/recipes for English leakage.
- If new EA strings are untranslated, compare 3736991687 against fallback 3733675431 rather than adding the stale 2024 patch.

### 3. New-campaign world generation
- Create a fresh campaign with Home & Harbor.
- Verify world generation completes without duplicate prefab/content-package errors.
- Visit at least one normal outpost and one beacon mission.
- Confirm both beacon packs generate without duplicate-name/file errors.
- Check a wreck/ruin route and verify Artifacts and Ruins Enhanced content loads.

### 4. Barotraumatic + T.S.M integration
- Trigger/accept ordinary missions, T.S.M missions and at least one Barotraumatic encounter.
- Watch EventManager/mission console output for identifier collisions or repeated event failures.
- Confirm T.S.M UI/text is Chinese and its missions remain completable.
- Confirm Barotraumatic Chinese patch is loaded above root and no integrated Creature Pack duplication exists.

### 5. Enhanced Armaments
- Spawn/buy/craft representative handgun, long gun, ammo type, armor/protection item and explosive/utility item.
- Reload and fire each representative weapon.
- Confirm ammo containers load correctly and no stale translation patch corrupts item identifiers.
- Check fabrication/deconstruction recipes.

### 6. Performance baseline
- Record FPS/tick stability in an outpost, normal transit and a heavy encounter.
- Toggle only one performance candidate at a time if a regression appears.
- Neutral baseline prefers Rebound Guard + Shadow Culling + Enhanced Loading; do not stack aggressive optimization profiles blindly.

## Profile promotion order after neutral spine passes

1. `MEDICAL_NTCS`: NTCS + 3850130219 Chinese package, initially with EA disabled.
2. `SONAR_REAL`: Real Sonar Community Update only, never original Real Sonar at same time.
3. `SONAR_TACTICAL`: alternative to SONAR_REAL, with 3816533832 CN.
4. `CLIENT_HEALTH_UI`: BetterHealthUI Rework + CN.
5. `CLIENT_3D`: Windows client opt-in + 3850639038 CN.
6. `BAROVERHAUL`: root + CN, compare against neutral campaign.
7. Weapon alternatives: VWO, EK Definitive, EK Remastered, COL — one broad route at a time.
8. `AI_ADVANCED`: Kubek only after current Chinese usability is accepted/solved.
9. Theme packs / custom subs / large job packs.

## Fail-fast rules

- Repeated per-frame Lua/C# errors: disable the newest profile delta first.
- Missing/corrupted weapon ammo or recipes after adding a language patch: remove that language patch before blaming the root.
- Duplicate prefab/identifier errors between world packs: keep the higher-quality/current item and move the other to optional profile; do not discard both.
- A mod that merely has a warning but behaves correctly is not automatically rejected; judge actual stack impact.
- A good optional route is kept in the Steam collection even when it loses the neutral-default slot.

## Current hard boundary

The Windows Local Operator tunnel is offline, so no claim of in-game validation is made yet. All current results are public Workshop research, dependency/language/compatibility analysis, GitHub-side processing and live Steam API validation.
