# NG Logger Diagnostic Profile V1

Exact/current package:
- Workshop 3742831029
- NG Logger And Optimizations 1.3.5
- gameversion 1.15.34.1

Current source was also cross-checked against NewGrafon/Barotrauma-The-Hogs-Local-Mods after its December 2026 1.15 fixes.

## Important: default configuration is not diagnostic-neutral

The package is a combined profiler + optimizer.

Client defaults:
- Fix1 container optimization: ON
- Fix2 nearby-target search optimization: ON
- Fix3 repair-tool throttle: normally level 1, but OFF by default if PerformanceEnhancement is detected
- Fix4 wearable/turret/dead-wearer optimization: ON
- Fix5 trigger-light throttle: OFF
- client automatic log summary: OFF

Server defaults:
- Fix1: ON
- Fix2: ON
- Fix3: OFF
- Fix4: ON
- Fix5: OFF
- server log checks: OFF

The server patches every public GameSession.StartRound overload and reapplies enabled fixes to the loaded world. The client also reapplies fixes after round start and has explicit logic to wait for PerformanceEnhancement activation before reapplying.

Therefore a default install cannot be used as a neutral witness for a previous freeze.

## D00 — metrics-only control

Purpose: establish the observation overhead of the package itself.

Before the measured round:
- client fix1=off
- client fix2=off
- client fix3=0
- client fix4=off
- client fix5=0
- client autolog=off
- server fix1=0
- server fix2=0
- server fix3=0
- server fix4=0
- server fix5=0
- server network/event log check=off
- server auto-push/load snapshots=off
- per-item Item.Update profiler=off

Then compare P00/P01 versus D00 for:
- average GameScreen.Update time;
- p95/p99 and worst tick;
- client frame time;
- allocations if exposed;
- round start/end time.

A D00 overhead regression above the measurement noise floor disqualifies it as a freeze witness for subtle stalls, but it can still be used for coarse hotspots.

## D01 — bounded per-item burst

Purpose: identify which prefab/mod dominates Item.Update without leaving the profiler on during the whole session.

Start from D00 and enable the Item.Update profiler only for a short fixed window after the round has reached steady state.

The package source explicitly states that the per-item profiler patches Item.Update only while enabled. It aggregates by item prefab / owning content package.

Rules:
- never run D01 while evaluating ItemOptimizer or another Item.Update timing/instrumentation mod;
- never use D01 timing to compare raw FPS against D00/P profiles;
- disable profiler before transition/end-round tests;
- save the top offenders, total calls, total Item.Update time and window duration.

## D02 — network/event burst

Start from D00 and enable only the server event/network diagnostics needed for a suspected F5 network storm.

Use it to capture:
- entity-event queue behavior;
- effective server update rate;
- input/network symptoms.

Do not enable the package's optimization fixes during this capture.

## Optimization subfeatures are evaluated separately

The package's optimizations are potentially useful, but they are not part of the diagnostic witness.

Notable mechanisms:
- Fix1 trims spent contained effects and throttles a narrowly classified water-ammo Item.Update case;
- Fix2 maintains a conservative identifier/tag index and skips StatusEffect.AddNearbyTargets only when no matching item can exist;
- Fix3 throttles selected auto RepairTool behavior;
- Fix4 throttles selected wearable/turret work and can skip Item.Update on dead wearers;
- Fix5 throttles trigger-light work.

These deserve separate scoped A/B profiles after the profiler itself is characterized.

## Interaction with PerformanceEnhancement

The package intentionally detects PerformanceEnhancement and changes defaults/reapplication timing around it. This is explicit integration, but it also means the combination is not an independent A/B pair.

For PerformanceEnhancement evaluation:
- first test PE alone;
- then D00 metrics-only;
- only after that test NG optimization subfeatures on top of PE.

## Freeze evidence rule

A freeze observed with default NG Logger settings is evidence for the whole combined profile, not evidence that a separate candidate caused it.

Only D00/D01/D02 with recorded toggles may be used as a diagnostic witness.


## Runtime confirmation of default non-neutrality

The 1.15.34.1 dedicated-server C05 default-load probe confirms the package immediately instantiates optimization plugins and logs active behavior for:
- tactical-gear/turret + dead-wearer optimization;
- auto RepairTool throttling;
- nearby-item search optimization;
- container/contained-effect optimization;
while trigger-light throttling reports OFF by default.

Therefore the D00 rule is mandatory: a default NG Logger install cannot serve as an observationally neutral freeze witness.
