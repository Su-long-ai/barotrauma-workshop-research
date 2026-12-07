# MAIN composed Simplified-Chinese audit V1

Profile under test: `QYZ_TEST_MIL_MAIN_COMPOSED_V1.xml`

## Enhanced Armaments
EA uses the existing project translation stack (`Enhanced Armaments完全汉化` plus `QYZ EA CN Delta 1.45`). The current standalone Workshop translation directly covers 367/424 current item IDs by name or description; the remaining raw IDs are dominated by projectiles/effects/helper prefabs, and the project-local delta is retained because prior closure work already addressed the visible remainder.

## S.A.F.S
- Simplified Chinese: 33 names / 22 descriptions / 22 both across 51 top-level prefabs.
- English: exactly the same 33 / 22 / 22.
- The 18 IDs lacking direct localization are identical in English and Chinese: ammo/effect/sound/helper identifiers such as `exovulcan_spinningsound`, `sonic_wave`, `Throw`, etc.

Conclusion: no Chinese-specific item-text deficit detected.

## AdvancedArmor
- Simplified Chinese: 33/38 names+descriptions.
- English: exactly 33/38.
- The only five uncovered IDs are `advancedarmor_hidden_durability_*` helpers.

Conclusion: visible armor definitions have Chinese parity.

## Ssparky's Gunnery
- Simplified Chinese: 89/119 names+descriptions.
- English: 88/119.
- The uncovered set is overwhelmingly wrecked loaders/racks, wrecked variants, blueprints and internal helpers; Chinese actually covers one current item that English does not.

Conclusion: no evidence of a Chinese-specific deficit in normal player-facing gunnery content.

## Ammo Storage
- Simplified Chinese: 6/7 names+descriptions.
- English: exactly 6/7.
- The only uncovered ID in both languages is `railgunshellshelf`.

Conclusion: Chinese parity with English.

## Overall
For the composed MAIN candidate (EA + SAFS + AdvancedArmor + Ssparky + Ammo Storage), the non-EA packages show **no material Chinese-specific localization deficit relative to their own English localization**. This is materially stronger than the optional Tide/FFE/DSW/Anomalous routes, whose current Chinese layers are demonstrably incomplete.
