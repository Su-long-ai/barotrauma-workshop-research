# Runtime validation V2 — current plugin architecture

Target: Barotrauma 1.15.34.1.

Authoritative evidence directory:
`projects/world_exploration_2026-12-08/cloud_hybrid_plugin_runtime/`

## Harness

- Windows current public Dedicated Server downloaded directly through DepotDownloader.
- Server banner: **Barotrauma Dedicated Server 1.15.34.1** (release/dlc, revision `1db88e75e2`).
- LuaCs installed correctly as current Workshop code plugin, not by overwriting server binaries.
- Workshop LuaCs package:
  - id 2559634234
  - modversion 1.0.122
  - gameversion 1.15.34.1
  - filelist contains `PluginInfo`, `UIStyle`, and `Text`.
- Two otherwise identical server trees were started:
  1. MAIN V3 world baseline
  2. MAIN V3 + New Wrecks + Movable and Sellable Wrecks

## MAIN V3 startup

**PASS**

- correct 1.15.34.1 server banner
- `Server started`
- `LuaCsForBarotraumaPluginServer` loaded
- LuaCs entered running state with CSharp enabled and Lua sandbox enabled
- T.S.M assemblies/plugins compiled and activated
- T.S.M Lua scripts executed
- ADV Beacon Stations, Barotraumatic, Astrobiology, T.S.M and LuaCs loaded
- `severe_count=0`

Barotraumatic's explicit overrides of `watchersgaze` and `invertcontrols` are logged as ordinary override behavior, not load errors.

## MAIN V3 + New Wrecks + M&S startup

**PASS / MAIN_TRIAL qualification**

Everything above remains true, plus:

- `Loading content package Movable and Sellable Wrecks`
- `Loading content package New Wrecks For Barotrauma (With sellable wrecks)`
- M&S InternalsAwareAssembly compiled
- an additional plugin instance was instantiated
- Lua scripts actually executed:
  - `movablewrecks.lua`
  - `sellablewrecks.lua`
  - `unlockedwrecks.lua`
- `Server started`
- `severe_count=0`

This closes the startup/content/LuaCs initialization gate.

## Remaining functional gate

Do **not** call this a complete campaign-functional pass yet.

Still test in a disposable campaign:
1. generate at least one New Wrecks wreck;
2. verify ordinary wreck interaction;
3. verify Thalamus wreck behavior remains healthy;
4. exercise M&S wreck unlock / move / recovery / sale behavior;
5. cross one level boundary;
6. save;
7. reload;
8. confirm recovered/sold wreck state and campaign map remain valid.

Until those steps are exercised, tier is **MAIN_TRIAL**, not unconditional MAIN.

## Invalid historical runtime attempts

Earlier runs that used stale server images or legacy LuaCs binary overwrites are infrastructure/harness diagnostics only. They are superseded by this V2 evidence and must not be cited as mod incompatibility.
