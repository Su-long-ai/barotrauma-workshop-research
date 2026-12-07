# Exact Package Findings V1

Target: Barotrauma 1.15.34.1.

Authority order used here:
1. exact official Barotrauma v1.15.34.1 source commit 96009eaeff8668247ee5667aa008f7cd41f6fc3c;
2. exact current Steam Workshop package downloaded by CI;
3. current upstream mod repository when it matches the package;
4. Workshop description/comments only as supporting evidence.

## Exact vanilla anchor

Official release commit:
- FakeFishGames/Barotrauma @ 96009eaeff8668247ee5667aa008f7cd41f6fc3c
- commit message: v1.15.34.1 (DLC release)

In that release, MapEntity.UpdateAll:
1. updates every Hull;
2. updates every Structure;
3. resets and shuffles Gaps, then updates every Gap;
4. calls Powered.UpdatePower(deltaTime);
5. calls Item.UpdatePendingConditionUpdates(deltaTime);
6. calls Item.Update(deltaTime, cam) for every Item;
7. calls UpdateAllProjSpecific(deltaTime);
8. updates the Spawner.

The exact release source contains no symbol named:
- mapEntityUpdateTick
- MapEntityUpdateInterval
- PoweredUpdateInterval

This is a critical compatibility anchor for whole-loop replacements.

GameSession.EndRound in the exact release also performs substantial cleanup before PluginRoundEnded hooks: power-grid cleanup, pending spawn/removal processing, end-round actions/missions/talents/UI, network/server teardown hooks, status-effect cleanup, mode/event manager shutdown, analytics and mission cleanup. Performance mods that keep round-scoped work or caches must prove that no worker or deferred callback survives this transition.

## Barotrauma Performance & Anti-Rubberband / Rebound Guard

Exact Workshop package:
- ID: 3848036735
- package name: Barotrauma Performance & Anti-Rubberband
- modversion: 0.4.17
- gameversion: 1.15.34.1
- source-shipped package, no managed DLL in the package

Static exact-package scan:
- MapEntity.UpdateAll hits: 0
- Item.Update hits: 0
- GameSession.StartRound direct hits: 0
- GameSession.EndRound direct hits: 0
- GameServer.ClientWriteIngame hits: 6
- network-related hits: 69
- parallel/task/thread-related hits: 30
- lifecycle/unload-related hits: 15

Important active surfaces observed in source:
- GameMain.Update / Draw profiling;
- correction and FPS tradeoff patches;
- GameServer.Update timing;
- Character.ServerReadInput backlog monitoring;
- GameServer.ClientWriteIngame network queue / position interval work;
- entity-event and pending-event indexing;
- active-body / collider / item-search / property-list fast paths;
- optional parallel constraint preparation / solver work;
- Lua event/bridge fast paths;
- loading/lifetime patches around assembly / LuaCs disposal.

Safety-positive mechanisms found in several aggressive paths:
- exact IL/site-count checks;
- binary/fingerprint checks;
- foreign-patch detection with fallback;
- CPU/work-size thresholds;
- bounded unload wait in ModWorkScope.

Interpretation:
- Rebound Guard is NOT another MapEntity.UpdateAll takeover.
- Its largest conflict surface is network/event optimization, physics/parallel work and plugin lifetime.
- It remains a MAIN candidate, but only after isolated P04 and transition/network regression gates.

## Enhanced Loading

Exact Workshop package:
- ID: 3623124595
- modversion: 2.2
- gameversion: 1.15.34.1
- source-shipped package, no managed DLL

The package is broader than a simple FPS-unlock script.

LoadOptimizer patches:
- update/console hooks;
- generation methods;
- Load / Unload;
- LoadGame;
- StartRound;
and keeps an optimization expiry window across unload/load transitions.

GenerationOptimizer installs replacements/fast paths around:
- outpost power-up / connected-sub refresh;
- path/tunnel work;
- ruin generation;
- spawning submarines on paths;
- tunnel distance fields;
- item generation and spatial-list helpers.

ParallelLoader patches file/open/hash/load/init project-specific paths.

MemoryManager installs update pacemakers and generation cleanup hooks.

Interpretation:
- exact package has no MapEntity.UpdateAll or Item.Update ownership;
- risk is concentrated in loading/generation/lifecycle state, not steady-state simulation;
- P03 must include repeated StartRound -> EndRound/Unload -> StartRound, not only one initial load.

## Shadow Culling

Exact Workshop package:
- ID: 3621263586
- modversion: 3.2.3
- gameversion: 1.15.34.1
- three platform managed assemblies
- HarmonyX 2.16.0 dependency in current package metadata

Static exact-package scan:
- MapEntity.UpdateAll: 0
- Item.Update: 0
- StartRound / EndRound: 0
- network: 0

Decompiled package uses built-in plugin services / IHarmonyProvider and patches draw/render paths including GameScreen.DrawMap. Current upstream source also bounds culling worker parallelism.

Interpretation:
- currently the most orthogonal of the three baseline candidates;
- MAIN candidate;
- still requires client rendering, dispose/unload and repeated transition testing.

## ItemOptimizer

Exact Workshop package:
- ID: 3706355579
- modversion: 1.0.30
- declared gameversion: 1.12.6.2
- source-shipped package, no managed DLL

This is not merely stale repository metadata: the current Workshop package itself declares 1.12.6.2.

The package contains:
- a complete MapEntity.UpdateAll Prefix takeover;
- Item.Update transpilers;
- StartRound and EndRound lifecycle hooks;
- GameServer.ClientWriteIngame optimization;
- optional parallel work and zone/native runtime;
- diagnostics around Item.Update and server update paths.

Critical exact-version mismatch:
- the ItemOptimizer takeover code expects private field mapEntityUpdateTick and directly references MapEntity.MapEntityUpdateInterval and MapEntity.PoweredUpdateInterval;
- none of those symbols exist in official Barotrauma v1.15.34.1 source.

The takeover Register() code explicitly falls back if mapEntityUpdateTick cannot be found. However, the direct references to MapEntityUpdateInterval / PoweredUpdateInterval are also a compile-time compatibility concern for a source-loaded C# package. Therefore the first 1.15.34.1 gate is compilation/plugin-load success, before any performance A/B.

Disposition:
- HOLD / ISOLATED only for 1.15.34.1.
- Do not include in the safe baseline.
- Do not attribute the user's previous complete freeze to it without a reproduction or runtime evidence.
- If it does load under the user's runtime, record exactly which features registered and whether the takeover logged fallback; do not infer from package intent.

## Current safe-stack hypothesis

Promotion order remains:
P00 vanilla
-> P01 framework
-> P02 Shadow Culling
-> P03 Enhanced Loading
-> P04 Rebound Guard
-> P05 Shadow Culling + Enhanced Loading + Rebound Guard

P05 is a hypothesis, not yet a final safe stack. Each preceding isolated gate must pass first.

## Freeze attribution rule

The previous complete freeze remains UNATTRIBUTED.

The findings above identify mechanisms and incompatibility risks, not causation. A causal label requires repeated A/B reproduction, a captured blocking/exception/thread signature, or runtime progress markers placing the stall in the candidate's code path.


## Runtime compile/load evidence — 2026-12-08

Windows Dedicated Server 1.15.34.1 runtime probe C03_ITEMOPTIMIZER reproduced the static compatibility concern as an actual C# compilation failure.

The server itself started, LuaCs entered C# running state, and ItemOptimizer attempted both its normal and fallback assembly compilation path. The package then failed with three concrete source errors:

- CS0117: MapEntity has no definition for MapEntityUpdateInterval
- CS0117: MapEntity has no definition for PoweredUpdateInterval
- CS1061: Item has no definition for IsLayerHidden

The package emitted: "Package Error: ItemOptimizer: Compilation failed for assembly InternalsAwareAssembly!"

This means the current Workshop ItemOptimizer 1.0.30 is not merely "risky" on 1.15.34.1: its current source package cannot compile cleanly against the current server API in the isolated runtime probe.

Disposition is now:
- REJECT/HOLD for the 1.15.34.1 safe stack;
- no ItemOptimizer performance A/B is meaningful until a source-compatible update/fork exists;
- this still does NOT attribute the user's previous complete freeze to ItemOptimizer, because an isolated compilation failure is a different symptom and the prior freeze has no captured package/profile evidence.
