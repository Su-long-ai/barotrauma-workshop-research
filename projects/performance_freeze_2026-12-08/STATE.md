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

- **Enhanced Loading 2.2 — SERVER LIFECYCLE + FIXED-SEED GENERATION SEMANTICS CLEAR / CLIENT EFFICACY OPEN**
  - exact package compiles/loads;
  - T02 and T04 repeated two-round lifecycle pass;
  - GenerationOptimizer / MemoryManager / ParallelLoader activate;
  - fixed-seed A-B-B-A against current FULL passes: 4/4 valid, CONTROL repeatable on stable generation invariants, ENHANCED repeatable, CONTROL == ENHANCED, differences={};
  - live post-RoundStarted Item/MapEntity counts remain observational only because the CONTROL arm itself varies there;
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

Remaining Enhanced work is client-side:
- actual load-time benefit;
- repeated client transition/task cleanup;
- interaction with final client profile.

## Adaptive Europa performance evidence

**Do not use the old numeric ratios for decisions.**

The earlier 60-Crawler/120-second COMBAT vs Adaptive result is invalidated:
- raw per-second CPU collapses toward idle during the nominal measurement window;
- the old harness did not prove the pressure round stayed alive;
- main submarine was not protected.

Corrected A/B/C workflow:
- COMBAT;
- ADAPTIVE;
- ADAPTIVE + Rebound;
- real PTY;
- main-sub godmode;
- fixed level seed `qyz-adaptive-rebound-v2`;
- 60 Crawlers;
- 45-second measurement window (bounded before the no-player server's ~60-70s automatic EndRound);
- two repetitions per arm;
- symmetric ordering;
- continuous Round-ended watchdog;
- periodic Level-loaded watchdog;
- raw per-second samples.

The first corrected 120-second attempt is also invalidated: all six arms auto-ended around 59-68 samples, and that script had not fixed the level seed. Its pre-end samples are useful only for harness design, not promotion decisions.

Accept no result unless workload liveness gates pass and the raw series shows no unexplained pressure collapse.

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
- FULL: 22;
- COMBAT: 19;
- FLEET: 24.

All four contain the required Rebound Guard + Enhanced Loading + Shadow Culling baseline, with no forbidden alternative/experimental/diagnostic performance stack and no unapproved scoped performance candidate.

Evidence: `composition_matrix_v1/RESULT.json`.

## Shadow / Rebound client ownership

Current official load order places Shadow Culling before Rebound Guard.

Both touch `LightManager.UpdateObstructVision`, but Rebound checks `PatchSafety.HasForeignPatch` before installing its LOS-array render transpiler. Therefore with the current load order Shadow owns that LOS surface and Rebound intentionally falls back for only that render-allocation subpath.

The real Windows client evidence matches this shape: LOS vertex allocation optimization skipped because another patch owned the method, while the other Rebound client fast paths continued to install.

Disposition: EXPECTED FAIL-CLOSED OWNERSHIP, not a hard conflict. Reopen if load order or either package version changes.

## Remaining highest-value work

1. Finish corrected Adaptive / Adaptive+Rebound pressure benchmark.
2. Run current-FULL 32-client Rebound baseline/optimized efficacy A/B using identical protocol load.
3. Client Shadow Culling frame/render/unload test.
4. Client Enhanced Loading timing and repeated transition test.
5. Human-client Rebound correction/input behavior under latency/jitter.
6. Re-run current FULL gate whenever another route changes final profile membership.
