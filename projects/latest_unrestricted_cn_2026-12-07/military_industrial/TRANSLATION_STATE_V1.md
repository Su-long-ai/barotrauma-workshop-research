# Military translation state V1

All counts below are tied to current Workshop payloads and current item identifiers, not to Workshop descriptions.

## MAIN V1
Enhanced Armaments + S.A.F.S + AdvancedArmor + Ssparky's Gunnery + Ammo Storage is Chinese-ready at the current visible-item level. The non-EA additions have no material Chinese-specific deficit relative to their own English localization; EA retains the existing community patch + QYZ EA CN Delta 1.45 closure chain.

## FFE
Target: Enhanced Armaments Fuel for the Fire Expansion 1.6.12 / game 1.15.34.1.

Before local work:
- 112 current items.
- 109 items expose English display text.
- 71 English-visible items lacked current Chinese names and/or descriptions.
- Native FFE Chinese both-name-and-description coverage was only 38/112.
- The existing EA Chinese patch added 0/112 FFE current-ID coverage.

Local solution:
- `QYZ FFE CN Delta 1.6.12`
- Text-only; no gameplay definitions.
- Static current-item closure: **0 English-visible items missing Chinese**.
- Runtime with EA + current FFE is a separate gate; do not infer runtime from the text closure alone.

## Tidebreaker
Target: Tidebreaker Arsenals 1.0.59 / game 1.15.34.1.

Before local work:
- 117 current items.
- 98 items expose English display text.
- The old CN replacement embeds 1.0.45 / game 1.12.7.0 metadata.
- It left 56 current English-visible items untranslated.

Local solution:
- `QYZ Tidebreaker CN Delta 1.0.59`
- Does not depend on the stale replacement package.
- Reuses only old translated strings whose IDs still exist in the current main package, then supplies translations for the 56 current gaps.
- Produces a text-only layer directly over current Tidebreaker.
- Static current-item closure: **0 English-visible items missing Chinese**.
- Runtime with EA + current Tidebreaker is a separate gate.

## Deep sea Warfare
Target: 1.1.39 / game 1.15.34.1.

- 445 current items.
- 349 expose English display text.
- Chinese patch 3392359709 covers a substantial older/current subset, but **101 current English-visible items remain missing Chinese**.
- Missing visible content includes real weapons/equipment, not only helper prefabs.
- EA+DSW runtime already passes and exact EA Item/Override collision is 0/0.

Decision: HOLD_CN / OPTIONAL_ENGLISH. Do not spend translation effort ahead of FFE/Tide because DSW overlaps more heavily with the already-complete handheld arsenal role.

## Anomalous Artefacts
- 235 current items.
- EA+Anomalous runtime passes; exact EA Item/Override collision 0/0.
- Current EA Chinese patch contributes 0/235 direct current-ID coverage.

Decision: OPTIONAL_SCOPE_CN_GATE. It is also broader world/anomaly content, so its translation belongs after the core military route.

## Priority order
1. Keep MAIN V1 as the Chinese-safe default.
2. Validate FFE local CN delta runtime; if clean, promote FFE to OPTIONAL_HIGH_VALUE.
3. Validate Tidebreaker local CN delta runtime; if clean, promote Tide to OPTIONAL_HIGH_VALUE.
4. Validate the full MAIN + FFE + Tide composition.
5. Only then consider a DSW translation delta; its incremental value is lower because the current stack already has large handheld/high-end weapon breadth.
