# Localization / version / dependency closure

Generated: 2026-12-07T17:17:27.607183+00:00
Audited targets: **108**

## Chinese closure states

- **CLOSED**: 25
- **CODE_UI_BLOCKER**: 17
- **DOWNLOAD_FAILED**: 1
- **LOW_TEXT_OK**: 17
- **PATCHABLE_TEXT**: 26
- **REVIEW**: 22

## Composed root + WITH_ROOT states

- **COMPOSED_CLOSED**: 21
- **COMPOSED_CODE_UI_REVIEW**: 16
- **COMPOSED_PATCHABLE_TEXT**: 28
- **COMPOSED_TEXT_CLOSED_XML_REVIEW**: 27

- Version-drift declarations vs 1.15.34.1: **54**
- External Steam required-item IDs not present in this audit set: **10**
- Pure-text patch candidates: **28**
- Potential hard-coded Lua/C# UI literals: **279**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
