# Localization / version / dependency closure

Generated: 2026-12-08T02:45:00.522179+00:00
Audited targets: **152**

## Chinese closure states

- **CLOSED**: 44
- **CODE_UI_BLOCKER**: 21
- **DOWNLOAD_FAILED**: 1
- **LOW_TEXT_OK**: 36
- **PATCHABLE_TEXT**: 35
- **REVIEW**: 15

## Composed root + explicit support states

- **COMPOSED_CLOSED**: 60
- **COMPOSED_CODE_UI_REVIEW**: 15
- **COMPOSED_PATCHABLE_TEXT**: 16
- **COMPOSED_TEXT_CLOSED_XML_REVIEW**: 47

## Final static gates

- **CODE_UI_BLOCKER**: 2
- **CODE_UI_REVIEW**: 14
- **HARD_DEPENDENCY_GAP**: 2
- **STATIC_CLOSED**: 63
- **SUB_TEXT_REVIEW**: 18
- **TEXT_GAP**: 15
- **VERSION_RUNTIME_GATE**: 24

## Effective compatibility gates

- **ALTERNATIVE_ROUTE_GATE**: 4
- **CLIENT_ACCEPTANCE_GATE**: 1
- **CLOSED_RUNTIME_PROVEN**: 5
- **CODE_UI_BLOCKER**: 2
- **CODE_UI_REVIEW**: 13
- **FEATURE_NETWORK_TRANSITION_GATE**: 1
- **HARD_DEPENDENCY_GAP**: 1
- **HOLD_RUNTIME_BLOCKED**: 2
- **PATCH_REQUIRED_RUNTIME_GATE**: 1
- **PERFORMANCE_GATE**: 1
- **STARTUP_PROVEN_FUNCTIONAL_GATE**: 3
- **STATIC_CLOSED**: 51
- **SUB_TEXT_REVIEW**: 17
- **TEXT_GAP**: 15
- **TRANSITION_RUNTIME_GATE**: 1
- **VERSION_RUNTIME_GATE**: 20

- Legacy-version headers requiring runtime gate: **46**
- Mandatory filelist dependency roots with unavailable dependencies: **2**
- Mandatory filelist dependency cycles: **0**
- External Steam required-item IDs not present/available in this audit set: **16**
- Pure-text patch candidates: **16**
- Potential hard-coded Lua/C# UI literals: **216**
- Finalized MAIN/OPTIONAL/EXPERIMENTAL roots in this audit: **91**
- Unresolved finalized roots: **57**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
