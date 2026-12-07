# Military dependencies / repair / upgrade map V1

## MAIN V1

### Enhanced Armaments
Role: handheld weapon/ammunition baseline and military crafting/economy backbone.

- No DDA-style external framework dependency.
- Carries the broadest fabrication/ammunition chain in MAIN.
- Existing local Chinese chain: community EA Chinese package + QYZ EA CN Delta 1.45.
- One known non-blocking fabrication inheritance warning exists on `smgmagazinedepletedfuel`; exact source and a non-active minimal fix proposal are recorded separately.

### S.A.F.S
Role: powered infantry / exosuit layer.

- No Lua/C# framework in the current package.
- 51 top-level items.
- 11 items expose `Repairable` components; 6 expose `Upgrade` components.
- This makes SAFS the clearest MAIN contributor to explicit equipment maintenance/repair behavior rather than simply adding more armor prefabs.
- Current 1.15.34.1 isolated and EA-pair server startup passes.

### AdvancedArmor
Role: armor durability / replacement mechanics.

- Exact package gameversion 1.15.34.1.
- Uses managed client/server/core DLLs; MAIN runtime therefore includes LuaCsForBarotrauma as the script/plugin host used by this route.
- 38 current armor definitions; no direct XML Override target collision with EA or SAFS.
- Its most important mechanics are implemented dynamically, so XML-only collision counts are not enough; EA+SAFS+AdvancedArmor and the full MAIN composition both pass current server startup.
- Client ballistic and durability feel remains a gameplay acceptance gate.

### Ssparky's Gunnery
Role: submarine turret / heavy-gunnery layer.

- 119 items, 89 weapon-like, 72 ammo-like.
- No Lua/C# and no concrete Override targets.
- 17 items expose Repairable components; 25 expose Upgrade components.
- EA and EK Remastered runtime routes both pass.
- This is why it beats another broad handheld-armory pack as the MAIN gunnery expansion: it fills a different system slot.

### Ammo Storage
Role: ammunition logistics.

- Seven focused storage/logistics items.
- No systemic weapon-definition ownership.
- Exact EA Item-ID and Override overlap is zero; EA pair runtime passes.
- Client/editor rack geometry and long-campaign submarine-upgrade behavior remain physical/gameplay gates.

## MAIN support

### BetterFabricatorUI
- Client/QOL support rather than military gameplay content.
- No armament Item/Override surface.
- Uses DLLs and includes Simplified Chinese.
- Preferred over stacking multiple fabricator UI mods because the major military packs already create very large crafting catalogs.

## OPTIONAL expansion dependencies

### Enhanced Armaments Fuel for the Fire Expansion
- Semantically depends on Enhanced Armaments and is designed as its native extension.
- Load order remains FFE above EA.
- It intentionally shares three Job Override targets with EA (Captain, Engineer, Mechanic); these are treated as the expected extension relationship rather than an accidental third-party collision.
- Current 1.15.34.1 EA+FFE runtime already passes.
- QYZ FFE CN Delta 1.6.12 is text-only and statically closes the 71 current visible Chinese gaps.

### Tidebreaker Arsenals
- No EA framework dependency; structurally additive.
- Exact Item-ID/Override collision is zero against EA and against the other MAIN additions checked.
- Isolated, EA-pair and EK-pair runtime already pass.
- QYZ Tidebreaker CN Delta 1.0.59 is text-only and removes the need to use the stale 1.0.45/1.12.7 replacement package.

## HOLD framework dependency

### Deep Diving Armory
- Requires Vanilla_Components_Expanded + GunsmithFramework and extensive Lua integration.
- Current VCE 2.1.0 is binary-incompatible with current 1.15.34.1 server: first unresolved Immutable 9, then `Barotrauma.ItemPrefab.tags` API mismatch after a controlled dependency injection.
- DDA also owns job/location/outpost-generation roots.
- Therefore this is a route-level framework dependency problem, not a missing Item-ID compatibility patch.

## Maintenance principle
A package with zero exact Item/Override collision is not automatically framework-independent. For MAIN/OPTIONAL promotion we separately track:
1. content identifiers and Overrides;
2. declared/implicit framework dependencies;
3. managed/Lua runtime surface;
4. Repairable/Upgrade mechanics;
5. current server startup;
6. client-only behavior where server startup cannot prove the mechanic.
