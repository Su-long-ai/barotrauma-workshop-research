# Localization / version / dependency closure

Generated: 2026-12-08T02:58:56.540992+00:00
Audited targets: **245**

## Chinese closure states

- **CLOSED**: 69
- **CODE_UI_BLOCKER**: 34
- **DOWNLOAD_FAILED**: 6
- **LOW_TEXT_OK**: 56
- **PATCHABLE_TEXT**: 52
- **REVIEW**: 28

## Composed root + explicit support states

- **COMPOSED_CLOSED**: 92
- **COMPOSED_CODE_UI_REVIEW**: 24
- **COMPOSED_PATCHABLE_TEXT**: 28
- **COMPOSED_TEXT_CLOSED_XML_REVIEW**: 82
- **DOWNLOAD_FAILED**: 5

## Final static gates

- **CODE_UI_BLOCKER**: 5
- **CODE_UI_REVIEW**: 21
- **DOWNLOAD_RETRY_REQUIRED**: 5
- **HARD_DEPENDENCY_GAP**: 1
- **STATIC_CLOSED**: 103
- **SUB_TEXT_REVIEW**: 29
- **TEXT_GAP**: 27
- **VERSION_RUNTIME_GATE**: 40

## Effective compatibility gates

- **ALTERNATIVE_ROUTE_GATE**: 4
- **CLIENT_ACCEPTANCE_GATE**: 1
- **CLOSED_RUNTIME_PROVEN**: 7
- **CODE_UI_BLOCKER**: 5
- **CODE_UI_REVIEW**: 19
- **DOWNLOAD_RETRY_REQUIRED**: 5
- **FEATURE_NETWORK_TRANSITION_GATE**: 1
- **HOLD_RUNTIME_BLOCKED**: 4
- **PATCH_REQUIRED_RUNTIME_GATE**: 1
- **PERFORMANCE_GATE**: 1
- **STARTUP_PROVEN_FUNCTIONAL_GATE**: 3
- **STATIC_CLOSED**: 89
- **SUB_TEXT_REVIEW**: 28
- **TEXT_GAP**: 26
- **TRANSITION_RUNTIME_GATE**: 1
- **VERSION_RUNTIME_GATE**: 36

- Legacy-version headers requiring runtime gate: **74**
- Mandatory filelist dependency roots with unavailable dependencies: **1**
- Mandatory filelist dependency cycles: **0**
- External Steam required-item IDs not present/available in this audit set: **18**
- Pure-text patch candidates: **28**
- Potential hard-coded Lua/C# UI literals: **482**
- Finalized MAIN/OPTIONAL/EXPERIMENTAL roots in this audit: **91**
- Unresolved finalized roots: **51**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
