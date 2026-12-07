# SAFS + AdvancedArmor Hardening V1

Status: 2026-12-08

## Proven compatibility

- The composed MAIN profile already passes strict current 1.15.34.1 Windows Dedicated Server startup with SAFS and AdvancedArmor enabled together.
- SAFS exposes 11 wearable suit variants. The suit prefabs are `OuterClothes` and carry both `deepdiving` and `deepdivinglarge` tags.
- AdvancedArmor server IL explicitly tests wearable/item objects for `deepdiving` and `deepdivinglarge`.
- AdvancedArmor normalizes `deepdivinglarge` to its `exosuit` category.
- Its exosuit category has dedicated hidden durability, repair patch, repair job and MW/AIS transfer-curve logic.
- Therefore SAFS is not merely co-loadable with AdvancedArmor: its current tags enter AdvancedArmor's supported deep-diving / exosuit classification path.

Evidence:
- `hardening/safs_armor_interop_v1/RESULT.json`
- `hardening/safs_armor_il_probe_v1/RESULT.json`

## XML boundary

SAFS does not directly enumerate AdvancedArmor plate identifiers in its own internal containers. Its internal slots are for oxygen, reactor fuel, ammo/crates and related support items. Interoperation is driven by AdvancedArmor classifying the SAFS wearable itself, not by SAFS explicitly containing an armor plate ID.

## Economy / progression

SAFS is an expensive side-equipment layer rather than an early cheap power spike:
- 51 audited items.
- 160 fabrication edges, all consuming shared/common materials rather than a closed SAFS-only production tree.
- store coverage 34/51.
- weapon-like / powered-equipment price median about 3150, P90 about 5145, max 5250; major suit variants are around 6000 base price.

## Remaining client-only gate

No further server/API compatibility blocker is known. Remaining acceptance is deliberately limited to:
1. wear/animation and sprite fit,
2. AdvancedArmor durability/repair feedback visibility on SAFS,
3. actual protection/weight/handling feel in play,
4. any UI presentation mismatch.

These are gameplay/visual acceptance checks; they no longer block the technical military composition.
