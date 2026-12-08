# QOL legacy-version runtime gate closure — round 2 — 2026-12-08

This batch removes stale `VERSION_RUNTIME_GATE` blockers only where the **current Workshop payload** already has a Barotrauma 1.15.34.1 real-round receipt. Static legacy headers remain recorded in `VersionState`.

No behavioral, campaign, graphical-client, lifecycle or final-composition gate is inferred from a round start.

## 3847124130 — ConditionBars Fixed

Evidence:
- current package/source captured by the QOL route;
- integration current profile loaded the package and reached a real `Round started` with zero material package/compile errors;
- current QYZ text delta closes the four interaction-label keys.

Decision:
- `LocalizationCompatibilityGate=CLOSED_RUNTIME_PROVEN`
- keep `VersionState=LEGACY_HEADER_RUNTIME_GATE`
- keep client interaction-label rendering/planter/fabricator regression as LOCAL_GATE
- keep G7/G8 pending.

## 3775764508 — 63 Stack

Evidence:
- Wave6 Actions **47974418989** used the current Workshop payload on Barotrauma 1.15.34.1 and reached a real round.

Decision:
- close only the version/runtime compatibility concern;
- stack/talent behavior, persistence, lifecycle and final composition remain open.

## 3819670743 — AutoRecycleLoot

Evidence:
- Wave7 Actions **47976237074** used the current Workshop payload and reached a real round.

Decision:
- close only the legacy-header runtime concern;
- real loot/economy/Kubek/Barotraumatic behavior, campaign transition/lifecycle and final composition remain open.

## 3755568522 — Extra Info Repair Markers

Evidence:
- localization closure `RUNTIME_EVIDENCE.csv` records `CLIENT_ROUND_PASS`: current 1.15.34.1 server + real round, zero compile/package errors.

Decision:
- close only the version/runtime concern;
- visual/performance acceptance and the LeftAlt conflict with More Orders remain LOCAL_GATE;
- G7/G8 remain pending.

## 3725585101 — Level Catchup Crew

Evidence:
- localization closure `RUNTIME_EVIDENCE.csv` records `BEHAVIOR_ROUND_PASS`: current 1.15.34.1 server + real round, zero compile/package errors.

Decision:
- close only the version/runtime concern;
- catch-up semantics, save/late-join/bot persistence, mandatory station transition, lifecycle, final composition and client behavior remain open.

## Interpretation

`CLOSED_RUNTIME_PROVEN` here is the localization/version compatibility gate, not an overall promotion state. The G0-G8 columns remain the authority for feature and lifecycle acceptance.
