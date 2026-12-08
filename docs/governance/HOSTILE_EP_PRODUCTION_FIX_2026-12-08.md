# Enhanced Pirates production compatibility closure — 2026-12-08

Scope: Barotrauma 1.15.34.1 hostile stack.

## Causal bisection

Actions run **48097768349** isolated the EP + Kubek + Adaptive campaign recursion to Enhanced Pirates `ShipCommandTweaks` global Character order hooks:

- original FULL: 32,332 ScriptStackOverflow occurrences + 55 index-range errors;
- only `ShipCommandTweaks.5 / Character.AddCurrentOrder` and `ShipCommandTweaks.6 / Character.SetOrder` neutralized: 0 / 0;
- all ShipCommandTweaks neutralized: 0 / 0.

The narrow result means the rest of ShipCommandTweaks is worth retaining.

## Production fix

`scripts/patch_hostile_ai_stack_11534.py` now:
- keeps the existing 1.15.34.1 EP API compatibility fixes;
- neutralizes only hooks 5/6;
- keeps ShipCommandManager.Update, turret SetOrder, OrderAttendedTo, CalculateImportance and turret hysteresis logic.

Actions run **48102144646** reran the production-patched FULL stack.

FULL result:
- server_started = true
- campaign_started = true
- round_started = true
- stack_overflow_count = **0**
- index_range_count = **0**
- hard_errors = **0**

The two diagnostic arms are also 0/0, so the production FULL itself is clean; the result does not depend on disabling all ShipCommandTweaks.

## Governance consequence

The old `CURRENT_FULL_STACK_BLOCKER` is closed.

This does **not** grant later gates:
- EP candidate behavior G4 remains pending;
- campaign separate-process save/reload G5 remains pending;
- G6 station transition remains pending;
- repeated lifecycle G7 remains pending;
- exact final strong-fleet/military composition G8 remains pending;
- client/player combat feel remains a conditional client gate.

Adaptive Europa no longer needs to carry the old EP recursion/index error as its G5/G7 blocker. Its remaining material blockers are hidden Raider natural instantiation, bind/navigation behavior G4, performance, and downstream campaign/G6/G7/G8 evidence.
