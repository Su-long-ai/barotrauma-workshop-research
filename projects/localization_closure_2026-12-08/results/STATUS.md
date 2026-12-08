# Localization / version / dependency closure

Generated: 2026-12-08T04:11:01.481362+00:00
Audited targets: **275**

## Chinese closure states

- **CLOSED**: 73
- **CODE_UI_BLOCKER**: 40
- **DOWNLOAD_FAILED**: 6
- **LOW_TEXT_OK**: 67
- **PATCHABLE_TEXT**: 55
- **REVIEW**: 34

## Composed root + explicit support states

- **COMPOSED_CLOSED**: 106
- **COMPOSED_CODE_UI_REVIEW**: 29
- **COMPOSED_PATCHABLE_TEXT**: 30
- **COMPOSED_TEXT_CLOSED_XML_REVIEW**: 90
- **DOWNLOAD_FAILED**: 5

## Final static gates

- **CODE_UI_BLOCKER**: 5
- **CODE_UI_REVIEW**: 26
- **DOWNLOAD_RETRY_REQUIRED**: 5
- **STATIC_CLOSED**: 106
- **SUB_TEXT_REVIEW**: 28
- **TEXT_GAP**: 30
- **VERSION_RUNTIME_GATE**: 60

## Effective compatibility gates

- **ALTERNATIVE_ROUTE_GATE**: 4
- **BEHAVIOR_RUNTIME_GATE**: 2
- **CLIENT_ACCEPTANCE_GATE**: 9
- **CLOSED_RUNTIME_PROVEN**: 11
- **CODE_UI_BLOCKER**: 5
- **CODE_UI_REVIEW**: 24
- **DOWNLOAD_RETRY_REQUIRED**: 5
- **FEATURE_NETWORK_TRANSITION_GATE**: 1
- **HOLD_RUNTIME_BLOCKED**: 1
- **PATCH_REQUIRED_RUNTIME_GATE**: 1
- **PERFORMANCE_GATE**: 1
- **ROUTE_REEVALUATION_GATE**: 2
- **STARTUP_PROVEN_FUNCTIONAL_GATE**: 2
- **STATIC_CLOSED**: 84
- **SUB_TEXT_REVIEW**: 26
- **SUB_TEXT_RUNTIME_GATE**: 1
- **TEXT_GAP**: 29
- **TRANSITION_RUNTIME_GATE**: 1
- **VERSION_RUNTIME_GATE**: 51

- Legacy-version headers requiring runtime gate: **99**
- Mandatory filelist dependency roots with unavailable dependencies: **0**
- Mandatory filelist dependency cycles: **0**
- External Steam required-item IDs not present/available in this audit set: **18**
- Pure-text patch candidates: **30**
- Potential hard-coded Lua/C# UI literals: **518**
- Finalized MAIN/OPTIONAL/EXPERIMENTAL roots in this audit: **105**
- Unresolved finalized roots: **65**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
