# Complete-Freeze Reproduction Protocol V1

Goal: turn "the game completely froze" into a classifiable, falsifiable incident without pre-selecting a guilty mod.

## Invariants

- Same Barotrauma build: 1.15.34.1.
- Same save, submarine, campaign location and content profile for an A/B pair.
- Change one performance candidate or one candidate feature group at a time.
- Do not infer causality from a single non-reproduction.
- Do not use an aggressive optimizer and a heavy profiler together for the first reproduction attempt.

## Minimum evidence bundle per run

Record:
- profile ID and enabled Workshop IDs;
- candidate feature toggles;
- save/submarine/mission/location;
- singleplayer / host / dedicated-server role;
- start timestamp;
- round start, level load complete and round end timestamps;
- last normal console/log line;
- whether audio continues;
- whether network peers continue receiving simulation;
- whether UI/window responds;
- whether process CPU remains active;
- exception/stack output if any.

When a freeze occurs, prefer a process hang dump before terminating the game. A hang dump can distinguish:
- main-thread deadlock/wait;
- worker pool wait;
- hot/infinite loop;
- graphics/driver wait;
- GC/runtime pause;
- a thread still advancing while only rendering is stalled.

## Freeze classes

F0 — unknown: only "screen frozen" evidence.

F1 — render-only: simulation/network continues but draw/UI stops.

F2 — main update stall: GameScreen/Character/MapEntity progress stops.

F3 — transition stall: last progress is StartRound, level generation, Load/Unload or EndRound.

F4 — worker/deadlock stall: main thread waits on Task/Parallel/semaphore/monitor work.

F5 — network correction/event storm: simulation continues, but input backlog/rollback/entity-event pressure creates apparent freezing.

F6 — GC/allocation pause: long stop-the-world pause with later recovery and allocation/GC evidence.

F7 — external graphics/OS stall: stacks point outside mod/game hotpaths or process/window stalls without internal progress evidence.

## A/B decision rule

A candidate moves from "risk" to "causal suspect" only when:
1. A reproduces at a useful rate;
2. B differs by exactly one candidate or feature group and does not reproduce at a statistically meaningful rate;
3. A2 re-enables the change and reproduces again, OR a dump/stack directly identifies the candidate path.

For rare hangs, prefer repeated short controlled runs over one very long mixed-profile run.

## Profile order

P00 -> P01 -> P02 -> P03 -> P04 -> P05 establishes the safe baseline.

Then branch by symptom:
- render/F1: Shadow Culling and client draw candidates first;
- transition/F3: Enhanced Loading first;
- network/F5: Rebound Guard vs NoMoreRubberbanding / NG Network Tweaks;
- update/F2 or worker/F4: broad simulation optimizers and ItemOptimizer only after the safe baseline;
- store-only stalls: Store Optimizer;
- heavy mod-item Item.Update stalls: NG Logger diagnostic mode before broad optimizer promotion.

## ItemOptimizer special gate

Before runtime performance testing on 1.15.34.1:
1. capture C# compile/plugin-load result;
2. capture registration log for UpdateAllTakeover;
3. verify whether mapEntityUpdateTick lookup fails and takeover remains unregistered;
4. record all other patches that still register;
5. only then execute I01/I02-style feature A/B.

The package's 1.12.6.2 declaration and exact vanilla API mismatch make this a compatibility investigation first, performance experiment second.

## Prior incident

The earlier complete freeze remains F0 / UNATTRIBUTED. No current candidate is marked causal.
