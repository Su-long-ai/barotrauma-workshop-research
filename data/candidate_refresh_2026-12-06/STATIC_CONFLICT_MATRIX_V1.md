# Static Conflict Matrix V1

This is a pre-install conflict audit for the first latest-version baseline. It is intentionally limited to interactions that can materially change the test plan.

## GREEN — evidence supports stacking

| Pair / group | Assessment | Evidence basis |
|---|---|---|
| Barotraumatic + T.S.M MISSIONS | GREEN | T.S.M explicitly says it collaborated with BaroTraumatic on creatures and is compatible with most mods. |
| Barotraumatic + Baroverhaul | GREEN | Baroverhaul explicitly states compatibility with Barotraumatic. |
| Enhanced Armaments + Bullet Collision Fix | GREEN | Bullet Collision Fix explicitly recommends itself for Enhanced Armaments. |
| EK Armory + EK Gunnery + EK Utilities + EK Dockyard Remastered | GREEN | Current EK pages describe the four Remastered modules as a coherent suite and say their relative internal order is generally flexible. |
| EK Utilities + Barotraumatic | GREEN with order constraint | EK author explicitly says EK Utilities Remastered should be above Barotraumatic. |
| Barotraumatic汉化 + Barotraumatic | GREEN with order constraint | Translation author explicitly says to place the translation above Barotraumatic. |
| T.S.M + LuaCsForBarotrauma | GREEN / required | T.S.M requires LuaCs. |
| More Orders + LuaCsForBarotrauma | GREEN / required | More Orders requires Lua/C# support. Current LuaCs integrates C# loading; separate old Cs For Barotrauma item is not needed. |
| Enhanced Loading + LuaCsForBarotrauma | GREEN / required | Enhanced Loading uses Lua/C# support. |
| ConditionBars + LuaCsForBarotrauma | GREEN / required | ConditionBars explicitly requires client-side Lua/C# support. |
| toomanybaro + LuaCsForBarotrauma | GREEN / required | Workshop page declares LuaCs dependency. |
| Bullet Collision Fix + LuaCsForBarotrauma | GREEN / required | Workshop page declares LuaCs dependency. |

## YELLOW — keep, but isolate in phased testing

| Pair / group | Risk | Test |
|---|---|---|
| T.S.M + Enhanced Armaments | Both add large weapon/equipment ecosystems. T.S.M also has its own recoil/firing content. No direct incompatibility found, but content and balance overlap are substantial. | Add T.S.M only after Phase B arsenal is stable. Check reload behavior, vendor/fabricator lists and combat balance. |
| T.S.M + EK Remastered | Large parallel arsenals and fabrication content. | Check duplicate roles, fabricator clutter and ammunition behavior after T.S.M is added. |
| T.S.M + Baroverhaul | Both add missions/items/factions/events. No direct conflict statement found. | Check mission generation, faction/outpost events and save/load after C3. |
| Barotraumatic + Artifacts and Ruins Enhanced | Both materially touch ruin gameplay: BT increases danger/enemy presence while A&RE changes ruin modules/loot/artifact progression. | Add A&RE last; test multiple ruins and save/load. |
| BetterFabricatorUI + toomanybaro | Both touch crafting/fabrication UI, but serve different functions. | Phase A: open/close both UIs repeatedly, search Chinese/pinyin, inspect modded recipes. |
| Shadow Culling + heavy world stack | Rendering-only intent, but it patches draw behavior. | Check item/container visibility at screen edges and in ruins/outposts after world mods are added. |
| More Orders + later Humanlike AI | Both affect crew behavior/order ecosystem, but Humanlike AI is not in baseline. | Test Humanlike only after baseline is stable. |
| Press R to Reload + Enhanced Armaments | EA has its own custom reload mechanics. | Keep Press R out of baseline; add only after EA passes. |
| ItemOptimizer + Shadow Culling + Enhanced Loading | Different performance layers, but combined runtime patching increases debugging difficulty. | Only Shadow Culling + Enhanced Loading in baseline. Add ItemOptimizer later and benchmark. |

## RED / EXCLUDED from normal baseline

| Item / pair | Reason |
|---|---|
| Current integrated Chinese pack via normal Workshop subscription | Its Required-items list contains many unrelated/legacy/obsolete target mods. Normal subscription would pollute the dependency set. Use an exact-downloaded local mirror instead. |
| Old standalone Enhanced Armaments 中文补丁 | Stale and current comments report ammo/loading failures and missing-item errors with newer EA. |
| DynamicEuropa | Author currently says it is not yet compatible with the DLC. |
| More Level Content [Swan Song] | Author says the final version will not survive the DLC. |
| EK Turret Vanilla Rework + EK Remastered suite | Its own page says it is incompatible with other EK mods. |
| Talent Enhancement / LeCrazyy's Talent Rework + Baroverhaul | They replace talent trees already owned by Baroverhaul. |
| Combat Overhaul Legacy + EA/EK main arsenal | Active mod, not obsolete, but it is a full gunplay replacement and would make conflict attribution with EA/EK poor. Keep as alternate weapon profile. |
| Neurotrauma CS in Chinese baseline | Current, but no satisfactory base Simplified Chinese path inside the hard 1,488 universe. |
| Kubek Advanced AI in Chinese baseline | Technically current and strong, but its Simplified Chinese patch is outside the fixed 1,488 universe. |
| Enhanced Autopilot in Chinese baseline | Significant visible English terminal/settings UI with no in-pool Chinese path. |

## Static acceptance logic

The baseline is allowed to advance to the next phase only if:
- no red loader errors;
- no repeatable console exceptions from the newly added layer;
- save/load works;
- normal Chinese-visible text remains understandable;
- the new layer does not break the core behavior established by the previous phase.

A yellow interaction is not a reason to pre-emptively drop a mod. It is a reason to isolate its introduction so a real regression can be attributed.
