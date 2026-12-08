# Enhanced Pirates ShipCommandTweaks production-repair acceptance contract — 2026-12-09

This contract is fail-closed. It exists so the exact causal hook result is turned
into a minimal production repair instead of disabling the entire module or jumping
straight to final G8.

## Current isolation ladder

Already closed on the same matched campaign fixture:

1. disabling only global Character order hooks 5/6 does **not** clear the current recursion;
2. disabling all ShipCommandTweaks does clear it;
3. hooks 1–4 are the causal group; hooks 7–9 are not sufficient;
4. hooks 1+3 are the causal half; hooks 2+4 are not sufficient;
5. current run `48156836666` isolates hook 1 vs hook 3.

Hook identity:
- 1: `ShipCommandManager.Update` Before
- 3: `ShipIssueWorker.OrderAttendedTo` Before

Historical evidence is archived:
- `EP_SHIPCOMMAND_GROUP_ISOLATION_2026-12-09.json`
- `EP_SHIPCOMMAND_HALF_ISOLATION_2026-12-09.json`

## Minimal repair rule

After the single-hook run closes:
- change only the smallest proven causal production hook or its re-entry behavior;
- preserve hooks 2/4/7/8/9 and the rest of ShipCommandTweaks unless new evidence says otherwise;
- do not re-enable 5/6 merely because they are not the current sole cause; their earlier compatibility reduction remains a separate tested decision;
- no test-only hook remover may enter a release payload.

If removing the causal hook entirely is the first safe candidate, treat that as a
candidate repair, not final acceptance. Prefer a guarded/non-recursive equivalent
only when it can be proven on the same matched fixture.

## Required repair gates

### R1 — matched campaign defect closure

Reuse the exact current matched campaign fixture.

Require:
- FULL/repaired stack overflow count = **0**
- index-range error count = **0**
- new key/API errors = **0**
- hard errors = **0**
- real round still starts
- no broad ShipCommandTweaks disable

This proves the diagnosed defect is actually closed.

### R2 — exact production Enhanced Pirates G4

Then rerun the real production behavior gate, not a synthetic substitute.

Require:
- active mission exact `pirate1`;
- real EP enemy submarine present;
- patched current-version EP loads with no hard errors;
- production EnemyScaling lifecycle is enabled;
- real enemy-sub classification reaches the scaling path;
- non-zero production scaling application on an eligible real EP hostile sub, or
  an explicit classification receipt proving why the selected real sub is not an
  eligible scaled class and another naturally loaded eligible EP sub is used;
- no probe/test package in the final accepted payload.

### R3 — regression reuse

Retain existing patched EP:
- G5 campaign persistence
- three-process G7 lifecycle

Only rerun them if the final production repair changes behavior/lifecycle ownership
that can affect those gates. If it does, rerun the exact repaired bytes rather than
claiming the old G5/G7 by name.

## Promotion

Only after R1 + R2:
1. freeze the hostile source commit in `HOSTILE_WORLD_FULL_G8_BUILD_MANIFEST_V1.json`;
2. replace the pending EP transform line with the exact production repair recipe;
3. make the strict build-manifest validator pass without `--allow-pending-hostile`;
4. proceed to exact combined G5 → canonical strict G6 → G7 → G8.

No result from the isolation workflow itself is a release payload.
