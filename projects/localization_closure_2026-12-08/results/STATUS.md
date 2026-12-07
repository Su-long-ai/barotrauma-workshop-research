# Localization / version / dependency closure

Generated: 2026-12-07T17:52:40.154262+00:00
Audited targets: **206**

## Chinese closure states

- **CLOSED**: 62
- **CODE_UI_BLOCKER**: 25
- **DOWNLOAD_FAILED**: 6
- **LOW_TEXT_OK**: 41
- **PATCHABLE_TEXT**: 46
- **REVIEW**: 26

## Composed root + explicit support states

- **COMPOSED_CLOSED**: 67
- **COMPOSED_CODE_UI_REVIEW**: 18
- **COMPOSED_PATCHABLE_TEXT**: 32
- **COMPOSED_TEXT_CLOSED_XML_REVIEW**: 69
- **DOWNLOAD_FAILED**: 5

## Final static gates

- **CODE_UI_BLOCKER**: 1
- **CODE_UI_REVIEW**: 17
- **DOWNLOAD_RETRY_REQUIRED**: 5
- **HARD_DEPENDENCY_GAP**: 1
- **STATIC_CLOSED**: 92
- **SUB_TEXT_REVIEW**: 24
- **TEXT_GAP**: 31
- **VERSION_RUNTIME_GATE**: 20

## Effective compatibility gates

- **CLOSED_RUNTIME_PROVEN**: 1
- **CODE_UI_BLOCKER**: 1
- **CODE_UI_REVIEW**: 17
- **DOWNLOAD_RETRY_REQUIRED**: 5
- **HARD_DEPENDENCY_GAP**: 1
- **HOLD_RUNTIME_BLOCKED**: 1
- **STATIC_CLOSED**: 92
- **SUB_TEXT_REVIEW**: 24
- **TEXT_GAP**: 30
- **VERSION_RUNTIME_GATE**: 19

- Legacy-version headers requiring runtime gate: **50**
- Mandatory filelist dependency roots with unavailable dependencies: **1**
- Mandatory filelist dependency cycles: **0**
- External Steam required-item IDs not present/available in this audit set: **18**
- Pure-text patch candidates: **32**
- Potential hard-coded Lua/C# UI literals: **436**
- Finalized MAIN/OPTIONAL/EXPERIMENTAL roots in this audit: **72**
- Unresolved finalized roots: **43**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
