# QuickBuyAll v1.7 trade delta

v1.7 is an in-place extension of the v1.6 cloud engine, not a second mod.

## Why this exists

v1.6 remains the quantity-policy authority. For consumables it can still execute purchases directly; for durable equipment it supplies coverage/spare/loss targets but v1.7 is the sole concrete buy/upgrade/sell executor. This avoids duplicate durable purchasing.

v1.6 does not answer two durable-equipment questions:

1. when a shop offers a better long-lived item, is it worth replacing what we already own?
2. after replacing/accumulating equipment, what can be sold without harming crew capability or causing buy/sell churn?

v1.7 adds that portfolio layer.

## Acquisition

Each durable-equipment family has:

- active coverage count;
- reserve count;
- minimum upgrade ratio.

`SmartTradePolicy.RequirementFromDurableSignal` bridges the mature v1.6 durable model into these fields. It calls the same public `SmartBuyPolicy.ComputeDurableTarget` formula, so inventory-bloat spare suppression and bounded confirmed-loss reserve cannot drift between the two layers.

When v1.7 is active, set `SmartBuyContext.DelegateDurableExecutionToTradePolicy = true`. v1.6 then emits no durable purchase lines at all while leaving consumable buying active; durable quantity policy is still reused through `RequirementFromDurableSignal`.

The policy first fills genuine coverage shortages. Once coverage exists, an offer is treated as an upgrade only when its effective utility exceeds the weakest active item by the threshold.

Effective utility can include:

- direct quality/role value supplied by the adapter;
- condition;
- recent-use bias;
- ammunition/ecosystem compatibility;
- switching cost for adopting a new ammo family.

Price constrains the decision but does not define quality.

### Comparison confidence

The adapter also supplies a bounded utility-confidence value. Automatic replacement is allowed only when both the incumbent and candidate are sufficiently well understood. A high apparent score with weak evidence becomes `HOLD_UNCERTAIN`, not an automatic upgrade.

This matters for large mod packs where a price or partial XML parse can make an unfamiliar specialist item look much worse or better than it really is.

## Hysteresis

A recently sold equipment family gets an extra upgrade threshold for a short period. This prevents:

sell A -> see slightly better A -> rebuy -> sell again

from oscillating across stations.

## One shared cash reserve

v1.6 consumable buying and v1.7 durable buying must not each receive a full profile budget.

After the pre-shopping sale window, create the v1.6 `SmartBuyContext` from the refreshed live balance. Its profile defines one **absolute cash reserve** for the station cycle.

After v1.6 executes consumable purchases, create the v1.7 context with:

`SmartTradePolicy.ContextFromSharedBudget(v1_6_context, refreshedBalance, merchantBalance, stationIndex)`

The helper preserves the same absolute reserve and exposes only money above that line to v1.7. Safe sale proceeds may increase spendable cash, but the reserve itself does not move downward.

The optional final acquisition replan uses the same reserve. This prevents the two planners from independently spending two copies of the Quick/Standard/Combat envelope.

## Bounded station transaction state machine

`StationTradeCycle` makes the intended order executable rather than relying on adapter convention:

`PreShoppingSale -> ConsumablePurchase -> DurablePurchase -> PostPurchaseSale -> [FinalConsumableReplan -> FinalDurableReplan] -> Complete`

The adapter advances the phase only after the game confirms the previous transaction and a fresh inventory/balance snapshot exists. Invalid skips throw immediately. The optional final acquisition pass can happen only once.

At the first purchase stage, the profile reserve is converted into one absolute `CashReserveOverride`. Every later v1.6/v1.7 context inherits that same reserve.

## Sale uses two safe transaction windows

The engine deliberately exposes `BuildSalePlan` separately from acquisition.

A sale plan built **before shopping** can contain only items that are already outside active+reserve coverage. Those are independent true surplus and may be sold first after preview/confirmation, so their proceeds can increase the same-station purchasing budget.

An incumbent that is still required for active/reserve coverage is never a pre-shopping sale candidate merely because a better shop offer exists.

Production sequence:

1. snapshot exact inventory/store;
2. build a pre-shopping sale plan;
3. execute only confirmed independent-surplus sales;
4. refresh inventory, player balance and merchant balance;
5. build/execute purchases using the refreshed balance;
6. wait for game confirmation/delivery;
7. re-snapshot exact inventory;
8. build the post-purchase sale plan;
9. only now may an old incumbent that became redundant after the confirmed replacement be sold;
10. optionally run one bounded final acquisition replan with the new balance, then stop the cycle.

A queued purchase never makes the old item sellable by itself, and the cycle is bounded so sale proceeds cannot cause an endless buy/sell loop.

## Forced keep

The adapter must pass Barotrauma-native sellability first. v1.7 then conservatively keeps:

- protected/manual-lock items;
- native-unsellable items;
- recently used items;
- recently acquired items still in sale cooldown;
- low-confidence equipment whose value/role cannot yet be compared reliably;
- the final remaining provider of a specialty capability.

These forced-kept items do not consume the normal active+reserve coverage quota. That intentionally allows temporary overstock instead of selling a useful normal item merely because a unique/unsellable object happens to share the family.

## Merchant balance and exact origin

Sale lines carry:

- concrete instance key;
- item id;
- family;
- Character vs Submarine origin;
- current adjusted sale value.

The planner never exceeds the merchant's current balance.

## Native game rules remain authoritative

The production adapter must use Barotrauma's own current sellability and store state. The pure engine must not bypass restrictions for:

- prefab/item sellability;
- broken-item restrictions;
- hidden/inaccessible containers;
- containers that disallow selling contents;
- ownership/outpost constraints;
- already sold/pending sold items;
- multiplayer sale-origin/permission handling.


## Route-independent preparedness

Supply buying does not depend on an accepted mission or a selected route. Mature v1.6 computes a dock-time departure-environment baseline from the reachable outgoing connection distribution (about the 75th percentile), current local/level difficulty, and only the aggregate fraction of reachable Hunting Grounds. It then combines **60% recent operational stress + 40% departure environment** into `ForecastRisk`.

Recent operational stress can use richer telemetry later, but already has a no-new-telemetry fallback from v1.5 learned average consumption, recent peak consumption and near-empty frequency. The learned/manual v1.5 target remains authoritative; the forecast is a bounded multiplier/priority signal.
