# Global evidence migration — Round 02

Date: 2026-12-08  
Authority: `docs/governance/GLOBAL_MOD_REGISTRY.csv`

## Result

This round makes the global registry carry Chinese-first, dependency and version evidence directly, while rebasing over the newer hostile/world evidence intake already merged to `main`.

Current registry:
- **188** tracked rows;
- **21** B0 active + **2** B0 subscription-only unchanged;
- **0** `IMPORT_PENDING` rows;
- **0** generic UNKNOWN values in ChineseState / DependencyState / VersionState / LocalizationCompatibilityGate;
- EvidenceImportState: **32 CURRENT**, **154 IMPORTED_PARTIAL**, **2 IMPORTED**.

`IMPORTED_PARTIAL` is deliberately not READY. It means at least one historical evidence family is mapped while missing runtime, behavior, G6, client or exact-composition gates remain explicit.

## New registry dimensions

Added and machine-validated:
- `ChineseState`
- `DependencyState`
- `VersionState`
- `LocalizationCompatibilityGate`
- `LocalizationEvidence`

The validator also constrains `EvidenceImportState` to CURRENT / IMPORT_PENDING / IMPORTED_PARTIAL / IMPORTED.

## Localization / dependency / version import

Primary source:
`localization/closure-2026-12-08:projects/localization_closure_2026-12-08/results/LOCALIZATION_CLOSURE.csv`

The 275-target localization/closure audit is now attached to matching registry rows, including composed Chinese state, dependency gaps/scope, version state and effective compatibility gate. Explicit runtime evidence is overlaid conservatively; a server round does not become a client-UI PASS.

B0 private supports remain represented without exposing private Workshop IDs:
- ChineseState = AUTHORED_CN_SUPPORT
- DependencyState = B0_PROFILE_CLOSED
- VersionState = LOCAL_SUPPORT

## Fleet evidence import

Authoritative route evidence:
- `fleet/.../ACTIVE_FLEET_INDEX_V1.json`
- `fleet/.../accepted_successor_v1/FLEET_ACCEPTED_SUCCESSOR_V1.csv`
- `fleet/.../successor_combo_v1/RESULT.json`
- `fleet/.../dtvn_craft_runtime_v1/RESULT.json`

Accepted route successor is an **8-vessel 2/2/2/2** roster:
- ATTACK: Bastion F; Taurus
- BATTLESHIP: D-15; Red Morning T
- CARRIER: DTV-N; 海夜曲
- SUPPORT: 奇点; 海鲨

The combined successor profile has exact vessel selection + real `Round started` for all eight. DTV-N additionally has exact-selection + real-round evidence for Bomber Drone, N-01 Shuttle, Recon Drone and DPV-1.

Boundary:
- this is the **fleet route accepted successor**, not Steam B0;
- current B0 still has Bastion F + D-15 as its active player submarines;
- campaign persistence, G6, client driving/AI/drone/FPS and current final-release G8 remain open where not separately proven;
- superseded 潜龙 retains historical evidence rather than being erased.

## Rebase over concurrent hostile/world intake

While this round was being prepared, the hostile/world agent merged newer evidence into `main`. The registry was three-way reconciled rather than overwritten.

Newer `main` runtime/blocker decisions were kept, including:
- Enhanced Pirates current full-stack blocker;
- Adaptive combined-campaign blocker;
- updated DynamicEuropa / ARE isolation states;
- newer T.S.M / ADV Beacon / world lifecycle receipts;
- newly tracked EuropaWar, More Content for Europa and Europa Ember.

Evidence paths were unioned where both sides had useful receipts. The only direct gate-value conflict was Enhanced Pirates G2, where newer `main` PASS_EXACT was retained over the older PASS_PROFILE import.

## Current convergence signal

Evidence discovery/migration is no longer the dominant blocker. The next central work is actual gate closure:

1. **B0 exact G6:** A station departure -> travel -> B station arrival -> save -> second-process reload -> B departure -> next travel round, preferably continuing to C.
2. **New Wrecks G6:** extend existing campaign/save-reload evidence only; do not repeat natural-generation tests.
3. **Military MAIN/Expanded:** extend already-green real-round evidence into campaign + G6.
4. **XCOM isolated:** extend already-green campaign lifecycle into station/outpost evolution, not API recovery.
5. **Performance:** run Rebound/Enhanced Loading on a fixed station-transition scenario; keep Shadow isolated until client rendering causality closes.
6. **Client-only:** UI/rendering/driving/FPS remain separate and are not inferred from dedicated-server success.

## Invariants

- no Steam collection mutation;
- no live player configuration mutation;
- route MAIN != release membership;
- IMPORTED_PARTIAL != READY;
- G8 requires exact final composition;
- prior complete client freezes remain UNATTRIBUTED.
