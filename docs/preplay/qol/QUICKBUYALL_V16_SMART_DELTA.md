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

### 1. Dock-time environment + operational-stress forecast

Shopping happens while docked, before the player normally chooses the departure route and before mission acceptance. Therefore **neither selected route nor selected mission is a normal purchasing input**.

Primary forecast inputs:

1. **Recent operational stress (60%)**
   - use richer round telemetry if v1.5/local integration can obtain it safely;
   - always retain a no-new-telemetry fallback derived from data v1.5 already owns:
     learned average consumption, recent peak consumption and near-empty frequency;
   - emphasize critical, medical and ammunition pressure; tools count less; unrelated materials count very little.

2. **Dock-time departure-environment baseline (40%)**
   - inspect all currently reachable/unlocked outgoing connections from `Map.CurrentLocation.Connections`;
   - use a conservative upper-middle estimate of their difficulties (target: ~75th percentile);
   - blend that with current local/level difficulty;
   - treat reachable Hunting Grounds only as an aggregate fraction of possible exits, never as if the player has chosen that route;
   - fall back to current level difficulty if no outgoing route set is available.

Composite:
`forecastRisk = clamp(recentOperationalStress*0.60 + departureEnvironmentRisk*0.40)`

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

### 4. Durable / non-consumable coverage model

Non-consumables do **not** use the consumable EMA/peak/near-empty target model.

For durable goods the adapter provides:
- `CoverageTarget`: required working coverage from crew/roles/ship safety needs;
- `FixedSpareTarget`: small fixed redundancy;
- `EffectiveOwned`: condition-weighted usable count; raw count is the fallback;
- `DurableLossEma`: slow EMA of confirmed whole-ship losses only.

Target:
`durableTarget = coverage + boundedFixedSpare + min(3, ceil(lossEma*2))`

Rules:
- if no explicit coverage exists, auto target is **0**; stale consumable-learning targets are ignored;
- manual target remains authoritative;
- environment/combat forecast does not inflate durable quantities;
- extreme inventory bloat may remove optional fixed spares but never required coverage;
- moving an item between crew/cabinets is not a loss;
- empty batteries/oxygen tanks/refillable gear remain durable physical items: charge/fill depletion must not reduce `EffectiveOwned`;
- new/modded durable gear may bypass novelty suppression only when it has an explicit coverage need;
- confirmed durable loss reserve is slow and capped, preventing repeated disappearance from creating runaway stock.

The local adapter can compute `EffectiveOwned` from the game's `Item.ConditionPercentage`; exact condition weighting is a client-integration detail and must be regression-tested before activation.

### 5. Profiles remain one-click

Map the existing profile mechanism to three intent levels rather than adding another UI package:

- Quick / 急需: survival and repair deficits first; reserve ~60% cash
- Standard / 标准: normal adaptive resupply; reserve ~30% cash
- Combat / 战备: higher medical/ammo safety stock; reserve ~10% cash

Keep F8 one-click behavior. Do not force a preview/confirmation step unless the existing QuickBuyAll already exposes one.

### 6. Price and scarcity ranking

Keep the existing cheapest-offer cross-store behavior.

Within the same deficit class, rank by:
1. critical survival shortage
2. installed-equipment match
3. shortage ratio
4. learned average/peak consumption
5. near-empty frequency
6. dock-time environment/history relevance
7. sale/price advantage
8. low novelty / low inventory-bloat cost

### 7. Fail-closed behavior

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
5. high local departure-environment risk or recent operational stress increases relevant medical/ammo demand while still docked, without requiring route or mission selection;
6. bloated inventory suppresses novel/low-priority purchases;
7. durable tools/suits/gear use explicit coverage + condition-weighted effective count rather than consumable history;
8. durable stock at coverage does not rebuy, confirmed losses add only a bounded reserve, and stale learned consumable targets cannot resurrect durable purchases;
9. installed ship ammo loaders cause compatible ammunition to outrank unrelated modded ammo;
10. insufficient funds still purchase the highest-priority subset;
11. state file survives restart;
12. keep v1.5 DLL/config available for rollback.

