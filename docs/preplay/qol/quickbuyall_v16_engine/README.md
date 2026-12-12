# QuickBuyAll v1.6 cloud decision engine

This is **not a second Barotrauma mod**. It is the game-agnostic decision layer intended to be merged into the existing local-only QuickBuyAll v1.5 when the owner's PC is online again.

## Integration contract

QuickBuyAll v1.5 remains the authority for:

- inventory/store discovery;
- persisted `smart_stock_state.json`;
- EMA, recent-peak and near-empty learning;
- manual targets and their caps;
- anomaly/change detection;
- station/store execution and vanilla purchase calls;
- existing commands and F8 behavior.

For each item v1.5 passes the already-computed target as `ExistingTarget`. v1.6 then adds only:

- **recent operational stress**: explicit local telemetry when available, with a fallback derived from v1.5's existing average/peak consumption and near-empty history;
- **dock-time departure-environment baseline**: a 75th-percentile estimate from reachable outgoing connections blended with current level difficulty;
- inventory-bloat pressure;
- installed-equipment compatibility preference for novel ammo/consumables;
- budget reserve profile;
- deterministic priority ranking.

The forecast weights are recent operational stress 60% + dock-time departure environment 40%. Shopping therefore does not depend on either route-selection order or mission-acceptance order.

Manual targets are never rewritten by v1.6.

## Durable-goods adapter contract

The existing v1.5 consumable learner must not be reused for tools, suits, weapons or other durable physical gear.

For durable signals the local adapter supplies:

- `Behavior = Durable`;
- `CoverageTarget`: working units required by crew/role/ship-safety policy;
- `FixedSpareTarget`: small fixed redundancy;
- `EffectiveOwned`: condition-weighted physical units;
- `DurableLossEma`: slow EMA of confirmed whole-ship disappearance only.

Important boundaries:

- `Item.ConditionPercentage` is a valid current upstream source for physical condition weighting.
- Battery charge, oxygen content, fuel fill and similar refillable resource levels must **not** reduce the physical durable count. An empty rechargeable/refillable container is still owned.
- Moving an item between a character, cabinet or submarine container is not a loss.
- If whole-ship readback confirms a durable item disappeared between stable snapshots, that may feed the slow loss EMA.
- If no explicit coverage target can be established, automatic durable target is zero. Manual target is the only override.
- Environment/combat forecast does not multiply durable quantity.
- Inventory pressure can remove optional spares, but never required coverage.
- Confirmed-loss reserve is capped at +3 units.
- Required modded durable gear may bypass novelty suppression; unrelated collectible gear may not.

This keeps durable purchasing bounded even in very long campaigns.

## Current upstream API anchor

Verified against FakeFishGames/Barotrauma master commit
`7a1781da463d2cb955f56aa212e5ae047459745f` (2026-12-09), whose current version selector is v1.15.38.1.

The later local adapter may use:

- `GameMain.GameSession.Map.CurrentLocation.Connections`
- `LocationConnection.Difficulty`
- `LocationConnection.LevelData.HasHuntingGrounds`
- `Submarine.MainSub.GetItems(true)`
- `Item.GetComponent<ItemContainer>()`
- `ItemContainer.ContainableItemIdentifiers`
- `ItemContainer.CanBeContained(ItemPrefab)`

The pure engine has no Barotrauma references so it can be tested in cloud CI.

## Non-goals

- No Steam collection mutation.
- No new Workshop package.
- No replacement of QuickBuyAll v1.5 state or commands.
- No direct campaign-money mutation.
