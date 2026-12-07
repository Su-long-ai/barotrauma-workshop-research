# Source Audit V1

Generated from current public source/repository inspection on 2026-12-08. Mechanisms below are not attribution of the user's earlier freeze.

## ItemOptimizer

Public source: yosu-ovo/ItemOptimizer, inspected at commit 892e00ae0b79a52824209d2c86d3c28ba8296e78. IMPORTANT: that repository's filelist.xml declares gameversion 1.12.6.2, so it is historical mechanism evidence, not yet proof of the current 1.15.34.1 Workshop package implementation. The exact Workshop package is audited separately.

The public-repository UpdateAllTakeover implementation:
- registers a Priority.First Harmony Prefix on MapEntity.UpdateAll;
- while enabled, returns false after its own dispatch, skipping vanilla MapEntity.UpdateAll;
- manually reproduces map/power intervals, hull/structure/gap/power updates, pending conditions, item dispatch, LuaCs priority items and tail/spawner updates;
- can use Parallel.Invoke;
- reflects internal/private members including mapEntityUpdateTick, UpdateAllProjSpecific, Hull.UpdateCheats, Item.UpdateNetPosition and Item.ApplyWaterForces;
- catches thrown top-level exceptions and disables takeover, but this cannot detect silent waits/deadlocks or semantically omitted work.

The public repository also transpiles Item.Update and contains round lifecycle handling plus server/network optimization/diagnostics including ClientWriteIngame and server update tracking. Promotion decisions must use the exact current Workshop package, not this older filelist target.

Disposition: strong optimization potential, but isolated profile only.

## Shadow Culling

Source: zhu-rengong/barotrauma-mod-shadowculling, inspected at commit 715e26de30b704e8da3f9e3cdf5b889a98c161c3.

Current implementation:
- uses the built-in plugin/service model and IHarmonyProvider;
- patches rendering/draw behavior including Submarine.DrawBack and game/map drawing paths;
- no source hit found for MapEntity.UpdateAll, Item.Update or GameSession.EndRound;
- culling parallelism is bounded to min(Environment.ProcessorCount, 4).

Disposition: baseline performance candidate with client rendering and unload/thread tests.

## NoMoreRubberbanding

Source: lonelyicer/NoMoreRubberbanding, branch dev/1.15.x, inspected at commit a476e6645a870ea27f8c4dcd6fbc8bbfaacf66d5.

Observed surfaces:
- IHarmonyProvider and IGameNetwork;
- client GameScreen.Update, Character.UpdateNetInput, Character.UpdateAll and Character.UpdateAnimAll patches;
- server GameScreen.Update, Character.Update, Character.UpdateAll and Character.UpdateNetInput patches;
- custom movement messages for control, heartbeat, pose, actor control, snapshot and handshake paths;
- round-start hook; no direct EndRound Harmony target found in the current search.

Disposition: alternative anti-rubberband implementation, not an additive stack above Rebound Guard.

## Rebound Guard / Performance & Anti-Rubberband

Workshop ID 3848036735.

Current Workshop identity is Rebound Guard; historical references use Performance & Anti-Rubberband. Current material advertises 1.15 client/server performance and anti-rubberband behavior.

No authoritative public source repository was located in the first pass. Exact Harmony targets remain unknown, so source-level compatibility with ItemOptimizer is not cleared. Exact Workshop DLL/Lua decompilation is the next gate.

## Enhanced Loading

Workshop ID 3623124595.

Current Workshop material describes temporary frame-rate uncapping during load, reduced repeated level-generation work, and GC/object/loading optimizations. It is client-side and currently advertises LuaCs dependency.

No authoritative public source repository was located in the first pass. Exact package inspection is required.

## Platform implication

The current 1.15 line has built-in code-mod/plugin support and current HarmonyX integration. Old executable-replacement-era LuaCs lifecycle assumptions are insufficient. Every candidate must be classified as built-in plugin, LuaCs script/plugin, or hybrid/support package and tested across unload and repeated round transitions.

## Next source targets

1. Decompile exact Rebound Guard and Enhanced Loading Workshop packages.
2. Compare ItemOptimizer's reconstructed MapEntity.UpdateAll ordering against exact 1.15.34.1 game code.
3. Export all Harmony methods/priorities to a machine-readable conflict table.
4. Build StartRound -> running -> EndRound -> unload -> second StartRound lifecycle graph.
5. Build movement correction / snapshot / entity-event ownership table.
