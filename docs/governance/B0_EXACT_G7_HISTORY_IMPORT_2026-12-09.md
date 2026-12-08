# Exact B0 Windows G7 evidence import — 2026-12-09

This is a historical evidence migration. No gameplay was rerun.

Authority:
- Barotrauma 1.15.34.1.
- Exact B0 profile `QYZ_ONE_CLICK_PREPLAY_EXPANDED_B0_V1.xml`.
- Profile SHA-256 `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`.
- GitHub Actions run `48117257475`, artifact `16192983089`.
- Fresh campaign and independent second-process reload both PASS with 20 s sustained rounds and no material errors.
- The lifecycle probe then completed 8/8 real StartRound/EndRound cycles, all end signals present, zero hard errors, and resource signal `NO_MONOTONIC_RESIDUE_SIGNAL`.
- The receipt materialized the 21 enabled B0 production packages in locked order and recorded no package payload drift before reload.
- Current public Workshop drift remains byte-identical to the B0 lock.

Per SERVER_ACCEPTANCE_GATES.md, `PASS_PROFILE` is valid when an item is present in a passing exact profile even though feature semantics are not independently proven. Therefore the seven B0 rows whose required G7 was still PENDING are migrated to `G7_Lifecycle=PASS_PROFILE`: Beacons Extended, LuaCsForBarotrauma, BetterFabricatorUI, BetterHealthUI, QuickInventoryKeys, 显示物品属性, and Advanced AI.

This does not change G3, G4, G5, G6, G8 or ClientGate, and it does not claim Beacons natural content, LuaCs client/network semantics, QOL graphical behavior, or Advanced AI behavior from a server lifecycle soak.


Rebase note: selective replay onto main `c3dede5a4a3d93d317e03bd68706c16d2d2ef379`; only the seven B0 G7 fields/evidence/blocker text above are changed. Unrelated ConditionBars/Crew Health/current registry evidence is preserved.
