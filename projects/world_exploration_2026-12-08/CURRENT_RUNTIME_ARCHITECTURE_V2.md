# Barotrauma 1.15.34.1 runtime architecture note V2

## Current rule

For Home & Harbor / Companion Update builds, treat LuaCsForBarotrauma as a normal Workshop code-plugin dependency.

**Do not overwrite current DedicatedServer.exe / DedicatedServer.dll with the legacy LuaCs server patch.**

The old manual server-patch model belongs to the pre-Companion fork era. On a 1.15.34.1 server it replaces current assemblies with 1.13.5-era assemblies and fails before mod content can be meaningfully evaluated.

## Valid current cloud-runtime recipe

1. Obtain the current public Windows Barotrauma Dedicated Server depot.
   - preferred cloud path in this lane: DepotDownloader app 1026340 / depot 1026341;
   - SteamCMD server install remains a fallback only because GitHub-hosted Linux and some Windows cold-cache attempts are intermittent.
2. Start vanilla server once and preserve its version banner.
3. Download Workshop item 2559634234 as content.
4. Enable 2559634234 in `config_player.xml` before Lua-dependent mods.
5. Do **not** copy legacy LuaCs release binaries over the server.
6. Enable the target world profile and run startup/content-load smoke.
7. Separate startup/content parse success from campaign-functional success.

## Runtime evidence classification

### Infrastructure failures
No mod judgement:
- SteamCMD `Missing configuration`;
- server installer hangs/timeouts;
- runner/image download failures.

### INVALID_RUNTIME
No mod judgement:
- stale server image (e.g. 1.7.7.0 when target is 1.15.34.1);
- current server overwritten with obsolete LuaCs 1.13.5 assemblies;
- .NET/assembly mismatch caused by the test harness itself.

### STARTUP_PASS
Requires:
- correct 1.15.34.1 server banner;
- current Workshop code-plugin architecture;
- target content packages discovered;
- no fatal/content-package load failure during startup window.

### CAMPAIGN_FUNCTIONAL_PASS
Requires more than STARTUP_PASS:
- fresh campaign creation;
- map generation;
- target wreck/mission/event generation;
- at least one level transition;
- save/reload;
- Lua-dependent target behavior exercised.

For New Wrecks + Movable and Sellable Wrecks, the final functional gate should explicitly exercise wreck recovery/move/sell hooks and verify ordinary/Thalamus wreck behavior.

## Current workflows

- `world_hybrid_plugin_runtime_smoke.yml` — authoritative current startup path; current server via DepotDownloader, Workshop packages via direct pubfile download, no legacy LuaCs patch.
- `world_windows_runtime_smoke.yml` — historical diagnostic only; proved current Windows server availability but used obsolete manual LuaCs patch.
- `world_dockerful_runtime_smoke.yml` — historical diagnostic only; stale 1.7.7.0 image, invalid for compatibility conclusions.
- Linux SteamCMD server-install workflows — historical infrastructure diagnostics only.

Future agents should not resurrect the old patch path.
