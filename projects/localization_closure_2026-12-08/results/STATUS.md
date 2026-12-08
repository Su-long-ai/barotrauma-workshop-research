# Localization / version / dependency closure

Generated: 2026-12-08T06:02:55.853509+00:00
Audit scope: **all**
Audited targets: **275**

## Chinese closure states

- **CLOSED**: 73
- **CODE_UI_BLOCKER**: 40
- **DOWNLOAD_FAILED**: 6
- **LOW_TEXT_OK**: 67
- **PATCHABLE_TEXT**: 55
- **REVIEW**: 34

## Composed root + explicit support states

- **COMPOSED_CLOSED**: 108
- **COMPOSED_CODE_UI_REVIEW**: 26
- **COMPOSED_PATCHABLE_TEXT**: 29
- **COMPOSED_TEXT_CLOSED_XML_REVIEW**: 92
- **DOWNLOAD_FAILED**: 5

## Final static gates

- **CODE_UI_BLOCKER**: 5
- **CODE_UI_REVIEW**: 23
- **DOWNLOAD_RETRY_REQUIRED**: 5
- **STATIC_CLOSED**: 111
- **SUB_TEXT_REVIEW**: 27
- **TEXT_GAP**: 29
- **VERSION_RUNTIME_GATE**: 60

## Effective compatibility gates

- **ALTERNATIVE_ROUTE_GATE**: 4
- **BEHAVIOR_RUNTIME_GATE**: 3
- **CLIENT_ACCEPTANCE_GATE**: 10
- **CLOSED_RUNTIME_PROVEN**: 11
- **CODE_UI_BLOCKER**: 5
- **CODE_UI_REVIEW**: 21
- **DOWNLOAD_RETRY_REQUIRED**: 5
- **FEATURE_NETWORK_TRANSITION_GATE**: 1
- **HOLD_RUNTIME_BLOCKED**: 1
- **ISOLATED_RUNTIME_GATE**: 1
- **PATCH_REQUIRED_RUNTIME_GATE**: 1
- **PERFORMANCE_GATE**: 1
- **ROUTE_REEVALUATION_GATE**: 3
- **STARTUP_PROVEN_FUNCTIONAL_GATE**: 2
- **STATIC_CLOSED**: 85
- **SUB_TEXT_REVIEW**: 25
- **SUB_TEXT_RUNTIME_GATE**: 1
- **TEXT_GAP**: 28
- **TRANSITION_RUNTIME_GATE**: 1
- **VERSION_RUNTIME_GATE**: 51

- Translation/support bindings with root mod-version drift: **1**
- Legacy-version headers requiring runtime gate: **99**
- Mandatory filelist dependency roots with unavailable dependencies: **0**
- Roots with known dependencies outside this partial audit scope: **0**
- Mandatory filelist dependency cycles: **0**
- External Steam required-item IDs not present/available in this audit set: **18**
- Pure-text patch candidates: **29**
- Potential hard-coded Lua/C# UI literals: **518**
- Finalized MAIN/OPTIONAL/EXPERIMENTAL roots in this audit: **105**
- Unresolved finalized roots: **64**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
