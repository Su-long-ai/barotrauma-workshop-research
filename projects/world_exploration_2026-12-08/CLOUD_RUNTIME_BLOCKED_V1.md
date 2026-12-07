# Historical runtime blockers and resolution V2

## Resolution

The world lane now has a valid current startup path.

Authoritative path:
- current Windows Dedicated Server depot;
- Barotrauma **1.15.34.1**;
- LuaCs as current Workshop code plugin **1.0.122 / gameversion 1.15.34.1**;
- no legacy server-binary overwrite.

Valid evidence: run **47884668833** and `cloud_hybrid_plugin_runtime/SUMMARY.json`.

That run starts both MAIN V3 and MAIN V3 + New Wrecks/M&S with `severe_count=0`. M&S Lua scripts execute under the current plugin architecture.

## Why earlier paths failed

### Linux SteamCMD server installation
Runs 47876797969 / 47877189294 / 47879197278 were blocked before mod load by SteamCMD cold-cache/configuration behavior.

### Stale preloaded Docker image
Run 47882140919 used a server image whose actual banner was 1.7.7.0. It is invalid for a 1.15.34.1 compatibility conclusion.

### Legacy LuaCs binary patch
Run 47882993608 proved the current Windows 1.15.34.1 server could start, but the old GitHub LuaCs server patch overwrote it with 1.13.5-era assemblies and produced .NET/assembly mismatch.

This was a harness error, not a New Wrecks failure.

The Companion-era architecture uses the Workshop LuaCs plugin through `PluginInfo`; manual DedicatedServer binary replacement is obsolete.

## Current policy

Do not revive the old Linux SteamCMD installation loop, stale Docker image, or legacy LuaCs binary patch.

For future startup validation, use:
1. DepotDownloader for the current public Windows server depot;
2. current Workshop packages;
3. current Workshop LuaCs plugin as a content package;
4. isolated server trees;
5. explicit version/Lua/plugin/content log capture.

## Remaining limitation

Cloud startup validation does not yet constitute a full campaign-functional test. New Wrecks remains **MAIN_TRIAL** until a disposable campaign demonstrates wreck generation, Thalamus behavior, move/recovery/sale, level transition, save and reload.
