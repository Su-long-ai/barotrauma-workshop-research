# Static Risk Matrix V1

Target: Barotrauma 1.15.34.1. Updated after exact-package cloud sweep run 47876964880.

| Candidate | Exact package / source evidence | Main ownership surface | Risk | Route |
|---|---|---|---|---|
| Shadow Culling 3.2.3 | gameversion 1.15.34.1; no MapEntity.UpdateAll / Item.Update / network hits | client draw/render, built-in plugin lifecycle | LOW-MEDIUM | MAIN |
| Enhanced Loading 2.2 | gameversion 1.15.34.1; source-shipped; no MapEntity.UpdateAll / Item.Update ownership | StartRound/load/unload/generation/file/hash/memory paths | MEDIUM | MAIN, transition-isolated |
| Rebound Guard 0.4.17 | gameversion 1.15.34.1; source-shipped; no MapEntity.UpdateAll / Item.Update takeover | network/entity-event, ClientWriteIngame, physics/parallel, loader lifetime | MEDIUM-HIGH | MAIN, network/transition gate |
| ItemOptimizer 1.0.30 | package declares 1.12.6.2; isolated 1.15.34.1 runtime probe fails C# compilation on MapEntityUpdateInterval, PoweredUpdateInterval and Item.IsLayerHidden | whole MapEntity.UpdateAll, Item.Update, lifecycle, server network, parallel work | INCOMPATIBLE current package | REJECT/HOLD until compatible update |
| NoMoreRubberbanding 0.3.2 | package declares 1.15.33.2; built-in client/server DLLs; 173 network hits; round hooks | custom movement/control/snapshot protocol plus Character/GameScreen patches | HIGH semantic overlap | ALTERNATIVE to Rebound Guard |
| PerformanceEnhancement 0.89.4 | gameversion 1.15.34.1; 4 UpdateAll hits; UpdateScheduler reproduces MapEntity phases; runtime inspects foreign UpdateAll patches | client UpdateAll scheduling/skipping, lifecycle, frame limiting | HIGH | EXPERIMENTAL / ProjectEP companion route |
| ProjectEP OBT/2.0.1 | gameversion 1.15.34.1; fork synced to exact release; 79 files differ from vanilla; fork-level thread manager + Hull/Gap batching | game runtime, Hull/Gap/physics/network/loader | HIGH blast radius but guarded | ALTERNATIVE RUNTIME |
| EntityDisableDistance 1.92.3 | package declares 1.15.33.2; patches Item.Update, StartRound and EndRound | distance-based simulation suppression and lifecycle state | HIGH semantic risk | EXPERIMENTAL |
| IO Storage 2.1.2 | gameversion 1.15.34.1; 119 Harmony hits; no MapEntity.UpdateAll / Item.Update takeover | virtualized inventory/storage/store/mission/network paths | MEDIUM scoped | SCOPED OPTIONAL |
| Performance Fix 1.0.15 | package declares 1.7.7.0 | legacy | VERY HIGH version risk | REJECT for 1.15 baseline |
| NetworkTweaks 1.3 | package declares 1.5.9.2 | legacy configuration/network route | VERY HIGH version risk | REJECT for 1.15 baseline |
| Deprecated RenderCulling | exact package unavailable from SteamCMD in current sweep | archived predecessor | UNKNOWN | HOLD / replaced by Shadow Culling |
| NG Logger And Optimizations | exact sweep V2 pending | diagnostics + targeted item/event optimizations | pending | DIAGNOSTIC |
| NG Network Tweaks | exact sweep V2 pending | networking | pending | ALTERNATIVE |
| Store Optimizer | exact sweep V2 pending | store/UI/data hotpath | pending | SCOPED OPTIONAL |
| Multithread Optimizer PRO | exact sweep V2 pending; public author note already weakens premise | generic multithread claim | pending/high | HOLD |
| NeurotraumaOptimization | exact sweep V2 pending | Neurotrauma-specific server work | pending | CONDITIONAL |

## Key interpretation

Risk means interaction and silent semantic-divergence risk, not proof that a mod caused a crash or freeze.

### Whole-loop ownership

The exact official v1.15.34.1 MapEntity.UpdateAll performs Hull -> Structure -> shuffled Gap -> Power -> pending conditions -> every Item.Update -> project-specific tail -> Spawner each frame.

ItemOptimizer's current package is not built against that API: its takeover expects mapEntityUpdateTick, MapEntityUpdateInterval and PoweredUpdateInterval, which do not exist in the exact official release source. Its first gate is compile/load/registration compatibility, before any FPS comparison.

PerformanceEnhancement is a different but still invasive case: its current 1.15.34.1 package has an UpdateScheduler that reproduces MapEntity update phases and explicitly checks for foreign MapEntity.UpdateAll patches. That makes stacking it with another UpdateAll scheduler a deliberate conflict experiment, not a normal combination.

### Fork-level runtime

ProjectEP is treated separately from ordinary mods. It changes the runtime itself, including Hull/Gap simulation and threading. Its source has useful compatibility guards: it checks Harmony ownership of relevant Hull/Gap/MapEntity accessors at dispatch time and falls back to serial processing when patched. This reduces unsafe composition risk, but may also erase the intended performance gain when paired with invasive mods.

### Baseline trio

Shadow Culling, Enhanced Loading and Rebound Guard remain the best current MAIN hypothesis because their primary ownership surfaces are substantially separated: render, load/generation, and network/physics respectively. This is still a hypothesis until isolated client/network/transition A/B gates pass.

### Previous freeze

The earlier complete freeze remains F0 / UNATTRIBUTED. Nothing in this matrix upgrades any candidate to causal.
