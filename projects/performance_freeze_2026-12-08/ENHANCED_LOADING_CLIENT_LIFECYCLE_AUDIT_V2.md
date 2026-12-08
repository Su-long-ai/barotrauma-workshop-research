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

### Reproduced exception-path cleanup gap

This is no longer only a source-level hypothesis.

Controlled cloud fault injection on the exact patched public static `Level.Generate` path observed:
- pre-generation GC mode: `Interactive`;
- after Enhanced `StartCleanup`: `SustainedLowLatency`;
- after an injected generation exception reaches a Harmony finalizer: still `SustainedLowLatency`;
- explicit Enhanced `MemoryManager.EndCleanup()`: restored `Interactive`;
- server remained command-responsive and had zero hard package/compiler errors.

Authority: `enhanced_exception_cleanup_v1/RESULT.json`.

Therefore Enhanced Loading 2.2 has a real exception-path cleanup gap: its ordinary Postfix is not a guaranteed cleanup path.

### Narrow hardening — VERIFIED

Local support package:
`enhanced_exception_hardening/`

It adds only a `Level.Generate` finalizer:
- success path: no action;
- exception path: call Enhanced's own public `FastLoadMod.MemoryManager.EndCleanup()`;
- return the original exception unchanged.

Independent non-cleaning fault injection proves the hardening:
- before: `Interactive`;
- Enhanced before throw: `SustainedLowLatency`;
- hardening finalizer before cleanup: `SustainedLowLatency`;
- hardening finalizer after cleanup: `Interactive`;
- observer finalizer also sees `Interactive`;
- server remains responsive;
- zero hard errors;
- `exception_cleanup_hardening_confirmed=true`.

Authority: `enhanced_exception_hardening_v1/RESULT.json`.

This hardening is the preferred response to the defect; removing Enhanced wholesale would discard its validated normal-path loading/generation benefits.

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
- client validation with the exception hardening present;
- final-profile interaction with Shadow Culling and Rebound Guard.

Server-side exceptional-generation cleanup is now CLEAR **with the hardening support package**.

Prior complete freeze: **F0 / UNATTRIBUTED**.


## Client-side successor instrumentation

`client_lifecycle_probe_v2/` is now compiled against the exact 1.15.34.1 Windows game root and LuaCs client interface.

It measures per-arm Draw/Update tail distributions, exact Level.Generate duration/allocations, GC state, process/thread-pool/ALC counts, Enhanced internal state and cache counts. It also observes whether the verified exception hardening package is present and whether the GC latency mode is restored after generation.

Important unload-safety property:
- it does not store Enhanced Loading Type/Assembly/MethodInfo references in static fields;
- Mono.Cecil inspection of the compiled probe confirms its static fields contain no Type/Assembly/MethodInfo;
- no Enhanced Loading assembly reference is present in the probe's assembly references;
- the optional state is resolved transiently at boundaries to avoid the probe itself rooting Enhanced's collectible load context.

Compile evidence: `client_lifecycle_probe_v2/COMPILE_GATE_V2.json`.

Runtime A-B-B-A and repeated client transition tests remain NOT RUN. The diagnostic package has not been installed.
