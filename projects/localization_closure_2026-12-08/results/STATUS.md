# Localization / version / dependency closure

Generated: 2026-12-08T04:03:41.644967+00:00
Audited targets: **275**

## Chinese closure states

- **CLOSED**: 73
- **CODE_UI_BLOCKER**: 40
- **DOWNLOAD_FAILED**: 6
- **LOW_TEXT_OK**: 67
- **PATCHABLE_TEXT**: 55
- **REVIEW**: 34

## Composed root + explicit support states

- **COMPOSED_CLOSED**: 105
- **COMPOSED_CODE_UI_REVIEW**: 30
- **COMPOSED_PATCHABLE_TEXT**: 31
- **COMPOSED_TEXT_CLOSED_XML_REVIEW**: 89
- **DOWNLOAD_FAILED**: 5

## Final static gates

- **CODE_UI_BLOCKER**: 5
- **CODE_UI_REVIEW**: 27
- **DOWNLOAD_RETRY_REQUIRED**: 5
- **HARD_DEPENDENCY_GAP**: 1
- **STATIC_CLOSED**: 104
- **SUB_TEXT_REVIEW**: 29
- **TEXT_GAP**: 30
- **VERSION_RUNTIME_GATE**: 59

## Effective compatibility gates

- **ALTERNATIVE_ROUTE_GATE**: 4
- **CLIENT_ACCEPTANCE_GATE**: 1
- **CLOSED_RUNTIME_PROVEN**: 7
- **CODE_UI_BLOCKER**: 5
- **CODE_UI_REVIEW**: 25
- **DOWNLOAD_RETRY_REQUIRED**: 5
- **FEATURE_NETWORK_TRANSITION_GATE**: 1
- **HOLD_RUNTIME_BLOCKED**: 4
- **PATCH_REQUIRED_RUNTIME_GATE**: 1
- **PERFORMANCE_GATE**: 1
- **STARTUP_PROVEN_FUNCTIONAL_GATE**: 3
- **STATIC_CLOSED**: 90
- **SUB_TEXT_REVIEW**: 28
- **TEXT_GAP**: 29
- **TRANSITION_RUNTIME_GATE**: 1
- **VERSION_RUNTIME_GATE**: 55

- Legacy-version headers requiring runtime gate: **99**
- Mandatory filelist dependency roots with unavailable dependencies: **1**
- Mandatory filelist dependency cycles: **0**
- External Steam required-item IDs not present/available in this audit set: **18**
- Pure-text patch candidates: **31**
- Potential hard-coded Lua/C# UI literals: **518**
- Finalized MAIN/OPTIONAL/EXPERIMENTAL roots in this audit: **105**
- Unresolved finalized roots: **62**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
