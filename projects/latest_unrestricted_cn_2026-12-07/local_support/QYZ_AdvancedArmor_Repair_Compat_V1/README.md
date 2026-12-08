# QYZ AdvancedArmor Repair Compat V1

Purpose: narrow compatibility shim for AdvancedArmor 5.0.4ac on Barotrauma 1.15.34.1.

Observed upstream issue:
- real round-start reports missing recipe ingredient tags `advancedarmorrepair_standard`, `advancedarmorrepair_diving`, and `advancedarmorrepair_exosuit`;
- the same three errors reproduce with AdvancedArmor alone, so they are not caused by SAFS, EA, FFE/Tide or fleet content;
- AdvancedArmor's XML itself names vanilla `bodyarmor`, `divingsuit`, and `exosuit` as the default items for those three missing-tag requirements.

This shim does only one thing at content-load completion:
- add `advancedarmorrepair_standard` to `bodyarmor`;
- add `advancedarmorrepair_diving` to `divingsuit`;
- add `advancedarmorrepair_exosuit` to `exosuit`.

It does not change protection, durability, prices, fabrication costs, sprites, inventories or damage values.

Status: test-only until the four-profile real-round regression proves the three upstream recipe errors disappear without new material errors.
