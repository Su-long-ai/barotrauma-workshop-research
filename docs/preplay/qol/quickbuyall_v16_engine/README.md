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

- **pre-mission route forecast**: selected connection difficulty when available, otherwise a 75th-percentile estimate from reachable connections, otherwise current level difficulty;
- **recent operational stress**: explicit local telemetry when available, with a fallback derived from v1.5's existing average/peak consumption and near-empty history;
- optional mission hint with deliberately low weight (10%);
- inventory-bloat pressure;
- installed-equipment compatibility preference for novel ammo/consumables;
- budget reserve profile;
- deterministic priority ranking.

The forecast weights are route 55% + recent operational stress 35% + optional mission 10%. Shopping therefore does not depend on mission acceptance order.

Manual targets are never rewritten by v1.6.

## Current upstream API anchor

Verified against FakeFishGames/Barotrauma master commit
`7a1781da463d2cb955f56aa212e5ae047459745f` (2026-12-09), whose current version selector is v1.15.38.1.

The later local adapter may use:

- `GameMain.GameSession.Map.SelectedConnection`
- `GameMain.GameSession.Map.CurrentLocation.Connections`
- `LocationConnection.Difficulty`
- `LocationConnection.LevelData.HasHuntingGrounds`
- `GameMain.GameSession.Missions` only as an optional low-weight hint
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
