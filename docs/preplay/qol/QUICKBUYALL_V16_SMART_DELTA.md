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

### 1. Pre-mission route + operational-stress forecast

Shopping commonly happens **before** mission acceptance, so mission state is not a primary input.

Primary forecast inputs:

1. **Route/environment risk (55%)**
   - if a destination/connection is already selected, use `Map.SelectedConnection.Difficulty / 100`;
   - otherwise inspect currently reachable, unlocked connections from `Map.CurrentLocation` and use a conservative upper-middle estimate (target: ~75th percentile);
   - fall back to current `LevelData.Difficulty / 100` when no useful route set exists;
   - the local adapter may add bounded environmental pressure for known route flags such as `HasHuntingGrounds`, but must keep the final route risk in 0..1.

2. **Recent operational stress (35%)**
   - use richer round telemetry if v1.5/local integration can obtain it safely;
   - always retain a no-new-telemetry fallback derived from data v1.5 already owns:
     learned average consumption, recent peak consumption and near-empty frequency;
   - emphasize critical, medical and ammunition pressure; tools count less; unrelated materials count very little.

3. **Mission hint (10%, optional)**
   - only use when a mission selection is already known at shopping time;
   - absence of a mission must not make the planner under-supply.

Composite:
`forecastRisk = clamp(routeRisk*0.55 + recentOperationalStress*0.35 + optionalMissionRisk*0.10)`

The forecast remains a multiplier/priority signal, not a replacement for learned demand:
- medical target boost up to about +55% at maximum forecast;
- ammunition target boost up to about +75%;
- critical repair/fuel target boost up to about +20%;
- no automatic expansion of unrelated materials;
- manual targets remain authoritative and are not rewritten by the forecast.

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
6. route/history forecast relevance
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
5. high-risk route or recent operational stress increases relevant medical/ammo demand before mission acceptance; optional mission hints remain secondary;
6. bloated inventory suppresses novel/low-priority purchases;
7. installed ship ammo loaders cause compatible ammunition to outrank unrelated modded ammo;
8. insufficient funds still purchase the highest-priority subset;
9. state file survives restart;
10. keep v1.5 DLL/config available for rollback.

