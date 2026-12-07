# World / Missions / Exploration tiers V4

Target: Barotrauma 1.15.34.1.

This supersedes V3 where current runtime evidence changes the New Wrecks tier.

## MAIN

- T.S.M MISSIONS — 2852411866
- Astrobiology — 3745737955
- Barotraumatic — 2518816103
- ADV Beacon Stations — 2544952900
- vanilla ruins/artifacts temporarily, while Artifacts and Ruins Enhanced is DLC-fix-pending

Strict stable profile:
- `profiles/QYZ_WORLD_MAIN_V3.xml`

## MAIN_TRIAL

### New Wrecks + Movable and Sellable Wrecks + current Workshop LuaCs

IDs:
- New Wrecks — 2184257427
- Movable and Sellable Wrecks — 2772926011
- LuaCsForBarotrauma — 2559634234

Runtime status:
- current Dedicated Server 1.15.34.1: PASS
- current Workshop LuaCs plugin 1.0.122 / gameversion 1.15.34.1: PASS
- LuaCs server plugin loaded and entered running state: PASS
- M&S assembly compilation: PASS
- `movablewrecks.lua`, `sellablewrecks.lua`, `unlockedwrecks.lua`: executed
- New Wrecks + M&S content loading: PASS
- server startup: PASS
- severe startup/content errors: 0

This is materially stronger than a static candidate and is promoted to **MAIN_TRIAL**.

Trial profile:
- `profiles/QYZ_WORLD_MAIN_TRIAL_V4.xml`

Remaining gate before unconditional MAIN:
- actual disposable-campaign generation;
- wreck/Thalamus gameplay;
- move/recovery/sale;
- level transition;
- save/reload.

## OPTIONAL

- [BOS] Wrecks — preferred second additive wreck family
- Ssparky's Reduxed Wreck Collection — secondary
- Astra's Wrecks / SOFA'S WRECKS — variety-lab candidates
- Beacons Extended — older additive beacon option
- Facehurt / SIN / Beacon Variety — density-lab candidates
- Wreck Locator / Display Ruin Map — QOL handoff

## EXPERIMENTAL

- Artifacts and Ruins Enhanced — DLC_FIX_PENDING
- DynamicEuropa — DLC_BLOCKED / fresh disposable campaign only
- More Content for Europa — Home & Harbor fixes pending
- Europa Ember — EXPERIMENTAL_MAJOR_ALTERNATE; 9 unique true override conflicts against EA/T.S.M
- Frith's Biomes — levelgen/DE overlap
- Derelicts — explicit `thalamusbrain1` collision with New Wrecks
- Even More Wrecks — runtime/performance history still requires isolation
- BT-EW-T.S.M EventSet ALPHA — broad high-intensity override route
- DE T.S.M abandoned-site support variants — support-only while DE remains DLC-blocked

## HOLD / SUPERSEDED

Unchanged from V3: old AOCS family, Artifacts extended/revival, legacy beacon/wreck roots, Simplified Wrecks, Shipwrecks Extended, Into The Abyss, More Level Content, MoreMissionsMod, obsolete EA-DE Fix, RAID Outposts and stale/broken DE extensions.

## Runtime architecture rule

For the current Companion/Home & Harbor era, LuaCs is a Workshop code plugin. Do not overwrite the current server with legacy LuaCs DedicatedServer binaries. See:
- `CURRENT_RUNTIME_ARCHITECTURE_V2.md`
- `RUNTIME_VALIDATION_V2.md`
