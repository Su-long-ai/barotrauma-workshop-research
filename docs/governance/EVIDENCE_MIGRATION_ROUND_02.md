# Global evidence migration — Round 02

Date: 2026-12-08  
Authority: `docs/governance/GLOBAL_MOD_REGISTRY.csv`

## Result

This round makes the global registry carry the project's Chinese-first, dependency and version evidence directly instead of requiring agents to reconstruct it from route-local tables.

Current registry:
- **185** tracked rows;
- **21** B0 active + **2** B0 subscription-only unchanged;
- **0** `IMPORT_PENDING` rows;
- **0** UNKNOWN values in ChineseState / DependencyState / VersionState / LocalizationCompatibilityGate;
- every tracked row now has at least an imported/current evidence classification.

This does **not** mean every candidate has passed every G0-G8 gate. Most rows remain `IMPORTED_PARTIAL`: at least one historical evidence family is mapped, while missing runtime, behavior, G6, client or final-composition gates stay explicit.

## New registry dimensions

Added:
- `ChineseState`
- `DependencyState`
- `VersionState`
- `LocalizationCompatibilityGate`
- `LocalizationEvidence`

The machine validator now requires these columns and validates EvidenceImportState.

## Localization / dependency / version import

Source:
`localization/closure-2026-12-08:projects/localization_closure_2026-12-08/results/LOCALIZATION_CLOSURE.csv`

- **173** current registry Workshop IDs matched the 275-target localization/closure audit.
- **34** rows also matched explicit runtime-evidence records.
- B0 private support packages are recorded as authored Chinese support with B0-profile dependency closure rather than exposing private Workshop IDs.
- Route-specific compatibility remains route-specific: e.g. VCE rebuilt/bridged runtime evidence does not turn the untouched stock binary into a globally closed dependency.

## Fleet evidence import

Authoritative route evidence:
- `ACTIVE_FLEET_INDEX_V1.json`
- `accepted_successor_v1/FLEET_ACCEPTED_SUCCESSOR_V1.csv`
- `successor_combo_v1/RESULT.json`
- `dtvn_craft_runtime_v1/RESULT.json`

Accepted route successor is an **8-vessel** 2/2/2/2 roster:
- ATTACK: Bastion F; Taurus
- BATTLESHIP: D-15; Red Morning T
- CARRIER: DTV-N; 海夜曲
- SUPPORT: 奇点; 海鲨

Each accepted successor vessel has exact selection + real `Round started` evidence in the combined successor profile. DTV-N additionally has exact-selection + real-round evidence for all four child craft.

Important boundary:
- this is the **fleet route accepted successor**, not the current Steam B0 membership;
- current B0 still publishes only Bastion F + D-15 as active player submarines;
- fleet G5/G6/client-driving/AI/drone/FPS and current final-release G8 remain open where not separately proven.

The superseded 潜龙级-镇海 retains its historical exact selection/real-round evidence as OPTIONAL rather than being erased.

## Current global convergence signal

The registry no longer has an evidence-import discovery backlog. The dominant remaining work is now **actual gate closure**, especially:

1. G6 station transitions for B0 exact composition;
2. G6 extension for New Wrecks without repeating its already-proven natural-generation and save/reload tests;
3. campaign + G6 for military MAIN/Expanded;
4. XCOM station/outpost campaign evolution rather than API recovery;
5. B0/FULL performance candidates attached to a fixed station-transition scenario;
6. client-only gates for UI/rendering/driving/FPS where server evidence cannot answer them.

The existence of historical evidence is now separated from whether that evidence satisfies the current exact profile/hash.

## Invariants

- no Steam collection mutation;
- no live player configuration mutation;
- no historical branch evidence discarded merely because it was not on main;
- `IMPORTED_PARTIAL` is not READY;
- route MAIN is not release membership;
- G8 still requires the exact final composition;
- prior complete client freezes remain UNATTRIBUTED.
