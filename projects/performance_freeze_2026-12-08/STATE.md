# Performance / Freeze Workstream State

Target: Barotrauma 1.15.34.1  
Authoritative branch: `performance/freeze-diagnostics-2026-12-08`

## Current top-level disposition

### MAIN server-side performance candidates

- **Rebound Guard 0.4.17 — SERVER LIFECYCLE + PROTOCOL MULTIPLAYER CLEAR / CLIENT INSTALLATION EVIDENCE STRONG / HUMAN CORRECTION EFFICACY OPEN**
  - exact package compiles/loads;
  - real Windows 1.15.34.1 client report confirms the client correction patch and broad protected client fast-path installation;
  - client report also records the same three Lua/LuaCs-sensitive fail-closed paths plus one line-of-sight render-allocation subpath skipped because another patch owns that surface;
  - 18 fast paths installed;
  - exactly 3 Lua/LuaCs-sensitive paths fail closed;
  - isolated and MAIN-trio feature state match;
  - actual current FULL feature state also matches;
  - isolated and FULL two-round lifecycle pass;
  - current FULL passes protocol-level multiplayer smoke at both 8 and 32 clients: all clients connected and entered the round, 0 disconnects, 0 hard errors, clean EndRound.

- **Enhanced Loading 2.2 + verified exception cleanup hardening — SERVER LIFECYCLE + SEMANTICS + EXCEPTION CLEANUP CLEAR / CLIENT EFFICACY OPEN**
  - exact package compiles/loads;
  - T02 and T04 repeated two-round lifecycle pass;
  - GenerationOptimizer / MemoryManager / ParallelLoader activate;
  - fixed-seed A-B-B-A against current FULL passes: 4/4 valid, CONTROL repeatable on stable generation invariants, ENHANCED repeatable, CONTROL == ENHANCED, differences={};
  - live post-RoundStarted Item/MapEntity counts remain observational only because the CONTROL arm itself varies there;
  - controlled failure injection proves bare 2.2 leaves `GCSettings.LatencyMode=SustainedLowLatency` after a `Level.Generate` exception;
  - local `QYZ Enhanced Loading Exception Cleanup Hardening 1.0.0` restores the exact pre-generation mode in a Harmony finalizer while preserving the original exception;
  - independent hardening proof is valid, server-responsive, and zero-hard-error;
  - real client loading benefit and repeated client transition timing remain open.

- **Shadow Culling 3.2.3 — SERVER-INCLUSION CLEAR / CLIENT RENDER OPEN**
  - current source is render/draw focused;
  - no MapEntity.UpdateAll / Item.Update / EndRound takeover;
  - current server FULL can include it without poisoning the profile;
  - real value/correctness must be measured in the client.

### HOLD / alternatives

- **ItemOptimizer 1.0.30 — CURRENT 1.15.34.1 INCOMPATIBLE**
  - exact package compile fails on missing MapEntityUpdateInterval / PoweredUpdateInterval / Item.IsLayerHidden;
  - never in the safe default stack;
  - not attributed as the prior freeze cause.

- **NoMoreRubberbanding 0.3.2 — ALTERNATIVE**
  - clean isolated load;
  - separate movement/network authority implementation;
  - compare against Rebound, do not stack by default.

- **NG Logger 1.3.5 — DIAGNOSTIC ONLY**
  - default config is not a neutral witness;
  - use optimization-disabled diagnostic profiles only for freeze attribution.

## Machine server gate

`scripts/check_performance_runtime_gate.py`

Current evidence feeding the gate:
- C00 framework clean;
- C01 Rebound clean;
- C02 Enhanced Loading clean;
- C03 ItemOptimizer expected incompatibility observed;
- C04 NoMoreRubberbanding clean;
- C05 NG Logger default clean;
- C06 MAIN trio clean;
- T00–T04 real-PTY two-round lifecycle all pass;
- actual FULL two-round lifecycle passes;
- FULL Rebound installed/fallback feature state matches C06.

The v2 gate additionally fails if FULL loses a Rebound feature or gains a new fallback.

Current machine-gate result:
- policy: performance-runtime-lifecycle-v2;
- passed=true;
- main_server_lifecycle_ready=true;
- full_stack_server_lifecycle_ready=true;
- FULL vs C06 Rebound feature state: 21/21 identical installed/not-installed state lines, no differences.

## Repeated lifecycle evidence

All isolated profiles:
- two StartRound -> EndRound cycles;
- command loop responsive after each transition;
- every EndRound followed by `showseed -> No level loaded.`;
- zero material errors.

Actual current FULL:
- two starts, two ends, two unload confirmations;
- responsive barriers before and after transitions;
- zero material errors;
- `rg` executed after both starts;
- ReboundGuardReports captured.

## Rebound exact feature state

Installed in current FULL: 18 paths, including:
- position queue membership index;
- unique and pending entity-event indexes;
- position interval shortcut;
- container no-op nearby-search guard;
- native constraint preparation parallel path;
- nearby item index;
- collider double-update fix;
- active body index;
- allocation-free voltage;
- upgrade sanity;
- cleanable item index;
- auto item placer classification;
- joint timer skip;
- enum range cache;
- AI target priority fast path;
- property-change list cache;
- ordered parallel velocity solver.

Known fail-closed paths, unchanged C01 -> C06 -> FULL:
1. Lua bridge optimization — unsupported/current competing fingerprint;
2. reference-enumeration lifetime fix — unknown code/competing patch;
3. Lua event fast paths — current LuaCs fingerprint not audited.

No additional fallback is introduced by T.S.M's current GameScreen.Update / GameSession.EndRound overlap.

## Parallel-physics freeze audit

Rebound's two installed parallel physics paths:
- use synchronous `Parallel.For`;
- use `TaskScheduler.Default`;
- do not create fire-and-forget tasks;
- expose no explicit locks/semaphores/wait cycles;
- join every batch before continuing;
- use exact code/closure fingerprint checks;
- fail closed on foreign patches.

A minimal future freeze-isolation settings file exists:
`profiles/ReboundGuardSettings_PARALLEL_PHYSICS_OFF.txt`

It disables only:
- ParallelConstraintPreparation;
- ParallelConstraintSolver;

while preserving other Rebound optimizations.

## Enhanced Loading generation semantics

Server lifecycle and the current fixed-seed generation-semantic gate are clear.

The accepted A-B-B-A run uses seed `qyz-enhanced-semantic-v1` against the current FULL control:
- all 4 runs valid;
- CONTROL stable-generation invariants repeat exactly;
- ENHANCED stable-generation invariants repeat exactly;
- CONTROL and ENHANCED stable-generation invariants are identical;
- semantic differences = {};
- native `Level.EqualityCheckValues`, generation endpoint counts, level-cell topology/hash, stable world counts and submarine hash all agree.

Live Item/MapEntity snapshots after `RoundStarted` are retained as observations but are not semantic gates because the current FULL CONTROL itself creates a variable number of runtime items after the generation endpoint.

Enhanced exception-path status:
- bare 2.2 cleanup gap: REPRODUCED;
- narrow exception-only finalizer hardening: VERIFIED;
- authority: `enhanced_exception_cleanup_v1/RESULT.json` and `enhanced_exception_hardening_v1/RESULT.json`.

Remaining Enhanced work is client-side:
- actual load-time benefit;
- repeated client transition/task cleanup;
- interaction with final client profile including the verified hardening.

## Adaptive Europa performance evidence

Accepted corrected benchmark: 60 Crawlers, fixed seed `qyz-adaptive-rebound-v2`, 45-second active-round windows, two repetitions per arm, symmetric order:
COMBAT -> ADAPTIVE -> ADAPTIVE_REBOUND -> ADAPTIVE_REBOUND -> ADAPTIVE -> COMBAT.

All six runs:
- server started;
- round started;
- retained a loaded level through every watchdog point;
- did not auto-EndRound during the measurement window;
- produced 45 one-second samples;
- had zero hard errors.

Aggregates:
- COMBAT: CPU mean 16.25%, CPU P95 18.99%, RSS mean ~1.653 GB;
- ADAPTIVE: CPU mean 25.96%, CPU P95 29.48%, RSS mean ~1.689 GB;
- ADAPTIVE + Rebound: CPU mean 24.78%, CPU P95 26.98%, RSS mean ~1.657 GB.

Ratios:
- ADAPTIVE vs COMBAT: CPU mean 1.597x, CPU P95 1.553x, RSS mean 1.022x;
- ADAPTIVE+Rebound vs ADAPTIVE: CPU mean 0.955x, CPU P95 0.915x, RSS mean 0.981x, RSS peak 0.976x.

Interpretation:
- Adaptive materially increases simulation workload in this 60-Crawler scene; this is a content/behavior cost, not evidence of a broken performance mod.
- Rebound recovers about 4.5% of Adaptive's mean CPU cost and about 8.5% of its CPU P95, plus a small memory reduction.
- Rebound does not erase the full Adaptive-vs-COMBAT cost.
- If Adaptive is selected for gameplay value, retain Rebound; do not present Adaptive as performance-neutral.

Evidence authority: `adaptive_rebound_perf_v1/RESULT.json`.

The old 120-second numbers remain invalid and must not be used.

## Prior complete freeze

Status: **F0 / UNATTRIBUTED**.

No mod is labeled causal.

Causal promotion still requires:
- A/B/A reproduction, or
- captured main/worker stacks / last-progress marker tied to a code path.

Risk overlap, Workshop comments, a compile failure, or a slow benchmark are not freeze causality.

## Rebound protocol multiplayer evidence

Current FULL + Rebound Guard passes a real-protocol dedicated-server smoke using the upstream Lidgren fake-client implementation rebuilt against current 1.15.34.1:
- 8 clients: 8 connected, 8 in-game, 0 disconnects, 0 hard errors, clean round end;
- 32 clients: 32 connected, 32 in-game, 0 disconnects, 0 hard errors, clean round end;
- the 32-client arm processed over 139,000 acknowledged entity events during the observed run;
- Rebound retained the same three known Lua/LuaCs fail-closed paths and kept its server network/event optimizations enabled.

Evidence: `rebound_protocol_clients_v1/RESULT.json`.

This clears server-side protocol correctness for the tested FULL profile. It does not replace a real-human client test of local correction feel under latency/jitter.

## Windows client Rebound evidence

Sanitized real-client feature-state evidence is recorded in:
`REBOUND_WINDOWS_CLIENT_EVIDENCE_V1.md`.

This closes the question of whether the current 0.4.17 client can install its protected paths against the real Windows 1.15.34.1 binary. Server-side protocol multiplayer correctness is now separately clear at 8 and 32 clients. Human-client correction feel under latency/jitter, frame-time benefit and final-profile client unload behavior remain open.

## Default profile composition matrix

Machine gate `performance-default-profile-matrix-v1` now passes the current generated official profiles:
- CORE: 15 Workshop packages;
- FULL: 20;
- COMBAT: 17;
- FLEET: 24.

All four contain the required Rebound Guard + Enhanced Loading + Shadow Culling baseline, with no forbidden alternative/experimental/diagnostic performance stack and no unapproved scoped performance candidate.

Evidence: `composition_matrix_v1/RESULT.json`.

## Current public-default sonar disposition

The current generated public defaults no longer depend on Tactical Sonar / its CN patch or Real Sonar Community:
- FULL: 20 Workshop packages;
- COMBAT: 17 Workshop packages;
- Tactical Sonar 3755729681: absent;
- Tactical Sonar CN patch 3816533832: absent;
- Real Sonar Community 3846673823: absent.

Reason: the sonar overhaul items are currently unavailable/incompatible as public Workshop dependencies, and Tactical Sonar also contaminated the first 32-client efficacy A-B with a missing-symbol C# compile failure. Historical sonar profiles remain research/HOLD evidence, not public-default requirements.

The performance trio remains present in CORE/FULL/COMBAT/FLEET, and the refreshed composition matrix passes all four profiles.

## Shadow / Rebound client ownership

Current official load order places Shadow Culling before Rebound Guard.

Both touch `LightManager.UpdateObstructVision`, but Rebound checks `PatchSafety.HasForeignPatch` before installing its LOS-array render transpiler. Therefore with the current load order Shadow owns that LOS surface and Rebound intentionally falls back for only that render-allocation subpath.

The real Windows client evidence matches this shape: LOS vertex allocation optimization skipped because another patch owned the method, while the other Rebound client fast paths continued to install.

Disposition: EXPECTED FAIL-CLOSED OWNERSHIP, not a hard conflict. Reopen if load order or either package version changes.

## Accepted Rebound 32-client efficacy A/B

The sonar-free current FULL now has an accepted symmetric baseline -> optimized -> optimized -> baseline protocol A/B with 32/32 clients in-game in every arm, zero disconnects and zero hard errors.

Optimized vs baseline:
- avg network ms: ~5.96% lower;
- p99 network ms: ~5.56% lower;
- max network ms: ~28.3% lower;
- network ms/s: ~5.96% lower;
- allocation MiB/s: ~3.23% lower;
- avg update ms: ~0.55% lower;
- p99 update ms: ~2.25% lower;
- **max update ms: ~62.8% higher**.

The maximum-update regression appears in both optimized repetitions, so it is retained as a real tail-risk signal rather than dismissed as a malformed arm. It is not freeze causality.

Evidence and interpretation:
- `rebound_protocol_ab_v1/RESULT.json`;
- `REBOUND_PROTOCOL_EFFICACY_V1.md`.

The dedicated 32-client parallel-path isolation is now complete and valid (run 47985126793; `rebound_parallel_isolation_v1/RESULT.json`).

Symmetric order: baseline#1 -> optimized#1 -> parallel_off#1 -> parallel_off#2 -> optimized#2 -> baseline#2.

Aggregates / ratios:
- optimized vs baseline network ms/s: 0.9573x;
- optimized vs baseline allocation MiB/s: 0.9521x;
- optimized vs baseline max update: 0.9794x;
- parallel-off vs optimized avg update: 1.0967x;
- parallel-off vs optimized p99 update: 1.1305x;
- parallel-off vs baseline network ms/s: 0.9993x;
- parallel-off vs optimized max update: 1.0190x.

Interpretation:
- disabling the two parallel physics paths does **not** remove the max-update tail behavior;
- it loses essentially all of Rebound's measured network-time benefit and worsens avg/p99 update versus optimized;
- the earlier accepted A/B's +62.8% max-update observation does not reproduce here and remains a high-variance tail signal, not stable causality;
- keep `ParallelConstraintPreparation` and `ParallelConstraintSolver` enabled by default;
- do not attribute the prior complete freeze to these paths.

## Passive current Windows client snapshot

A read-only snapshot of the user's currently running client is recorded in:
`WINDOWS_CLIENT_PASSIVE_SNAPSHOT_2026-12-08.md`.

Relevant live-config facts:
- Shadow Culling 3.2.3 active;
- Enhanced Loading 2.2 active;
- Rebound Guard absent from this current live config;
- local/probe packages are present, so the session is not treated as canonical FULL;
- no configuration changes, focus changes or restarts were performed while the user was playing.

## Remaining highest-value work

1. Client Shadow Culling frame/render/unload A/B.
2. Client Enhanced Loading timing and repeated transition test.
3. Human-client Rebound correction/input behavior under latency/jitter.
4. Re-run current FULL/composition gates whenever another route changes final profile membership.
5. Keep the previous complete freeze F0 / UNATTRIBUTED unless A/B/A reproduction or captured stack/progress evidence appears.


## Shadow Culling client probe V2 prepared

A lower-overhead client measurement package is now ready in:
`shadow_client_probe_v2/`.

It records per-arm:
- actual Draw frame-time p50/p95/p99/max;
- direct `PerformEntityCulling` elapsed p50/p95/p99/max and call count;
- Draw / Draw:ShadowCulling counters;
- culling enabled state and candidate/survivor counts;
- screen and round state.

Measurement overhead is constrained:
- no worker, task, lock or wait is introduced;
- no periodic sort or file write occurs during the measured arm;
- results flush only on phase transition/snapshot;
- the first frame after a flush/toggle is excluded from the next arm;
- the A/B toggle uses a probe-owned Harmony override of `Plugin.IsCullingAllowed`, calls Shadow's `TryClearAll` when disabling, never writes the persistent `CullingEnabled` BooleanSetting, and restores the override on Dispose.

Exact 1.15.34.1 Release compile passed:
- 0 errors;
- 2 known MSB3277 dependency-reference warnings (System.Collections.Immutable and System.Reflection.Metadata 8/9);
- output SHA-256: `F8512F7788CE35C75D3548437769C7E672CDECD8E0C9183BEB3C0C4F6F4B1364`;
- compile gate: `shadow_client_probe_v2/COMPILE_GATE_V2.json`.

Reference selection was corrected after finding that local `LocalMods/LuaCsForBarotrauma/Publicized` and the `__V10_STAGE__` / `__V11_STAGE__` copies are still Barotrauma 1.13.5.0. The compile now uses the exact game-root Barotrauma 1.15.34.1 assembly plus the current LuaCs Windows client interface. Details: `WINDOWS_CLIENT_REFERENCE_AUDIT_V1.md`.

The probe is still isolated research code: **not installed, not loaded, and no Shadow A/B was run**. Next runtime gate is a clean canonical client profile and a user-approved measurement window; no live config was changed.


## Enhanced Loading client lifecycle probe V2 prepared

A higher-resolution diagnostic package is now ready:
`client_lifecycle_probe_v2/`.

Per-arm evidence includes:
- Draw and Update frame-time p50/p95/p99/max;
- Level.Generate duration, allocation delta, pre/post GC latency mode and exception type;
- GC collection counts, total allocated bytes and managed heap;
- process working set/private bytes/thread count;
- ThreadPool thread/pending-work/available worker and I/O counts;
- total and collectible AssemblyLoadContext counts;
- Enhanced LoadOptimizer / MemoryManager / ParallelLoader state and cache sizes;
- presence of the exception cleanup hardening package;
- loading/generating/client-started/round-running transitions.

Measurement overhead and unload-safety:
- no background worker, task, lock or wait;
- no periodic file writes or periodic sorting;
- data flushes only at phase changes/snapshots;
- first Draw and Update samples after each flush are discarded;
- Mono.Cecil inspection confirms no static Type/Assembly/MethodInfo fields;
- no static reference to the Enhanced Loading assembly is retained; optional state is resolved transiently at measurement boundaries.

Exact 1.15.34.1 Release compile passed:
- 0 errors;
- 2 known MSB3277 dependency-reference warnings (System.Collections.Immutable and System.Reflection.Metadata 8/9);
- output SHA-256: `593EB00209DF983967C335E8B00E53F96EF43E50109074BDF81D59CA4A7E94FC`;
- compile/unload-rooting gate: `client_lifecycle_probe_v2/COMPILE_GATE_V2.json`.

The probe is still isolated research code: **not installed, not loaded, and no client A/B was run**. The next gate is a clean client profile with the V10 auto-campaign contaminator absent, followed by controlled CONTROL/ENHANCED A-B-B-A sessions. No live config or campaign save was changed.


## Shadow Culling exact-source fragmentation result

A reproducible geometry microbenchmark was added under `shadow_geometry_fragmentation_v1/`. It extracts the exact Shadow Culling 3.2.3 geometry source from the verified Workshop archive and calls the real `Segment.ClipFrom`.

For one farthest shadow clipped against N nearer shadows:
- N=1,024 leaves 1,025 fragments;
- the first farthest-shadow iteration performs 524,800 `ClipFrom` calls;
- the observed pattern is linear fragment growth and quadratic calls, `N(N+1)/2`.

The test reproduces the one-unit endpoint extension and uses original near edges of length 2 units (above the source's 1-unit filter). It does not model camera WorldView/AABB admission, complete hull construction, or the remaining outer iterations. Elapsed timings ran on .NET 10.0.15 and are not in-game timings.

The prior speculative wording suggesting superquadratic/exponential fragmentation has been corrected: **no superquadratic growth is established**. The exact operation count is now a concrete stress input for the V2 client probe.
