# QuickBuyAll v1.6 smart delta

## Scope

Upgrade the existing local-only `LocalMods\QuickBuyAll` implementation in place. Do **not** create a second SmartBuy/QuickBuy package and do not add anything to the Steam collection.

Preserve all proven v1.5 behavior:
- F8 / `buyallstation` / `buyall`
- `buyallstore`
- `buystatus`
- `buyprofile`
- manual target overrides
- persisted `smart_stock_state.json`
- EMA-smoothed consumption learning
- recent-peak demand and near-empty pressure
- anomaly protection for submarine changes / bulk cleanup
- repeated-buy protection when inventory did not decline
- two-tier survival-first purchasing
- cross-store cheapest-offer selection
- insufficient-funds priority truncation
- absolute item cap 6500
- managed-purchase cap 3500
- learned-target cap 1200
- manual-target cap 2500

## v1.6 additions

### 1. Route-independent preparedness risk

Shopping happens before mission acceptance and before a route is selected, so the smart buyer must not depend on either of them.

Keep v1.5's learned/manual `ExistingTarget` as the primary demand signal. Add only a bounded secondary environment signal that is available at the current station:

- read all outgoing connections from `GameMain.GameSession.Map.CurrentLocation.Connections`;
- read each connection's `LevelData.Difficulty`;
- compute `EnvironmentRisk = clamp01((0.70 * averageDifficulty + 0.30 * maximumDifficulty) / 100)`;
- if no outgoing connection is available, use 0;
- do not inspect a selected mission;
- do not require `Map.SelectedLocation` or any chosen route.

Use the signal only as a preparedness modifier:
- medical target boost up to about +30%;
- ammunition target boost up to about +40%;
- critical repair/fuel target boost up to about +15%;
- no automatic expansion of unrelated materials.

This keeps real consumption history dominant while still carrying a modest reserve when the surrounding map is generally dangerous.

### 2. Inventory-bloat pressure

Count the same whole-ship/crew/pending-delivery inventory already used by QuickBuyAll.

Suggested pressure curve:
- <=700 managed owned items: 0
- >700: smoothly increase
- cap pressure at 0.60

Effects:
- never suppress critical survival or medical stock
- progressively reduce low-priority utility/material/ammo overstock
- at pressure >=0.25, do not introduce new material types and allow at most one novel ammo type
- retain existing absolute and managed caps as hard backstops

This is specifically meant to prevent the campaign from slowly accumulating thousands of unnecessary entities.

### 3. Installed-equipment compatibility

Before buying a *new* ammo/consumable type, inspect installed submarine equipment.

Useful current game API:
- `Submarine.MainSub.GetItems(true)`
- `Item.GetComponent<ItemContainer>()`
- `ItemContainer.ContainableItemIdentifiers`
- `ItemContainer.CanBeContained(ItemPrefab)`

Prefer shop items that are accepted by an installed restrictive container/loader. This naturally favors ammunition/fuel/consumables the current submarine can actually use, including modded equipment, without a hand-maintained ID list.

Rules:
- already-owned/learned item types keep their historical demand signal
- new ammo types should strongly prefer installed-equipment matches
- if no compatible novel ammo exists, allow at most one conservative fallback in Standard/Combat
- never buy every new modded ammo/material type merely because it exists in the store

### 4. Profiles remain one-click

Map the existing profile mechanism to three intent levels rather than adding another UI package:

- Quick / 急需: survival and repair deficits first; reserve ~60% cash
- Standard / 标准: normal adaptive resupply; reserve ~30% cash
- Combat / 战备: higher medical/ammo safety stock; reserve ~10% cash

Keep F8 one-click behavior. Do not force a preview/confirmation step unless the existing QuickBuyAll already exposes one.

### 5. Price and scarcity ranking

Keep the existing cheapest-offer cross-store behavior.

Within the same deficit class, rank by:
1. critical survival shortage
2. installed-equipment match
3. shortage ratio
4. learned average/peak consumption
5. near-empty frequency
6. route-independent environment-risk relevance
7. sale/price advantage
8. low novelty / low inventory-bloat cost

### 6. Fail-closed behavior

On API drift or ambiguous classification:
- preserve the existing v1.5 purchase path
- skip the new heuristic rather than blocking all purchasing
- never modify campaign money directly
- never bypass store stock, unlock, reputation, permission, or vanilla purchase checks

## Acceptance

Before making v1.6 active:
1. compile with zero errors;
2. existing v1.5 commands remain callable;
3. repeated F8 without consumption does not inflate targets;
4. current-stock deficits are bought, surplus items are not;
5. a high-risk current-location neighborhood modestly increases relevant medical/ammo preparedness without any selected mission/route and still respects caps/budget;
6. bloated inventory suppresses novel/low-priority purchases;
7. installed ship ammo loaders cause compatible ammunition to outrank unrelated modded ammo;
8. insufficient funds still purchase the highest-priority subset;
9. state file survives restart;
10. keep v1.5 DLL/config available for rollback.

