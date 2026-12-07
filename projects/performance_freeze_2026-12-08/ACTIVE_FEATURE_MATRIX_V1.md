# Active Feature Matrix V1

Target: Barotrauma 1.15.34.1.

This matrix distinguishes **package loaded** from **optimization path actually installed**. It is based on the current isolated Windows Dedicated Server runtime evidence, not Workshop descriptions.

## Rebound Guard 0.4.17

### Isolated profile C01_REBOUND

Observed:
- package compiled and activated cleanly;
- Rebound Guard reported version 0.4.17, game 1.15.34.1, server role, optimized/default profile;
- simulation monitor enabled;
- full diagnostics disabled;
- GC pacing threshold reported as 0 MiB;
- metrics and diagnostic report paths initialized.

Three guarded paths explicitly declined to install:
1. Lua bridge optimization: unsupported factory or competing patch;
2. reference enumeration lifetime fix: unknown code or competing patch;
3. Lua event fast paths: unaudited current LuaCs code fingerprint.

These are fail-closed decisions, not runtime errors.

### Combined profile C06_MAIN_TRIO_LOAD

The same three guarded Rebound paths declined with the same reasons/fingerprints.

No additional Rebound install failure was observed after adding Enhanced Loading + Shadow Culling.

Direct diagnostic comparison:
- C01 and C06 each expose 23 normalized Rebound diagnostic state lines;
- the two normalized sets are exactly identical: 23/23 common, 0 only-C01, 0 only-C06;
- 18 optimization paths are explicitly reported as installed in both;
- exactly three paths are explicitly reported as not installed in both: Lua bridge optimization, reference-enumeration lifetime fix, and Lua event fast paths.

Interpretation:
- adding Enhanced Loading + Shadow Culling does not shrink Rebound's startup installed-feature set;
- this is stronger than a clean package load because it records the actual ReboundGuardReports state;
- real multiplayer behavior and actual FULL-stack runtime safety still remain separate gates.

### Actual FULL stack evidence

The latest global-compat FULL profile includes Rebound Guard together with T.S.M MISSIONS and the rest of the current composed stack.

Observed:
- Windows FULL compile/startup: PASS;
- Linux PTY FULL round start: PASS;
- Rebound 0.4.17 again reported only the same three known startup fail-closed paths above;
- no additional Rebound fallback message was observed in the available FULL startup/round tail;
- the global Harmony audit nevertheless detects MEDIUM_HIGH shared targets with T.S.M on `GameScreen.Update` (T.S.M Postfix + Rebound Transpiler) and `GameSession.EndRound` (T.S.M Prefix + Rebound lifecycle/transpiler-owned cleanup).

FULL is now **server lifecycle + Rebound feature-state compatible**:
- two FULL StartRound -> EndRound cycles passed;
- Level unloaded after both rounds;
- rg was captured after both starts;
- ReboundGuardReports show 18 installed paths and exactly the same 3 known fail-closed paths as C01/C06;
- installed/fallback state is exactly equal to C06, so T.S.M did not trigger an additional Rebound fallback in this run.

This remains server evidence; client-only and real multiplayer behavior are separate gates.

## Enhanced Loading 2.2

### Isolated C02_ENHANCED_LOADING

Observed clean compile/activation plus:
- GenerationOptimizer hooked;
- Dynamic MemoryManager working;
- ParallelLoader hooked;
- all three components instantiated.

### Combined C06_MAIN_TRIO_LOAD

The same three components were instantiated and logged as hooked/working.

No extra Enhanced Loading startup failure was observed in the combination.

Server lifecycle evidence:
- T02 Enhanced Loading: two StartRound -> EndRound cycles PASS;
- T04 Enhanced Loading + Rebound Guard: two cycles PASS;
- command-loop responsiveness survived every transition;
- showseed confirmed no level remained loaded after every EndRound;
- zero material errors.

Remaining evidence gap:
- client-specific loading/generation timing and efficacy;
- client-side stale worker/task/state detection after repeated transitions.

## Repeated server lifecycle

Real-PTY Barotrauma 1.15.34.1 evidence:
- T00 vanilla PASS;
- T01 LuaCs framework PASS;
- T02 Enhanced Loading PASS;
- T03 Rebound Guard PASS;
- T04 Enhanced Loading + Rebound Guard PASS.

Every profile completed two full StartRound -> EndRound cycles, remained command-responsive after each transition, and reported "No level loaded." after each EndRound. This clears the isolated server round lifecycle for Enhanced Loading and Rebound Guard, but not the actual FULL stack or client rendering/loading behavior.

## Shadow Culling 3.2.3

The current exact package is primarily client render/draw optimization.

Dedicated-server startup can only establish that including the package does not poison the server profile. It cannot establish:
- render correctness;
- culling effectiveness;
- GPU/frame-time benefit;
- client worker disposal.

Therefore Shadow Culling remains MAIN candidate but client-gated.

## ItemOptimizer 1.0.30

The current exact Workshop package does not pass the 1.15.34.1 compile/load gate.

Observed compilation errors include missing:
- MapEntity.MapEntityUpdateInterval;
- MapEntity.PoweredUpdateInterval;
- Item.IsLayerHidden.

No ItemOptimizer performance feature is counted as active on 1.15.34.1. Its profile is compatibility evidence only.

This remains unrelated to causal attribution of the previous complete freeze.

## NoMoreRubberbanding 0.3.2

Isolated C04_NMR loaded cleanly and entered its movement-authority path.

Its package declares 1.15.33.2 and changes movement/network authority, so clean startup is insufficient for promotion. It remains an alternative to Rebound Guard, not a stack-on feature.

## NG Logger 1.3.5

Default-package isolated startup is clean, but its default configuration enables optimization behavior and is therefore not a neutral diagnostic witness.

Only the D00/D01/D02 profiles with optimization toggles explicitly disabled are admissible for freeze attribution work.

## Promotion rule

A performance result must record three states separately:

1. **Package state** — downloaded / compiled / activated.
2. **Feature state** — installed / guarded fallback / disabled / unavailable.
3. **Runtime outcome** — lifecycle, networking, frame/tick or freeze evidence.

A package-level "clean load" alone is never reported as proof that all intended optimizations are active.
