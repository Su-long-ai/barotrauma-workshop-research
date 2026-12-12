# QYZ Quick Buy All 1.9.5

Candidate after the 2026-12-12 live purchase audit.

## Fix

v1.9.4 could learn false consumption for utility/building items when station/submarine structure changed. Concrete live-state examples were blue wire target 310, red wire 168, water detector 83 and text display 63.

v1.9.5 separates genuine consumable learning from structural/utility inventory:

- Utility/building components have an automatic target of **0**. Wires, switches, detectors, displays, logic components and similar construction stock are not spray-bought automatically.
- Utility/building components never contribute to EMA/peak/depletion consumption learning.
- An explicit positive manual target still buys the requested Utility quantity and bypasses the automatic zero-family cap.
- Existing polluted Utility learning is reset on v3 state migration; an explicit manual target is preserved.
- Protected HOLD learning is cleared; explicit protected-item manual overrides are preserved.
- Medical, ammunition, critical consumables, food and genuine materials such as steel remain adaptive.
- Non-learnable items never carry LastEffectiveCount across round/station loads.
- ItemPrefab.IsModded is read reflectively so the same classifier source compiles against both client and DedicatedServer assemblies.

## Verified regression coverage

Pure logic suites:

- adaptive logistics: 25/25 PASS
- safe exact-prefix SELL: 11/11 PASS
- trade classifier / commodity / migration suite: zero failures, including Utility=0/manual override, steel/material learning, blueprint HOLD and v3 polluted-state cleanup
- deterministic randomized fuzz coverage exercises buy budgets, family caps, durable acquisition/replacement, protected sale safety, merchant balances, dynamic entity budgets and planner actions

Current Barotrauma Dedicated Server 1.15.38.1 validation:

- production classifier compiles against the real DedicatedServer assemblies
- vanilla runtime registry: 1335 ItemPrefab, utility_learnable=0, nonutility_not_learnable=0, unaccounted=0
- repeated registry classification and cross-restart semantic determinism: PASS
- frozen R20 public content closure: 67 enabled public Workshop roots + one Required Item downloaded
- R20 public runtime registry: 3369 ItemPrefab
- R20 classification: 979 Adaptive / 834 Durable / 877 Surplus / 679 HOLD
- R20 utility learning violations=0, unaccounted=0
- 40 repeated R20 registry passes = 134,760 classifications, cross-restart deterministic
- self-driven real DedicatedServer round lifecycle uses GameServer.TryStartGame / EndGame directly, not terminal command injection
- vanilla two-round lifecycle: PASS; classification digest remains stable across both live rounds

The exact private/local owner-support layer cannot be reconstructed completely on an anonymous Linux GitHub runner. Those packages are not falsely represented as cloud-tested; the final exact client purchase/SELL pass remains a Windows graphical-client gate.
