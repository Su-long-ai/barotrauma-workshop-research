# Performance freeze witness policy

Target: Barotrauma 1.15.34.1.

This policy is the repository-wide causality guard for complete-freeze incidents. It is intentionally stricter than ordinary compatibility or performance evidence.

## Attribution rule

A freeze remains `UNATTRIBUTED` unless at least one of these is true:

1. **A/B/A reproduction**: A reproduces; B changes exactly one candidate or feature group and does not reproduce; A2 restores the change and reproduces again.
2. **Direct stack/progress evidence**: a captured hang dump, thread stack, or last-progress witness directly identifies a candidate code path.

Compile failures, broad overlap, Workshop comments, slow benchmarks, one-off non-reproduction, or a candidate being high risk are not causal evidence.

## Classes

- F0 unknown / screen-frozen only
- F1 render-only
- F2 main update stall
- F3 transition/load/unload/EndRound stall
- F4 worker/deadlock stall
- F5 network correction/event storm
- F6 GC/allocation pause
- F7 external graphics/OS stall

## Required witness fields

Every JSON witness under `docs/governance/freeze_witness/` records game version, classification, attribution state, exact profile identity when known, last progress, A/B/A evidence, and stack/progress evidence.

The historical complete freeze is pinned as F0 / UNATTRIBUTED. A later commit may promote it only when the machine validator sees valid causal evidence.
