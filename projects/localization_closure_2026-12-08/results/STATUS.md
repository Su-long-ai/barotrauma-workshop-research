# Localization / version / dependency closure

Generated: 2026-12-07T19:08:21.710213+00:00
Audited targets: **224**

## Chinese closure states

- **CLOSED**: 58
- **CODE_UI_BLOCKER**: 27
- **DOWNLOAD_FAILED**: 31
- **LOW_TEXT_OK**: 41
- **PATCHABLE_TEXT**: 41
- **REVIEW**: 26

## Composed root + explicit support states

- **COMPOSED_CLOSED**: 67
- **COMPOSED_CODE_UI_REVIEW**: 20
- **COMPOSED_PATCHABLE_TEXT**: 24
- **COMPOSED_TEXT_CLOSED_XML_REVIEW**: 72
- **DOWNLOAD_FAILED**: 27

## Final static gates

- **CODE_UI_BLOCKER**: 1
- **CODE_UI_REVIEW**: 19
- **DOWNLOAD_RETRY_REQUIRED**: 27
- **HARD_DEPENDENCY_GAP**: 1
- **STATIC_CLOSED**: 86
- **SUB_TEXT_REVIEW**: 26
- **TEXT_GAP**: 23
- **VERSION_RUNTIME_GATE**: 27

## Effective compatibility gates

- **ALTERNATIVE_ROUTE_GATE**: 4
- **CLIENT_ACCEPTANCE_GATE**: 1
- **CLOSED_RUNTIME_PROVEN**: 3
- **CODE_UI_BLOCKER**: 1
- **CODE_UI_REVIEW**: 17
- **DOWNLOAD_RETRY_REQUIRED**: 27
- **FEATURE_NETWORK_TRANSITION_GATE**: 1
- **HOLD_RUNTIME_BLOCKED**: 4
- **PATCH_REQUIRED_RUNTIME_GATE**: 1
- **PERFORMANCE_GATE**: 1
- **STARTUP_PROVEN_FUNCTIONAL_GATE**: 3
- **STATIC_CLOSED**: 75
- **SUB_TEXT_REVIEW**: 25
- **TEXT_GAP**: 22
- **TRANSITION_RUNTIME_GATE**: 1
- **VERSION_RUNTIME_GATE**: 24

- Legacy-version headers requiring runtime gate: **51**
- Mandatory filelist dependency roots with unavailable dependencies: **1**
- Mandatory filelist dependency cycles: **0**
- External Steam required-item IDs not present/available in this audit set: **18**
- Pure-text patch candidates: **24**
- Potential hard-coded Lua/C# UI literals: **325**
- Finalized MAIN/OPTIONAL/EXPERIMENTAL roots in this audit: **86**
- Unresolved finalized roots: **57**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
