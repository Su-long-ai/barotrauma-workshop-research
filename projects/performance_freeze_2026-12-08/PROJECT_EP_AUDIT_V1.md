# ProjectEP Source Audit V1

Target comparison:
- official Barotrauma v1.15.34.1: 96009eaeff8668247ee5667aa008f7cd41f6fc3c
- ProjectEP head inspected: c8779cbff7d2a30e08303f23003d1dbe831705f2
- ProjectEP explicitly synced upstream v1.15.34.1 in commit b15a06d633af4b2731c0e197eac713543052f440.

## Architecture

ProjectEP is not a normal Harmony-only content mod. It is a fork of the game code with broad engine modifications.

Compared with the official 1.15.34.1 release, the inspected head is 36 commits ahead and changes 79 files. Performance-relevant changes include:
- a new HullGapUpdateBatch;
- a new process ThreadManager / WorkScope;
- changes to GameScreen, MapEntity, Hull, Gap and Farseer physics;
- server GameMain / GameServer changes;
- plugin/LuaCs compatibility changes;
- client rendering/audio/network changes;
- server performance/management instrumentation.

This makes ProjectEP a runtime/platform alternative, not a low-interference add-on for the safe baseline.

## MapEntity.UpdateAll changes

ProjectEP preserves the broad vanilla order but changes the Hull and Gap phases.

For Hulls:
- it first tries HullGapUpdateBatch.TryUpdateHulls;
- on refusal/fallback it executes the ordinary serial Hull.Update loop.

For Gaps:
- it builds a shuffled index order;
- it first tries HullGapUpdateBatch.TryUpdate;
- on refusal/fallback it resets/updates gaps serially.

Powered.UpdatePower, Item.UpdatePendingConditionUpdates and the Item.Update loop remain serial in the inspected source.

Therefore ProjectEP does NOT use the ItemOptimizer-style mapEntityUpdateTick / MapEntityUpdateInterval / PoweredUpdateInterval scheme.

## Parallel safety strategy

HullGapUpdateBatch is intentionally conservative:
- Hull parallelization requires at least 32 hulls and enough wave samples;
- it caps hull jobs at 8;
- gap parallelization requires at least 1536 gaps, 16 flood sources and enough grouped flood work;
- it partitions connected hull/gap topology to avoid parallel mutation of the same connected water graph;
- it rejects batching when fire/flora or other properties make the hull unsafe;
- it falls back when workload is too small.

ProjectEP additionally checks Harmony patch ownership at dispatch time through ModCompability. It refuses Hull/Gap batching if relevant Hull, Gap, MapEntity, Entity or Submarine methods/properties have any Harmony owners. This is an important compatibility guard.

The WorkScope abstraction tracks tasks/threads, owns a cancellation token, waits for tracked work during shutdown, pumps main-thread tasks while finishing stop, and closes dispatch after work drains.

These mechanisms reduce risk, but they do not turn ProjectEP into a drop-in companion for another simulation rewrite.

## Conflict consequences

### ProjectEP + Rebound Guard

Rebound Guard exact package includes optional parallel physics/constraint work plus numerous Harmony patches. ProjectEP's runtime patch-owner checks may force its own Hull/Gap batches to fall back when those methods are patched, depending on the exact target set.

This combination is therefore an EXPERIMENTAL conflict probe:
- it may be safe by fallback;
- it may also silently lose much of ProjectEP's intended performance benefit;
- it must be judged by actual active-feature logs and measured frame/server timings, not simply by absence of a crash.

### ProjectEP + ItemOptimizer

HIGH conflict / not a default combination.

ItemOptimizer tries to replace MapEntity.UpdateAll itself, while ProjectEP directly changes that method and the Hull/Gap simulation architecture. Even if Harmony technically installs, ItemOptimizer's takeover can bypass ProjectEP's fork-level batching and ordering.

Additionally, the current ItemOptimizer package targets 1.12.6.2 and expects members absent from both official 1.15.34.1 and the inspected ProjectEP MapEntity.

### ProjectEP + PerformanceEnhancement

The PerformanceEnhancement Workshop material describes itself as optimized for pairing with ProjectEP. That makes it the intended add-on route if ProjectEP is selected, but it remains a separate experimental profile because PerformanceEnhancement uses aggressive client-side skipping/culling behavior and needs exact-package verification.

### ProjectEP + Shadow Culling

ProjectEP changes client rendering/light paths while Shadow Culling patches draw/render methods. This is not automatically incompatible, but it is a render-overlap pair and requires a client A/B rather than being included in the generic safe stack.

## Current disposition

ProjectEP is retained as a high-value ALTERNATIVE RUNTIME route, not MAIN.

It deserves its own profile family:
- EP00 ProjectEP alone
- EP01 + intended PerformanceEnhancement companion
- EP02 + Shadow Culling conflict probe
- EP03 + Rebound Guard conflict/fallback probe

Do not mix ProjectEP results into the P00-P05 safe-stack ladder because it replaces the underlying runtime baseline.

No finding here attributes the user's previous complete freeze to ProjectEP or any companion.
