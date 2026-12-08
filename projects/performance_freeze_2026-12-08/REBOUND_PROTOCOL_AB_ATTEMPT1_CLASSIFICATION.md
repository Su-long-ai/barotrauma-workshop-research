# Rebound 32-Client Protocol A-B Attempt 1 Classification

Run: GitHub Actions 47974072345.

Disposition: **HARNESS / FULL-PROFILE CONTAMINATION — NOT A REBOUND CORRECTNESS FAILURE**.

## What passed

All four arms reached:
- 32/32 protocol clients connected;
- 32/32 clients in game;
- 0 disconnects;
- four completed 10-second Rebound metrics windows.

The first three arms also had zero hard runtime/compile/package errors:
1. baseline #1 — valid;
2. optimized #1 — valid;
3. optimized #2 — valid.

## Why the whole A-B-B-A is invalid

Baseline #2 encountered a Tactical Sonar 2.0 C# compilation failure in Workshop package 3755729681.

Representative missing symbols:
- EnhancedSonarNavigationController;
- EnhancedSonarHarmonyUtil;
- EnhancedSonarTerminalIdentity;
- EnhancedSonarBotCompatibilityShared.

Because one non-Rebound FULL package failed to compile only in that arm, the effective workload/profile is no longer identical across A-B-B-A. That arm is therefore invalid for quantitative Rebound efficacy comparison.

This must **not** be relabeled as a Rebound regression, and the first three arms must **not** be promoted as the final efficacy result.

## Non-authoritative trend from the three valid arms

The two optimized repetitions versus baseline #1 show a consistent direction in:
- lower allocation rate;
- lower average network time;
- lower network milliseconds per second;
- slightly lower network P99.

They also show higher GameScreen/simulation update mean/P99 in this incomplete comparison.

Because the symmetric baseline #2 control is invalid, these directions are exploratory only. They are retained to guide the rerun, not as a promotion gate.

## Next authority

A full rerun using the new 20-package sonar-free current FULL, the same seed, the same 32 protocol clients and the same baseline -> optimized -> optimized -> baseline order is the next authority.

All four arms must compile the same FULL package set and satisfy the existing correctness/metrics gates before ratios are accepted.


## Baseline supersession

After this attempt, the public FULL/COMBAT defaults removed Tactical Sonar 3755729681 and its CN patch from the default source set. Real Sonar Community is also not used as a replacement.

Therefore this attempt is historical evidence about why the sonar-containing FULL was unsuitable for performance efficacy measurement. It is not authority for the current 20-package FULL.
