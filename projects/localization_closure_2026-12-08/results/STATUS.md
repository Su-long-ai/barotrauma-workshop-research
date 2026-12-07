# Localization / version / dependency closure

Generated: 2026-12-07T17:27:26.538923+00:00
Audited targets: **119**

## Chinese closure states

- **CLOSED**: 34
- **CODE_UI_BLOCKER**: 17
- **DOWNLOAD_FAILED**: 1
- **LOW_TEXT_OK**: 22
- **PATCHABLE_TEXT**: 27
- **REVIEW**: 18

## Composed root + explicit support states

- **COMPOSED_CLOSED**: 36
- **COMPOSED_CODE_UI_REVIEW**: 10
- **COMPOSED_PATCHABLE_TEXT**: 18
- **COMPOSED_TEXT_CLOSED_XML_REVIEW**: 38

## Final static gates

- **CODE_UI_BLOCKER**: 1
- **CODE_UI_REVIEW**: 9
- **STATIC_CLOSED**: 45
- **SUB_TEXT_REVIEW**: 16
- **TEXT_GAP**: 18
- **VERSION_RUNTIME_GATE**: 13

- Legacy-version headers requiring runtime gate: **33**
- Mandatory filelist dependency roots with unavailable dependencies: **0**
- Mandatory filelist dependency cycles: **0**
- External Steam required-item IDs not present/available in this audit set: **10**
- Pure-text patch candidates: **18**
- Potential hard-coded Lua/C# UI literals: **279**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
