# Military economy decisions V1

The report is generated from current package store-price and fabrication/deconstruction definitions; it is not inferred from Workshop descriptions.

## Package density
- **EA**: items 424; store rows 1371; fabricable 258; deconstructable 288; named stores city, merchantarmory, merchantcity, merchantclown, merchantengineering, merchantmedical, merchantmilitary, merchantmine, merchantoutpost, merchantresearch, military, mine, outpost, research.
- **SAFS**: items 51; store rows 170; fabricable 32; deconstructable 33; named stores merchantcity, merchantclown, merchanthusk, merchantmilitary, merchantmine, merchantoutpost, merchantresearch.
- **ADVANCED_ARMOR**: items 38; store rows 38; fabricable 24; deconstructable 5; named stores merchantarmory, merchantcity, merchantengineering, merchantmilitary, merchantoutpost, merchantresearch.
- **SSPARKY**: items 119; store rows 237; fabricable 38; deconstructable 38; named stores merchantarmory, merchantcity, merchantmilitary, merchantmine, merchantoutpost, merchantresearch.
- **AMMO_STORAGE**: items 7; store rows 0; fabricable 0; deconstructable 0; named stores none/implicit.
- **FFE**: items 112; store rows 428; fabricable 64; deconstructable 80; named stores merchantarmory, merchantcity, merchantengineering, merchanthusk, merchantmilitary, merchantmine, merchantoutpost, merchantresearch, merchanttutorial.
- **TIDE**: items 117; store rows 509; fabricable 90; deconstructable 84; named stores merchantarmory, merchantcity, merchantengineering, merchantmedical, merchantmilitary, merchantmine, merchantoutpost, merchantresearch.

## Shared named-store integration
- `merchantarmory`: EA, ADVANCED_ARMOR, SSPARKY, FFE, TIDE
- `merchantcity`: EA, SAFS, ADVANCED_ARMOR, SSPARKY, FFE, TIDE
- `merchantclown`: EA, SAFS
- `merchantengineering`: EA, ADVANCED_ARMOR, FFE, TIDE
- `merchanthusk`: SAFS, FFE
- `merchantmedical`: EA, TIDE
- `merchantmilitary`: EA, SAFS, ADVANCED_ARMOR, SSPARKY, FFE, TIDE
- `merchantmine`: EA, SAFS, SSPARKY, FFE, TIDE
- `merchantoutpost`: EA, SAFS, ADVANCED_ARMOR, SSPARKY, FFE, TIDE
- `merchantresearch`: EA, SAFS, ADVANCED_ARMOR, SSPARKY, FFE, TIDE

## Decision rules
- Shared store identifiers are integration/economy-touch evidence, not an automatic conflict.
- MAIN keeps EA as the baseline military economy and uses SAFS/Ssparky/Ammo Storage/AdvancedArmor for distinct mechanics rather than another full vendor ecosystem.
- FFE is allowed to integrate deeply with EA because it is an EA-native extension.
- Tidebreaker remains optional even when technically clean because it adds another high-end arsenal and therefore changes progression/economy density.
- DSW, Ursa and other broad armories are not stacked merely to increase weapon count; their marginal content must justify vendor/crafting saturation and language/balance costs.
- BetterFabricatorUI is preferred as support because larger catalogs increase search/filter burden without requiring another gameplay economy layer.
