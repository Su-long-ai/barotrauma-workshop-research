# Localization / version / dependency closure

Generated: 2026-12-07T17:13:44.772299+00:00
Audited targets: **97**

## Chinese closure states

- **CLOSED**: 23
- **CODE_UI_BLOCKER**: 15
- **DOWNLOAD_FAILED**: 1
- **LOW_TEXT_OK**: 16
- **PATCHABLE_TEXT**: 25
- **REVIEW**: 17

## Composed root + WITH_ROOT states

- **COMPOSED_CLOSED**: 20
- **COMPOSED_CODE_UI_REVIEW**: 14
- **COMPOSED_PATCHABLE_TEXT**: 25
- **COMPOSED_TEXT_CLOSED_XML_REVIEW**: 22

- Version-drift declarations vs 1.15.34.1: **46**
- External Steam required-item IDs not present in this audit set: **11**
- Pure-text patch candidates: **25**
- Potential hard-coded Lua/C# UI literals: **233**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
