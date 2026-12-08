# Safe Performance Stack V1

Target: Barotrauma 1.15.34.1.

This is the current promotion plan, not a claim that every combination is already runtime-proven.

## MAIN candidate stack

Performance-only subset in the current official generated order:

1. LuaCsForBarotrauma / required C# framework
2. Shadow Culling 3.2.3 (3621263586)
3. Enhanced Loading 2.2 (3623124595)
4. **QYZ Enhanced Loading Exception Cleanup Hardening 1.0.0** (local support; verified exception-only finalizer)
5. Rebound Guard / Barotrauma Performance & Anti-Rubberband 0.4.17 (3848036735)

Why this is the current best default hypothesis:
- Enhanced Loading owns load/generation/memory transitions, not MapEntity.UpdateAll or Item.Update.
- Enhanced 2.2 has a reproduced exception-path GC cleanup gap; the verified local finalizer hardening restores the original GC latency mode only when generation throws and leaves the success path untouched.
- Rebound Guard owns targeted network/entity-event/physics/loader hotpaths, not MapEntity.UpdateAll or Item.Update.
- Shadow Culling owns client draw/render paths and has no network/MapEntity/Item ownership.
- all three exact current packages declare 1.15.34.1.

The order above matches the current generated CORE/FULL/COMBAT/FLEET profiles. It is now part of the tested composition contract.

Important client ownership rule: Shadow Culling patches LightManager.UpdateObstructVision before Rebound. Rebound then detects the foreign owner and deliberately does not install only its LOS vertex-array allocation transpiler. Real Windows client evidence matches this fail-closed ownership; other Rebound client paths continue to install. Reordering either package reopens this edge.

## Public-default content baseline

Current generated public defaults use the no-sonar-overhaul baseline:
- FULL: 20 Workshop packages;
- COMBAT: 17 Workshop packages;
- Tactical Sonar 3755729681 and its CN patch 3816533832 are not default members;
- Real Sonar Community 3846673823 is not used as a replacement.

This change removes an unavailable/unstable external dependency without changing the performance trio. Performance evidence that explicitly used the older sonar-containing FULL is historical; current-FULL promotion gates are being rerun against the 20-package baseline.

## Promotion gates

P02 Shadow Culling:
- no draw/UI stall;
- no stale render worker after unload;
- repeated load -> draw -> end -> reload clean;
- client p95 frame time no worse than control.

P03 Enhanced Loading:
- server compile/load: CLEAR;
- repeated StartRound -> EndRound -> second StartRound: CLEAR;
- fixed-seed current-FULL generation semantics: CLEAR (A-B-B-A, 4/4 valid, stable invariants identical);
- exception-path cleanup defect: REPRODUCED on unmodified 2.2;
- narrow exception-only cleanup hardening: VERIFIED by independent fault injection;
- safe composition therefore includes the local hardening until the same guarantee is fixed upstream;
- still open: real Windows client load-time efficacy and repeated client transition/task cleanup with the hardening present.

P04 Rebound Guard:
- exact patch/fingerprint state: CLEAR on server; strong real-Windows client installation evidence;
- repeated server lifecycle: CLEAR;
- current FULL protocol multiplayer correctness: CLEAR at 8 and 32 clients, 0 disconnects / 0 hard errors;
- current-FULL 32-client baseline/optimized efficacy A/B: RUNNING;
- still open: human-client correction feel under latency/jitter and client frame-time efficacy.

P05 composition:
- CORE/FULL/COMBAT/FLEET default composition matrix: CLEAR;
- FULL repeated server lifecycle: CLEAR;
- FULL Rebound feature-state equality vs isolated/main-trio: CLEAR;
- FULL 8/32-client protocol multiplayer correctness: CLEAR;
- compare active-feature logs with isolated profiles so a "pass" caused by silent fallback is not mistaken for optimization success;
- client draw/loading gates remain the main unfinished composition work.

## OPTIONAL / scoped

### NG Logger 1.3.5
DIAGNOSTIC only in D00/D01/D02 profiles.

Default package settings are not neutral; all optimization fixes are disabled for diagnostic profiles before measurement.

### IO Storage 2.1.2
SCOPED OPTIONAL only when item/storage/entity count is measured as a major bottleneck.

It is current-version compatible but has a broad storage/network/UI Harmony surface. It should be evaluated as an architectural entity-count reduction, not as a generic FPS mod.

## ALTERNATIVES

### NoMoreRubberbanding 0.3.2
Alternative movement/network route. Package still declares 1.15.33.2.

Never default-stack with Rebound Guard. Compare N00 against P04 under the same multiplayer scenario.

### ProjectEP OBT/2.0.1
Alternative runtime route.

ProjectEP changes the game runtime itself and uses conservative Hull/Gap parallel batching with Harmony-owner fallbacks. Test it as EP00 and build its own stack; do not mix its results into the normal P baseline.

### PerformanceEnhancement 0.89.4
Aggressive client scheduler intended for the ProjectEP ecosystem.

It is current-version compatible but owns MapEntity update scheduling/throttling semantics. Keep in EP/experimental profiles, not P MAIN.

## HOLD / reject

- ItemOptimizer 1.0.30 — HOLD: current package declares 1.12.6.2 and expects MapEntity members absent from exact 1.15.34.1.
- EntityDisableDistance 1.92.3 — EXPERIMENTAL/HOLD: 1.15.33.2 and directly alters Item.Update plus round lifecycle.
- NG Network Tweaks 1.2.0 — reject for 1.15 baseline: 1.12.7.0.
- Multithread Optimizer 1.0.5 — reject/hold: downloaded package declares 1.11.5.0 and package metadata identity does not match requested Workshop ID.
- Performance Fix 1.0.15 — reject: 1.7.7.0.
- NetworkTweaks 1.3 — reject: 1.5.9.2.
- deprecated RenderCulling — hold/unavailable; replaced by Shadow Culling.
- Store Optimizer / NeurotraumaOptimization candidate IDs — hold until canonical current Workshop item can be rediscovered; anonymous SteamCMD returned no package.

## Previous freeze

No item above is marked as the cause of the user's previous complete freeze.

That incident stays F0 / UNATTRIBUTED until A->B->A reproduction or a captured hang/stack/progress marker gives causal evidence.


## Runtime load gate V1

Windows Dedicated Server 1.15.34.1 isolated compile/load probe results:

| Profile | Result | Important qualification |
|---|---|---|
| LuaCs framework control | CLEAN | no material/C# compile errors |
| Rebound Guard 0.4.17 | CLEAN LOAD | three guarded Lua/LuaCs fast paths deliberately did not install because their fingerprints/code were unaudited/unsupported |
| Enhanced Loading 2.2 | CLEAN LOAD | GenerationOptimizer, MemoryManager and ParallelLoader all instantiated |
| NoMoreRubberbanding 0.3.2 | CLEAN LOAD | movement authority loaded, protocol 4 |
| NG Logger 1.3.5 default | CLEAN LOAD | package visibly enables optimization behavior by default; not diagnostic-neutral |
| MAIN trio server subset | CLEAN LOAD | Enhanced Loading + Rebound Guard compile/instantiate; Shadow Culling has no server-side performance benefit to clear here |
| ItemOptimizer 1.0.30 | FAIL | actual C# API compile failure on 1.15.34.1 |

Rebound Guard's three non-installed fast paths occur in the isolated Rebound profile with the same fingerprints as in the MAIN-trio profile. Therefore they are not evidence that Enhanced Loading or Shadow Culling caused a new conflict. Rebound Guard is fail-closing those paths against the current LuaCs build by itself.

This gate now has a second server-side lifecycle layer.

Real-PTY repeated lifecycle evidence on Barotrauma 1.15.34.1:
- T00 vanilla: two StartRound -> EndRound cycles PASS;
- T01 LuaCs framework: PASS;
- T02 Enhanced Loading: PASS;
- T03 Rebound Guard: PASS;
- T04 Enhanced Loading + Rebound Guard: PASS;
- after every EndRound, the command loop remained responsive and showseed returned "No level loaded.";
- zero material errors across the five profiles.

Rebound Guard feature-state evidence is also stronger than package activation:
- C01 isolated Rebound and C06 MAIN trio produced the same normalized 23-line Rebound diagnostic state, with zero differences;
- 18 targeted fast paths installed in both profiles;
- exactly three Lua/LuaCs-sensitive paths failed closed in both profiles with the same reasons/fingerprints.

Therefore the server-side promotion state is now:
- Enhanced Loading: compile/load + repeated two-round lifecycle CLEAR;
- Rebound Guard: compile/load + repeated two-round lifecycle CLEAR;
- Enhanced Loading + Rebound Guard: repeated two-round lifecycle CLEAR;
- MAIN trio: server compile/load CLEAR and Rebound startup feature set unchanged by adding Enhanced Loading + Shadow Culling.

Still open:
- Shadow Culling client rendering/frame-time/disposal;
- Enhanced Loading real Windows client load-time efficacy and repeated client worker/task cleanup;
- Rebound Guard 32-client efficacy A/B (server correctness is already clear);
- human-client Rebound correction feel under latency/jitter;
- final client-only rendering/loading composition A/B.

Previous sonar-containing FULL server lifecycle was CLEAR. The current 20-package no-sonar FULL is being revalidated by the same gate:
- exact current FULL profile includes T.S.M + Rebound + the composed stack;
- two StartRound -> EndRound cycles PASS;
- each EndRound unloads the Level;
- command loop stays responsive before/after every transition;
- zero material errors;
- Rebound reports 18 installed paths + the same 3 known fail-closed paths as C01/C06;
- the installed/fallback feature-state set is exactly equal to C06, so T.S.M's shared GameScreen.Update / GameSession.EndRound patches did not force an additional Rebound fallback in this run.


## Current accepted cross-route pressure result

Corrected 60-Crawler fixed-seed COMBAT / ADAPTIVE / ADAPTIVE+Rebound benchmark is valid.

- ADAPTIVE vs COMBAT: CPU mean 1.597x, CPU P95 1.553x, RSS mean 1.022x.
- ADAPTIVE+Rebound vs ADAPTIVE: CPU mean 0.955x, CPU P95 0.915x, RSS mean 0.981x.

Interpretation: Adaptive adds meaningful gameplay workload; Rebound recovers part of that cost but does not erase it. This is a trade-off, not a reason to automatically discard Adaptive.
