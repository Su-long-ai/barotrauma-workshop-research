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

- route-independent current-environment preparedness adjustment;
- inventory-bloat pressure;
- installed-equipment compatibility preference for novel ammo/consumables;
- budget reserve profile;
- deterministic priority ranking.

Manual targets are never rewritten by v1.6.

The environment signal is deliberately available **before** a mission or route is selected. The local adapter should pass all outgoing connection difficulties from the current campaign location into `SmartBuyPolicy.ComputeEnvironmentRisk`. The pure engine uses a bounded `70% average + 30% maximum` aggregate. v1.5's learned `ExistingTarget` remains the primary demand signal; environment risk is only a secondary preparedness modifier.

## Current upstream API anchor

Verified against FakeFishGames/Barotrauma master commit
`7a1781da463d2cb955f56aa212e5ae047459745f` (2026-12-09), whose current version selector is v1.15.38.1.

The later local adapter may use:

- `GameMain.GameSession.Map.CurrentLocation`
- `GameMain.GameSession.Map.CurrentLocation.Connections`
- each outgoing `LocationConnection.LevelData.Difficulty`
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
