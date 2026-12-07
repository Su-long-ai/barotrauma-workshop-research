# Military localization audit V1 — 2026-12-08

Evidence: GitHub Actions run **47881011562**, current Workshop payloads.

This pass only counts standard Barotrauma text-key XML roots. A zero count is **not** a language PASS: it means the package keeps visible strings outside the standard Text-key surface and requires definition/literal inspection.

| Package | Current metadata | Standard English keys | Simplified-Chinese keys | Decision |
|---|---|---:|---:|---|
| S.A.F.S 3341377109 | mod 1.0.61; manifest game 1.13.4.0 | 55 | **55** | **CN gate PASS** on current text-key parity; runtime pair with EA already PASS |
| EA Fuel for the Fire Expansion 2976013863 | 1.6.12 / 1.15.34.1 | 262 | **78** | **CN gate OPEN**; current built-in Simplified Chinese is partial on standard key surface |
| Tidebreaker Arsenals 3516482057 | 1.0.59 / 1.15.34.1 | 0 detected | 0 detected | Non-standard/definition-level visible text; requires literal audit |
| Tidebreaker Arsenals CN 3676125725 | replacement manifest says 1.0.45 / 1.12.7.0 and declares main Workshop ID | 0 detected | 0 detected | **Do not treat as current patch**; it is a stale full-replacement line until definition drift is quantified |
| Deep sea Warfare 3147664299 | 1.1.39 / 1.15.34.1 | 0 detected | 0 detected | Non-standard/definition-level visible text; language gate remains open |

## Important interpretation

- SAFS is now closed on the standard Chinese text surface, in addition to its isolated and EA-pair runtime passes.
- FFE is **not ready for Chinese-first MAIN** despite strong runtime/content value; 78/262 standard-key coverage requires a delta or upstream closure.
- Tidebreaker remains an evidence-backed OPTIONAL military package, but the available Chinese replacement must not silently replace the current 1.0.59 root because its own manifest is on the older 1.0.45 / 1.12.7.0 line.
- Deep sea Warfare remains a high-value OPTIONAL research frontier; the absence of standard Text roots means visible item/recipe/UI literals need direct definition scanning.

Follow-up workflow: `integration_military_visible_text.yml` quantifies Tidebreaker replacement ID drift and direct visible literals for Tidebreaker, Deep sea Warfare and FFE.
