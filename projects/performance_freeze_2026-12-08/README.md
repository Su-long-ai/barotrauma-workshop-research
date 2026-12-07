# Barotrauma 1.15.34.1 Performance / Freeze Diagnostics

Dedicated workstream for source-level performance optimization and complete-freeze diagnosis.

## Scope

Baseline candidates:
- Performance & Anti-Rubberband / Rebound Guard
- Enhanced Loading
- Shadow Culling

High-risk / comparison candidates:
- ItemOptimizer
- NoMoreRubberbanding
- PerformanceEnhancement / ProjectEP
- EntityDisableDistance
- diagnostic-only candidates such as NG Logger And Optimizations

Primary audit surfaces:
- Harmony patch ownership and priority
- MapEntity.UpdateAll
- Item.Update
- GameSession.StartRound / EndRound
- loading and campaign transitions
- parallel tasks and shared mutable state
- movement/network synchronization
- LuaCs and built-in C# plugin lifetime / unload behavior

## Evidence rule for the prior complete freeze

The previous full-screen/game freeze is UNATTRIBUTED.

A candidate is not labelled causal unless at least one of these is obtained:
1. deterministic or high-rate A/B reproduction where removing only that candidate removes the freeze;
2. a captured exception/deadlock/thread dump or last-progress marker tied to the candidate's code path;
3. a bounded source-level mechanism plus runtime evidence placing the hang at that mechanism.

Workshop comments, overlap on the same method, or "this mod can crash" are risk evidence, not proof of the user's earlier freeze.

## Evidence classes

- S1 source — current source/package code inspected at the target version.
- S2 package — exact Workshop package/DLL/Lua inspected, including hashes.
- R1 smoke — clean startup / load / round start / round end.
- R2 A/B — isolated paired run with the same save/profile/scenario.
- R3 reproduction — repeatable freeze/stall with watchdog evidence.
- H hypothesis — plausible mechanism only; never reported as causation.

## First-pass decisions

- Shadow Culling: baseline candidate. Current source patches rendering/draw paths and uses bounded client-side parallel work. No evidence found of MapEntity.UpdateAll, Item.Update, or EndRound ownership.
- Enhanced Loading: baseline but transition-isolated. Its advertised scope is loading/GC/frame-uncap behavior; it must be tested on start/load/end transitions separately from steady-state FPS.
- Rebound Guard: provisional baseline. Current package/source must be inventoried before its exact patch graph is trusted.
- ItemOptimizer: isolated only. Its public repository shows a high-priority MapEntity.UpdateAll takeover, Item.Update transpilers, lifecycle/network hooks and parallel work, but that repo's filelist targets gameversion 1.12.6.2. The exact current Workshop package is therefore the authority for 1.15.34.1. Until its package audit and isolated A/B pass, it is never part of the safety baseline.
- NoMoreRubberbanding: alternative anti-rubberband branch, not a stack-on. Its current source patches character/world update and uses a custom movement protocol; compare it against Rebound Guard rather than enabling both by default.

## Test layers

1. Static package audit — exact Workshop content, file list, hashes, decompiled managed DLLs, patch-target inventory.
2. Cloud dedicated-server smoke — startup, round lifecycle where automatable, error/exception capture, watchdog heartbeat.
3. Isolated Windows A/B — same save/submarine/seed, one variable changed.
4. Client rendering/loading A/B — required for Shadow Culling and Enhanced Loading; dedicated-server success cannot validate their main benefit.
5. Multiplayer synchronization A/B — required for anti-rubberband and network-patching candidates.

See STATIC_RISK_MATRIX_V1.md, CONFLICT_GRAPH_V1.md, AB_PROFILES_V1.csv and SOURCE_AUDIT_V1.md.
