# Military visible-text / replacement drift V1 — 2026-12-08

Evidence: GitHub Actions run **47881473251** against current Workshop payloads.

## Tidebreaker Arsenals

Current main package:
- Workshop 3516482057
- modversion **1.0.59**
- gameversion **1.15.34.1**
- 184 definition identifiers
- 474 candidate player-visible literals
- 465 English-like literals
- 0 CJK literals

Available Chinese replacement:
- Workshop 3676125725
- manifest identifies itself as Tidebreaker Arsenals CN but declares the main Workshop ID
- modversion **1.0.45**
- gameversion **1.12.7.0**
- 117 definition identifiers
- 312 candidate visible literals
- 112 CJK literals

Definition drift:
- current IDs: **184**
- CN replacement IDs: **117**
- intersection: **95**
- current IDs missing in CN replacement: **89**
- stale/extra IDs in CN replacement: **22**
- common definitions whose visible fields changed: **48**

### Decision

The old CN package must **not** replace the current 1.0.59 package. It is a stale full-replacement line, not a safe current translation overlay.

Tidebreaker remains **OPTIONAL_PROMOTED / CN_GATE_OPEN**. A current-source delta should:
1. reuse translations only where identifier + visible-field semantics still match;
2. re-review the 48 changed common definitions;
3. translate the 89 current definitions absent from the old package;
4. avoid copying old gameplay definitions into the current package.

## Deep sea Warfare

Current package:
- Workshop 3147664299
- modversion **1.1.39**
- gameversion **1.15.34.1**
- 564 definition identifiers
- 1120 candidate visible literals
- **1086 English-like**
- **0 CJK**

### Decision

Deep sea Warfare is structurally/runtime-interesting but **fails the Chinese-first language gate in its current root**. It stays OPTIONAL_RESEARCH / CN_GATE_OPEN until a current-source translation layer is produced.

## FFE

Current package:
- Workshop 2976013863
- modversion 1.6.12 / game 1.15.34.1
- standard Text-key audit: 262 English keys vs 78 Simplified-Chinese keys
- definition-literal audit: 329 definitions, 401 English-like visible candidates, 0 direct CJK literals in those definition fields.

FFE therefore remains a **high-value MAIN-extension candidate with CN gate open**, not yet a default Chinese-first promotion.

## SAFS

Separate current-key audit already proves **55/55 English ↔ Simplified-Chinese key parity**. SAFS remains the military extension with the cleanest Chinese closure.
