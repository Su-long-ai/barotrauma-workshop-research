# Localization / version / dependency closure

Generated: 2026-12-07T17:33:24.777957+00:00
Audited targets: **115**

## Chinese closure states

- **CLOSED**: 31
- **CODE_UI_BLOCKER**: 16
- **DOWNLOAD_FAILED**: 8
- **LOW_TEXT_OK**: 20
- **PATCHABLE_TEXT**: 26
- **REVIEW**: 14

## Composed root + explicit support states

- **COMPOSED_CLOSED**: 34
- **COMPOSED_CODE_UI_REVIEW**: 9
- **COMPOSED_PATCHABLE_TEXT**: 15
- **COMPOSED_TEXT_CLOSED_XML_REVIEW**: 36
- **DOWNLOAD_FAILED**: 4

## Final static gates

- **CODE_UI_REVIEW**: 9
- **DOWNLOAD_RETRY_REQUIRED**: 4
- **HARD_DEPENDENCY_GAP**: 1
- **STATIC_CLOSED**: 45
- **SUB_TEXT_REVIEW**: 13
- **TEXT_GAP**: 15
- **VERSION_RUNTIME_GATE**: 11

- Legacy-version headers requiring runtime gate: **26**
- Mandatory filelist dependency roots with unavailable dependencies: **1**
- Mandatory filelist dependency cycles: **0**
- External Steam required-item IDs not present/available in this audit set: **11**
- Pure-text patch candidates: **15**
- Potential hard-coded Lua/C# UI literals: **235**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
