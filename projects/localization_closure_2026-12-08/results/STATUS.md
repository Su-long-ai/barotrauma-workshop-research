# Localization / version / dependency closure

Generated: 2026-12-07T17:21:55.777052+00:00
Audited targets: **119**

## Chinese closure states

- **CLOSED**: 27
- **CODE_UI_BLOCKER**: 17
- **DOWNLOAD_FAILED**: 6
- **LOW_TEXT_OK**: 21
- **PATCHABLE_TEXT**: 25
- **REVIEW**: 23

## Composed root + WITH_ROOT states

- **COMPOSED_CLOSED**: 28
- **COMPOSED_CODE_UI_REVIEW**: 16
- **COMPOSED_PATCHABLE_TEXT**: 24
- **COMPOSED_TEXT_CLOSED_XML_REVIEW**: 30
- **DOWNLOAD_FAILED**: 4

- Version-drift declarations vs 1.15.34.1: **50**
- External Steam required-item IDs not present in this audit set: **11**
- Pure-text patch candidates: **24**
- Potential hard-coded Lua/C# UI literals: **279**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
