# QuickBuyAll v1.7 trade delta

v1.7 is an in-place extension of the v1.6 cloud engine, not a second mod.

## Why this exists

v1.6 can decide how much stock is worth buying. It does not answer two durable-equipment questions:

1. when a shop offers a better long-lived item, is it worth replacing what we already own?
2. after replacing/accumulating equipment, what can be sold without harming crew capability or causing buy/sell churn?

v1.7 adds that portfolio layer.

## Acquisition

Each durable-equipment family has:

- active coverage count;
- reserve count;
- minimum upgrade ratio.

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

## Sale is a separate transaction phase

The engine deliberately exposes `BuildSalePlan` separately from acquisition.

Production sequence:

1. snapshot inventory and store;
2. build/execute purchases;
3. wait for game confirmation/delivery;
4. re-snapshot exact inventory;
5. call sale planner;
6. submit only those concrete instances.

A queued purchase never makes the old item sellable by itself.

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

Supply buying does not depend on an accepted mission or a selected route. v1.6 computes a secondary environment signal from all outgoing connection difficulties at the current location using a bounded 70% average + 30% maximum aggregate. The learned v1.5 target remains the primary signal.
