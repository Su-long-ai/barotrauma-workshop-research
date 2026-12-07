# Hostile Ecology Round 08 — AI Ownership Stack

Date: 2026-12-08
Target: Barotrauma 1.15.34.1

The third Windows ownership-gate run completed successfully end to end.

Profile:
- Barotraumatic 2518816103
- Kubek Advanced AI 3822006749
- Enhanced Pirates 3790825866 after the existing fail-closed 1.15.34.1 API patch
- Adaptive Europa 3810623890
- collection-only narrow ownership patch

## Proven ownership split

### Battery / oxygen loading

Enhanced Pirates and Kubek both intercept `AIObjectiveLoadItem.IsValidContainable` and both target exactly the same two refill domains:
- `batterycellrecharger`
- `oxygentankrefiller`

The collection copy now gives these two decisions to Kubek. EP's battery/oxygen active-load table is empty, so those two EP hooks become no-ops.

Retained EP behavior:
- weapon-ammo restock;
- enemy crew/turret observation;
- enemy-sub scaling;
- normal pursuit/retreat/ram;
- all unrelated pirate systems.

### Adaptive special Raider navigation

Adaptive exposes `AdaptiveEuropaRaiders.Owns(sub)` for its active special Raider state machine.

EP `navBefore` and `navAfter` now return early only for a submarine currently owned by that predicate. This preserves Adaptive's lurk/approach/boarding/retreat control without disabling EP tactics on ordinary hostile submarines.

### Turret.CrewAIOperate

No ownership shim is needed:
- EP is an After observer and does not replace the original return value;
- Kubek is a postfix whose top-up branch only runs under its own no-target/order/cooldown conditions.

## Cloud result

Run: 47896845879

Every step passed:
- current server install;
- dependency closure;
- Enhanced Pirates current-API patch;
- narrow AI ownership patch;
- profile materialization;
- Windows compile/load/startup gate.

This closes the generic patch-registration concern. It does **not** yet prove in-round decision quality. The next gate is behavioral instrumentation of reload/turret/navigation states.
