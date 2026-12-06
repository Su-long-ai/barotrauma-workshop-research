# Dependency Closure V2 — latest-version baseline

Target used for this project: Barotrauma 1.15.34.1. The official wiki currently reports 1.15.34.1, matching the locally observed game/changelog state.

## Important Companion Update change

`Cs For Barotrauma` (Workshop 2795927223) is **not** added to the candidate set.

Why:
- It is outside the fixed 1,488-ID dual-board universe.
- The item is now unlisted/deprecated in practice.
- Current `LuaCsForBarotrauma` integrates optional C# mod loading through the Companion Update plugin system.
- The old Steam Required-item relationships on More Orders / Enhanced Loading can therefore be stale metadata.

The active framework remains:
- 2559634234 — LuaCsForBarotrauma

## Hard dependency closure

| Mod | Workshop ID | Effective hard dependency | Status |
|---|---:|---|---|
| LuaCsForBarotrauma | 2559634234 | none | in 1,488 |
| Shadow Culling | 3621263586 | built-in plugin system now; author says LuaCs no longer required after migration | in 1,488 |
| Enhanced Loading | 3623124595 | LuaCsForBarotrauma; old Cs For Barotrauma metadata treated as stale after Companion Update | in 1,488 |
| ConditionBarsForInteractionLabels | 3471496395 | LuaCsForBarotrauma / C# enabled through current LuaCs | in 1,488 |
| BetterFabricatorUI | 2811300302 | none declared | in 1,488 |
| toomanybaro | 3447054878 | LuaCsForBarotrauma | in 1,488 |
| Simple Scannable Plants | 3701257910 | none | in 1,488 |
| More Orders | 3574799606 | LuaCsForBarotrauma / C# through current LuaCs; old Cs For Barotrauma metadata treated as stale | in 1,488 |
| EK Armory Remastered | 2995424153 | none declared | in 1,488 |
| EK Gunnery Remastered | 3000949045 | none declared | in 1,488 |
| EK Utilities Remastered | 3008781099 | none declared | in 1,488 |
| EK Dockyard Remastered | 3012187347 | none declared | in 1,488 |
| Enhanced Armaments | 2764968387 | none declared | in 1,488 |
| Bullet Collision Fix | 3728965716 | LuaCsForBarotrauma | in 1,488 |
| Barotraumatic汉化 | 3073925793 | Barotraumatic | both in 1,488 |
| Barotraumatic | 2518816103 | none declared | in 1,488 |
| T.S.M MISSIONS | 2852411866 | LuaCsForBarotrauma | both in 1,488 |
| Baroverhaul | 3279470465 | none declared | in 1,488 |
| Artifacts and Ruins Enhanced | 3218219821 | none declared | in 1,488 |

## Enhanced Armaments Chinese support

Do **not** use `Enhanced Armaments 中文补丁` (2856700611) as the normal baseline patch:
- it was last updated in 2024;
- current comments report incompatibility with later EA changes, including ammunition/loading failures and missing-item errors;
- it also declares Anomalous Artefacts as a Required item.

Do **not** normally subscribe to the integrated Chinese pack (2861028841) either:
- it is current and explicitly supports Enhanced Armaments;
- however its Steam Required-items list contains many supported target mods, including legacy/obsolete items that are not part of our baseline.

Preferred baseline method:
1. Exact-download Workshop 2861028841 as a source package.
2. Mirror the downloaded package into `LocalMods\QYZ_CNPack_2861028841`.
3. Do not enable/subscribe the Workshop copy through normal dependency resolution.
4. Enable the local mirror at the bottom of the load order.
5. During Phase B, verify EA ammunition, fabricators and all visible strings.
6. If the local mirror itself assumes absent target packages at runtime, trim it to EA-only after inspecting its files.

This is not a new candidate: the source package is itself inside the fixed 1,488 universe.

## Translation package closure

- Barotraumatic汉化 (3073925793) is clean: its only Required item is Barotraumatic.
- EK Remastered current modules include Simplified/Traditional Chinese internally.
- T.S.M includes Simplified Chinese internally.
- Baroverhaul lists Simplified Chinese localization internally.
- Artifacts and Ruins Enhanced credits Simplified/Traditional Chinese localization internally.

## Result

No pool-external Workshop item is required for the baseline.

The only special handling is the current integrated Chinese pack for Enhanced Armaments, which is used as a locally mirrored source package so its broad Workshop Required-items metadata cannot pollute the collection.
