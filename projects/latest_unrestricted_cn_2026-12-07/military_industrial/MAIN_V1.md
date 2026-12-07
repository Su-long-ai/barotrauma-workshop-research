# Military MAIN V1

## Recommended military core

`QYZ_TEST_MIL_MAIN_COMPOSED_V1.xml`

1. LuaCsForBarotrauma — runtime required by AdvancedArmor.
2. QYZ EA CN Delta 1.45 — project-local Chinese closure layer.
3. Enhanced Armaments 完全汉化 — upstream/community EA Chinese layer.
4. Enhanced Armaments — handheld arsenal / ammunition / baseline military economy.
5. S.A.F.S — exosuit, repairable armor and powered infantry niche.
6. 先进装甲 AdvancedArmor — replaceable/destructible armor durability system.
7. Ssparky's Gunnery — submarine turret / heavy gunnery expansion.
8. Ammo Storage — ammunition logistics/storage layer.

BetterFabricatorUI remains **MAIN support** but is kept outside the military runtime core because it belongs to the client/QOL layer.

## Why this composition wins

- **639 unique top-level Item IDs** across EA + SAFS + AdvancedArmor + Ssparky + Ammo Storage.
- **0 cross-package duplicate Item IDs**.
- **0 cross-package shared concrete Override targets**.
- Current Windows Barotrauma Dedicated Server **1.15.34.1** reaches `Server started` with the full composed profile.
- Strict runtime scan reports **0 material errors**.
- LuaCs loads and enters running state.
- The non-EA additions have no material Chinese-specific localization deficit relative to their own English packages; uncovered IDs are overwhelmingly helpers/wreck variants/hidden durability internals.
- Functional overlap is controlled: EA = handheld baseline, SAFS = exosuit niche, AdvancedArmor = armor mechanics, Ssparky = ship gunnery, Ammo Storage = logistics.

## Known non-blocking warning

EA emits an existing warning around the `smgmagazinedepletedfuel` item variant inheriting fabrication requirements. The full profile still starts successfully, but the warning is being investigated as a manufacturing-chain cleanup item rather than ignored.

## What is deliberately not in MAIN

- Tidebreaker: technically clean and runtime-proven, but current CN replacement only covers 44/117 current items.
- FFE: technically clean EA-native extension, but native CN covers only 38/112 and current EA CN patch adds 0/112.
- Deep sea Warfare: technically clean and runtime-proven, but current CN patch covers 248/445 and still misses visible equipment.
- Anomalous Artefacts: technically clean/runtime-proven but current EA CN patch covers 0/235 current IDs.
- DDA: VCE binary-incompatible with current 1.15.34.1 and DDA has broad job/world overrides.
- Animated Arms: startup-compatible but 2,842 direct Override targets make it a systemic combat layer.
- Unusual Guns: 44 exact shared EA Override targets.
- Ursa/PolyCorp/VGM: technically loadable but lose on Chinese/balance/semantic-overlap value versus MAIN.

## Remaining client-only acceptance

The following are not asserted by headless server testing:
- AdvancedArmor ballistic feel/durability pacing;
- Ssparky turret balance, visuals and submarine hardpoint fit;
- Ammo Storage physical rack placement / long-campaign upgrade behavior;
- aggregate campaign economy pacing.

Those are client/gameplay acceptance gates, not unresolved static/runtime compatibility failures.
