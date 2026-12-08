# Enhanced Loading Client Lifecycle Audit V2

Target: Enhanced Loading 2.2 / Barotrauma 1.15.34.1.

Evidence source:
- exact currently installed Windows client package, read-only source inspection;
- live filelist declares modversion 2.2 and gameversion 1.15.34.1;
- fixed-seed server generation equivalence is separately clear.

This document records mechanisms and failure surfaces. It does **not** attribute the user's prior complete freeze.

## 1. LoadOptimizer lifecycle

Current client code keeps explicit originals for:
- fixed timestep;
- vertical sync state;
- inactive sleep time.

Normal turbo entry:
- records the current values;
- sets inactive sleep to zero;
- disables fixed timestep;
- disables graphics-device VSync;
- applies the graphics change.

Normal restoration:
- restores fixed timestep;
- restores graphics-device VSync from the saved state;
- restores inactive sleep time;
- applies the graphics change;
- clears optimization/load-session state.

Dispose:
- calls `RestoreFramerate()` if turbo is active;
- clears load depth/session flags;
- removes mod console commands;
- calls `Harmony.UnpatchSelf()`.

### Bounded stale-depth behavior

Load entry hooks increment `activeLoadDepth`; matching postfixes decrement it.

If a hooked method exits abnormally before the postfix can balance the counter, `CheckLoadingState` contains a 60-second stale-depth reset based on `lastDepthIncrementTime`.

Interpretation:
- no evidence of an unbounded default load-depth latch;
- an exceptional path can keep turbo behavior alive longer than intended, but the current code has a bounded 60-second self-recovery path.

### Benchmark-mode caveat

The optional console benchmark mode can temporarily write 60 FPS / VSync settings during its comparison path.

This is not the default production path and should not be enabled during canonical client efficacy tests.

## 2. MemoryManager lifecycle

During `Level.Generate`:
- Prefix `StartCleanup` stores the prior `GCSettings.LatencyMode`;
- changes it to `SustainedLowLatency`;
- a GameMain/GameServer update postfix periodically triggers optimized Gen0 collections;
- generation Postfix `EndCleanup` restores the original latency mode.

Dispose also calls `EndCleanup()` if memory management is still active, then unpatches itself.

### Static exception-path risk

The current Level.Generate restoration is implemented with a Harmony postfix, not a finalizer.

If `Level.Generate` throws/cancels in a way that prevents the postfix from running:
- `isManagingMemory` can remain true;
- `GCSettings.LatencyMode` can remain `SustainedLowLatency`;
- periodic Gen0 pacemaker collections can continue until a later cleanup/Dispose path runs.

This is a **source-level risk hypothesis**, not a reproduced hang.

Recommended successor test:
1. controlled generation cancellation/exception;
2. verify GC latency mode before generation;
3. verify it after failure;
4. verify pacemaker stops;
5. repeat StartRound without process restart.

If reproduced, the safer hardening is a Harmony finalizer/guaranteed cleanup path rather than removing Enhanced Loading wholesale.

## 3. ParallelLoader is not a free-running worker pool

Despite the name, the inspected 2.2 code does not launch a persistent private task pool.

Observed behavior:
- static module XDocument cache via `ConcurrentDictionary`;
- static module MD5 cache;
- replacement of `StartHashDocTask` for eligible static modules with synchronous hash calculation plus `Task.CompletedTask`;
- synchronous `MapEntity.LoadAll` replacement;
- client project-specific initialization replacement.

Dispose:
- unpatches;
- clears XML/type/hash caches.

Therefore the current evidence does **not** support a theory of an orphaned ParallelLoader worker task causing the earlier complete freeze.

## 4. Cache semantics

The static caches are process-lifetime/plugin-lifetime caches and are cleared on Dispose.

They are keyed by file path and do not appear to track file modification time. That is acceptable for normal immutable Workshop content during a session, but hot-replacing a source module while the same plugin instance remains loaded can leave stale cache entries.

This is a development/hot-reload concern, not a normal campaign risk.

## 5. GenerationOptimizer client state

Client-specific state includes:
- prefab/texture insertion indexes;
- last-known entity count.

Dispose explicitly clears both dictionaries and resets the entity counter after unpatching.

The current fixed-seed A-B-B-A server semantic gate already shows stable generation invariants equal between control and Enhanced Loading. Client-specific render/list-order behavior still requires a real client A/B.

## Current disposition

Enhanced Loading remains in MAIN.

Why:
- exact 1.15.34.1 package;
- server load/lifecycle clear;
- fixed-seed generation invariants clear;
- no persistent private worker-pool leak found;
- explicit Dispose cleanup exists across components.

Still open before calling the client side fully clear:
- actual client load-time efficacy;
- repeated client load/end/load cleanup;
- controlled exceptional-generation cleanup, especially GC latency mode;
- final-profile interaction with Shadow Culling and Rebound Guard.

Prior complete freeze: **F0 / UNATTRIBUTED**.
