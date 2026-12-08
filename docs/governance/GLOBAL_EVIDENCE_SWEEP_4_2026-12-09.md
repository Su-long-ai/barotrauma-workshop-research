# Global positive evidence sweep 4 — 2026-12-09

Selective positive-only import from PR #60 / `integration/fleet-military-continuation-2026-12-08` at source head `f659d5b7f658386c2e33b67fd4691e295ece449f`.

This r2 is rebased from current main and deliberately excludes PolyCorp's route-local `G6=NOT_REQUIRED`: PolyCorp's canonical `RequiredServerGates` includes G6 and the route blocker itself says real campaign/G6/lifecycle/final-composition proof remains open, so canonical G6 stays `PENDING`.

Imported:
- EK Armory / Gunnery / Utilities / Dockyard: `EvidenceImportState IMPORTED_PARTIAL -> CURRENT`; existing G6/G8/client blockers remain.
- Taurus, 红晨T, DTV-N: `G5_Campaign=PASS_PROFILE` and `G7_Lifecycle=PASS_PROFILE` from the preserved fleet generated-profile receipts; G6/client remain open.

Not imported:
- PolyCorp G6 `NOT_REQUIRED` (rejected as inconsistent with the canonical gate contract).
- Any ReleaseRole, PromotionState, B0 state, or ClientGate change.

B0 remains exactly 23 subscribed / 21 enabled. No route runtime is repeated.
