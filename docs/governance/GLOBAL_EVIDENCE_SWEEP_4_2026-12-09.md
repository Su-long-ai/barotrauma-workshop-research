# Global positive evidence sweep 4 — 2026-12-09

Selective import from PR #60 / branch `integration/fleet-military-continuation-2026-12-08` at head `0f969eb38dc7a59e43d0550768c3c5d3ef271ec0`.

This sweep is deliberately non-B0 and positive-only:

- B0 stays exactly 23 subscribed / 21 enabled.
- No ReleaseRole, PromotionState, ClientGate or B0 gate is changed.
- EK Armory/Gunnery/Utilities/Dockyard only close `EvidenceImportState` from `IMPORTED_PARTIAL` to `CURRENT`; their remaining G6/G8/client blockers stay explicit.
- PolyCorp changes only the route-declared `G6_StationTransition=PASS` equivalent `NOT_REQUIRED` bookkeeping; its real round/content/economy/campaign/lifecycle/client work remains open.
- Taurus, 红晨T and DTV-N import only the already-recorded `G5_Campaign=PASS_PROFILE` and `G7_Lifecycle=PASS_PROFILE`; their G6/client work remains open.

No route runtime is repeated. The immutable evidence paths already embedded in the route registry remain the source receipts; this document records the selective central import boundary.
