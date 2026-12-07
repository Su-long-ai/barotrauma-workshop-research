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

Interpretation:
- the current trio does not provide evidence of a new Rebound-vs-Enhanced/Shadow patch suppression at startup;
- this does **not** prove all Rebound features are active or that multiplayer behavior is correct;
- active/fallback state must be retained alongside performance measurements, otherwise a silent fallback could look like a successful optimization profile.

### Actual FULL stack evidence

The latest global-compat FULL profile includes Rebound Guard together with T.S.M MISSIONS and the rest of the current composed stack.

Observed:
- Windows FULL compile/startup: PASS;
- Linux PTY FULL round start: PASS;
- Rebound 0.4.17 again reported only the same three known startup fail-closed paths above;
- no additional Rebound fallback message was observed in the available FULL startup/round tail;
- the global Harmony audit nevertheless detects MEDIUM_HIGH shared targets with T.S.M on `GameScreen.Update` (T.S.M Postfix + Rebound Transpiler) and `GameSession.EndRound` (T.S.M Prefix + Rebound lifecycle/transpiler-owned cleanup).

Therefore FULL is currently **package/runtime-start compatible**, but Rebound feature equivalence with C01/C06 is not yet assumed. Its runtime safety checks may change state only after simulation starts; a direct FULL `rg`/diagnostic report remains the strongest status proof.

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

Remaining evidence gap:
- repeated StartRound -> EndRound/unload -> second StartRound;
- client-specific loading/generation timing;
- stale worker/state detection after repeated transitions.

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
