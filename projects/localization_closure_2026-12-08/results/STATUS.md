# Localization / version / dependency closure

Generated: 2026-12-08T04:31:29.789288+00:00
Audit scope: **priority**
Audited targets: **166**

## Chinese closure states

- **CLOSED**: 48
- **CODE_UI_BLOCKER**: 25
- **DOWNLOAD_FAILED**: 1
- **LOW_TEXT_OK**: 39
- **PATCHABLE_TEXT**: 37
- **REVIEW**: 16

## Composed root + explicit support states

- **COMPOSED_CLOSED**: 71
- **COMPOSED_CODE_UI_REVIEW**: 12
- **COMPOSED_PATCHABLE_TEXT**: 12
- **COMPOSED_TEXT_CLOSED_XML_REVIEW**: 56

## Final static gates

- **CODE_UI_BLOCKER**: 4
- **CODE_UI_REVIEW**: 10
- **DEPENDENCY_SCOPE_INCOMPLETE**: 1
- **STATIC_CLOSED**: 76
- **SUB_TEXT_REVIEW**: 18
- **TEXT_GAP**: 12
- **VERSION_RUNTIME_GATE**: 30

## Effective compatibility gates

- **ALTERNATIVE_ROUTE_GATE**: 4
- **BEHAVIOR_RUNTIME_GATE**: 3
- **CLIENT_ACCEPTANCE_GATE**: 10
- **CLOSED_RUNTIME_PROVEN**: 11
- **CODE_UI_BLOCKER**: 4
- **CODE_UI_REVIEW**: 9
- **DEPENDENCY_SCOPE_INCOMPLETE**: 1
- **FEATURE_NETWORK_TRANSITION_GATE**: 1
- **ISOLATED_RUNTIME_GATE**: 1
- **PATCH_REQUIRED_RUNTIME_GATE**: 1
- **PERFORMANCE_GATE**: 1
- **ROUTE_REEVALUATION_GATE**: 2
- **STARTUP_PROVEN_FUNCTIONAL_GATE**: 2
- **STATIC_CLOSED**: 50
- **SUB_TEXT_REVIEW**: 16
- **SUB_TEXT_RUNTIME_GATE**: 1
- **TEXT_GAP**: 12
- **TRANSITION_RUNTIME_GATE**: 1
- **VERSION_RUNTIME_GATE**: 21

- Translation/support bindings with root mod-version drift: **0**
- Legacy-version headers requiring runtime gate: **54**
- Mandatory filelist dependency roots with unavailable dependencies: **0**
- Roots with known dependencies outside this partial audit scope: **1**
- Mandatory filelist dependency cycles: **0**
- External Steam required-item IDs not present/available in this audit set: **16**
- Pure-text patch candidates: **12**
- Potential hard-coded Lua/C# UI literals: **244**
- Finalized MAIN/OPTIONAL/EXPERIMENTAL roots in this audit: **105**
- Unresolved finalized roots: **65**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
