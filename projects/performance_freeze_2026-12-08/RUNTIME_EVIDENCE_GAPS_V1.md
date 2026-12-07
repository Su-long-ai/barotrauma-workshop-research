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

Needs a real client because the primary value is load/generation behavior.

Required cycle:
1. launch/control;
2. campaign load;
3. level generation;
4. StartRound;
5. play/idle stable interval;
6. EndRound / map or lobby;
7. second generation;
8. second StartRound;
9. content reload/unload if exposed.

Capture elapsed time and last-progress marker for every phase.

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

Needs at least host/server + a client role.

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
