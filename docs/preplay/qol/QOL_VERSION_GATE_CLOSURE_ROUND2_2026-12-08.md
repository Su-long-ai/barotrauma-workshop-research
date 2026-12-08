# QOL legacy-version runtime audit — round 2 — 2026-12-08

This audit rechecked five QOL roots that older localization-closure snapshots had classified under `VERSION_RUNTIME_GATE`.

The current global registry has already absorbed newer route evidence, so **no registry gate downgrade/overwrite is required**. The current authoritative states are stronger and more specific:

| Workshop | Current VersionState | Current localization/compatibility gate | Runtime evidence |
|---|---|---|---|
| 3847124130 ConditionBars Fixed | CURRENT_1_15_LINE | CLIENT_ACCEPTANCE_GATE | current payload + dedicated true round; server version concern closed |
| 3775764508 63 Stack | EXACT | STATIC_CLOSED | Wave6 Actions 47974418989 true round |
| 3819670743 AutoRecycleLoot | EXACT | STATIC_CLOSED | Wave7 Actions 47976237074 true round |
| 3755568522 Extra Info Repair Markers | EXACT | CLIENT_ACCEPTANCE_GATE | RUNTIME_EVIDENCE.csv CLIENT_ROUND_PASS |
| 3725585101 Level Catchup Crew | EXACT | BEHAVIOR_RUNTIME_GATE | RUNTIME_EVIDENCE.csv BEHAVIOR_ROUND_PASS |

## Remaining gates

- ConditionBars: Windows interaction-label/fabricator regression, G7/G8.
- 63 Stack: stack/talent behavior, persistence/transition/lifecycle/final composition.
- AutoRecycleLoot: real loot/economy/Kubek/Barotraumatic behavior plus G5/G6/G7/G8.
- Repair Markers: visual/performance acceptance, LeftAlt rebind against More Orders, G7/G8.
- Level Catchup Crew: catch-up semantics, save/late-join/bot persistence, mandatory G6, G7/G8 and client behavior.

## Decision

Older `VERSION_RUNTIME_GATE` labels for these five entries are superseded by the current registry. Do not reapply them and do not replace the newer behavior/client-specific gates with a generic version gate.

The G0-G8 columns remain authoritative; this audit exists to prevent stale localization snapshots from regressing the central state.
