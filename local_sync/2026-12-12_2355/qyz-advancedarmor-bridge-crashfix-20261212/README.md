# QYZ AdvancedArmor Repair Tag Bridge 1.15.34.1

Narrow compatibility layer for AdvancedArmor 5.0.4ac on Barotrauma 1.15.34.1.

Observed current-package defect at real round start:
- `advancedarmor_repair_armor_job` requires tag `advancedarmorrepair_standard`;
- `advancedarmor_repair_diving_job` requires tag `advancedarmorrepair_diving`;
- `advancedarmor_repair_exosuit_job` requires tag `advancedarmorrepair_exosuit`;
- the current package provides no matching prefab for those three tags, so Barotrauma skips the three fabrication recipes.

This bridge changes no prices, damage, armor values, recipe costs or item identifiers. After content loading it only adds:
- `advancedarmorrepair_standard` to the vanilla `bodyarmor` default item;
- `advancedarmorrepair_diving` to prefabs tagged `deepdiving` but not `deepdivinglarge`;
- `advancedarmorrepair_exosuit` to prefabs tagged `deepdivinglarge`.

The last two rules mirror AdvancedArmor's own runtime classification, including SAFS exosuits. The package is intended to be enabled only with AdvancedArmor and is guarded by round-start CI evidence.
