# Runtime Evidence Gaps V1

Target: Barotrauma 1.15.34.1.

This file separates what the source/package audit has established from what still requires an actual game process.

## Already established statically

- Exact official v1.15.34.1 MapEntity.UpdateAll and GameSession lifecycle anchor.
- Exact current Workshop package versions and source/DLL inventories for the main performance pool.
- MAIN candidate trio does not statically own MapEntity.UpdateAll or Item.Update.
- ItemOptimizer current package declares 1.12.6.2 and its takeover references members absent from exact v1.15.34.1.
- Rebound Guard owns significant network/event/physics/lifetime hotpaths but not the global MapEntity/Item loop.
- Enhanced Loading owns load/generation/lifecycle paths.
- Shadow Culling is concentrated in render/draw paths.
- PerformanceEnhancement owns an alternate MapEntity scheduling layer.
- ProjectEP is a fork-level runtime with guarded Hull/Gap parallel batching and serial fallback.
- NG Logger default settings are not observationally neutral.

## RUNTIME-1: ItemOptimizer source compilation / feature registration

Static mismatch predicts a compatibility problem, but source-loaded C# behavior must be observed in the actual LuaCs/compiler environment.

Capture:
- compiler diagnostics;
- assembly/plugin load result;
- ItemOptimizer initialization log;
- UpdateAllTakeover registration/fallback log;
- list of other patches that register even if takeover does not;
- whether a partial load leaves any optimizer state enabled.

Do not convert the static API mismatch into a claim of definite runtime failure without this evidence.

## RUNTIME-2: Enhanced Loading transition safety

Status: **SERVER LIFECYCLE RESOLVED; CLIENT PERFORMANCE/WORKER EVIDENCE OPEN**.

Real Linux PTY evidence on exact Barotrauma 1.15.34.1:
- T02 Enhanced Loading completed two StartRound -> EndRound cycles;
- T04 Enhanced Loading + Rebound Guard completed the same two-cycle sequence;
- every transition preserved command-loop responsiveness;
- every EndRound was followed by showseed -> "No level loaded.";
- zero material errors.

This clears the server-side repeated round/unload lifecycle concern, including the second StartRound.

Still requires a real client because the primary value/risk is client loading and generation behavior:
1. campaign load;
2. mission level generation;
3. load-time/frame-unlock benefit;
4. client EndRound / map transition;
5. second generation and StartRound;
6. stale task/worker/state check after repeated transitions.

## RUNTIME-3: Shadow Culling render correctness and disposal

Needs a real client/GPU.

Capture:
- frame p50/p95/p99 and worst;
- draw-time if exposed;
- visible missing/late shadows or light artifacts;
- camera zoom/pan and large-sub behavior;
- repeated round transition;
- plugin unload/reload if supported.

A dedicated-server pass provides no evidence for its principal benefit.

## RUNTIME-4: Rebound Guard multiplayer/network behavior

Status: **SERVER LOAD + TWO-ROUND LIFECYCLE RESOLVED; REAL MULTIPLAYER OPEN**.

Current exact evidence:
- C01 Rebound and C06 MAIN trio compile/load cleanly;
- direct ReboundGuardReports show 18 fast paths installed and exactly 3 fail-closed paths;
- normalized C01 vs C06 report state is identical (23/23 lines, zero differences);
- T03 Rebound and T04 Enhanced Loading + Rebound both complete two StartRound -> EndRound cycles with zero material errors and full unload after each round.

Still needs at least host/server + a client role.

Capture:
- correction/rollback rate;
- input backlog;
- entity-event queue pressure;
- ClientWriteIngame / GameServer.Update time;
- disconnect/reconnect;
- late join;
- round transition;
- active/fallback status of fingerprint-guarded fast paths.

A clean startup is insufficient.

## RUNTIME-5: complete-freeze hang evidence

If the prior symptom recurs, capture a hang dump before killing the game whenever possible.

Minimum classification evidence:
- whether audio continues;
- whether remote peers advance;
- process CPU/GPU activity;
- main-thread stack;
- worker/task stacks;
- last transition/update marker.

This is the only route that can distinguish a deadlock/wait from a render-only stall, hot loop, GC pause or driver/OS stall with high confidence.

## RUNTIME-6: ProjectEP / PerformanceEnhancement route

Because this route changes the runtime baseline, compare it against official runtime controls separately.

EP00 must establish:
- actual active parallel batching rates;
- serial-fallback frequency caused by Harmony owners;
- server/client tick/frame behavior;
- lifecycle cleanup.

EP01 then measures whether PerformanceEnhancement adds value or only overlaps ProjectEP.

## Runtime promotion rule

A candidate can move from static MAIN/OPTIONAL to runtime-cleared only when the exact profile, toggles, game version and active-patch/fallback state are recorded.

No source-only result is labelled as a runtime pass.


## RUNTIME-1 resolved: ItemOptimizer current package

Status: RESOLVED as incompatible with the current 1.15.34.1 Windows dedicated server compile/load gate.

Observed source compilation errors:
- MapEntity.MapEntityUpdateInterval missing;
- MapEntity.PoweredUpdateInterval missing;
- Item.IsLayerHidden missing.

No further ItemOptimizer performance benchmarking is scheduled for the current package. Successor work is to watch for a source-compatible update/fork, not to force the obsolete takeover to run.

This result remains non-causal with respect to the earlier full freeze.

## RUNTIME-FULL: actual composed stack

Status: OPEN.

The latest global Harmony audit finds actual MAIN/FULL overlap between T.S.M MISSIONS (2852411866) and Rebound Guard (3848036735):
- GameScreen.Update: T.S.M Postfix + Rebound Transpiler;
- GameSession.EndRound: T.S.M Prefix + Rebound lifecycle/transpiler-owned cleanup.

Existing FULL Windows startup and Linux round-start profiles pass, and available logs show only Rebound's same three known startup fail-closed paths. However, Rebound's runtime foreign-patch safety decisions can change only once simulation paths execute.

Required closure:
- capture ReboundGuardReports or PTY rg state after FULL round start;
- compare Installed/Fallback state against C01/C06;
- run repeated FULL StartRound -> EndRound -> second StartRound;
- include all final hostile/world/QOL EndRound owners before declaring collection-wide lifecycle clear.
