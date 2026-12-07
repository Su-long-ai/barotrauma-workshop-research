# Localization / version / dependency closure

Generated: 2026-12-07T17:07:10.391990+00:00
Audited targets: **88**

## Chinese closure states

- **CLOSED**: 21
- **CODE_UI_BLOCKER**: 24
- **LOW_TEXT_OK**: 10
- **PATCHABLE_TEXT**: 19
- **REVIEW**: 14

- Version-drift declarations vs 1.15.34.1: **39**
- External Steam required-item IDs not present in this audit set: **0**
- Pure-text patch candidates: **19**
- Potential hard-coded Lua/C# UI literals: **1190**

The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.
