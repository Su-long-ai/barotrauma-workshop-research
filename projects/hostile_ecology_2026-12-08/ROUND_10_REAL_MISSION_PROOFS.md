# Hostile Ecology Round 10 — First Real Mission-Mode Proofs

Date: 2026-12-08
Target: Barotrauma 1.15.34.1

The first PTY behavior workflow originally used the invalid `gamemode mission` form. After switching to the current dedicated-server syntax `gamemode 1`, the profiles below entered real mission-mode rounds.

A later gate revision also narrows command-error detection so unrelated map/outpost warnings are not misclassified as command failures.

## High Difficulty Hunting — 2750789266

Commands:
- `enablecheats`
- `gamemode 1`
- `mission killcrawlerswarm10DH`
- `sub Dugong`
- `start`

Observed:
- server_started: true
- round_started: true
- probe_error: null
- hard_errors: []
- command_errors: []

This is the first direct behavior evidence that the current High Difficulty Hunting mission definition is accepted and can enter a real round beside Barotraumatic + Kubek.

Remaining gates are not loadability/mission selection; they are completion/reward semantics and aggregate encounter pressure.

## Enhanced Pirates + Kubek + Adaptive ownership stack

Commands:
- `enablecheats`
- `gamemode 1`
- `mission pirate1`
- `sub Dugong`
- `start`

Profile includes:
- Barotraumatic
- Kubek Advanced AI
- Enhanced Pirates after the fail-closed 1.15.34.1 API patch
- Adaptive Europa
- narrow collection AI-ownership patch

Observed:
- server_started: true
- round_started: true
- probe_error: null
- hard_errors: []
- command_errors: []

This proves the patched MAIN-intent hostile-sub stack can enter a real pirate mission round after ownership partitioning.

It does **not** yet prove that battery/oxygen reload, turret top-up/guard state, or Raider navigation behave correctly under live AI pressure. Those remain the next instrumentation targets.

## AVP and EuropaWar

Both also reached a real round in the same generation of PTY tests, but the gate marked unrelated world-generation warnings as command failures. Their command-error filters were narrowed and are being re-run before promotion.
