# Barotrauma adapter notes

This file records the production integration boundary for the smart-trade planner. It is not a runtime PASS.

## Use the game's own sellability rules first

The planner must never treat its own protection rules as a replacement for Barotrauma's native checks. The adapter should exclude anything the live game considers unsellable, including cases represented by current CargoManager logic such as:

- prefab cannot be sold;
- item-level `DisallowSelling`;
- broken-condition restrictions where the prefab forbids selling broken items;
- inaccessible or hidden container paths;
- containers that disallow selling contents;
- items already in a sold/pending-sold state;
- invalid outpost ownership/spawn cases.

Mission/quest/unique/player-locked/installed/irreplaceable protection is an additional conservative layer on top.

## Preserve sale origin

Character inventory and submarine inventory are separate sale origins. The adapter must preserve the exact item/source relationship and must not collapse them into a single prefab count when committing a sale.

For submarine sales, exact item identity matters after the server resolves a requested prefab into a real item. The smart planner may reason in aggregate, but the commit layer must resolve decisions back to concrete game items.

## Two-phase transaction

1. Build a dry-run plan.
2. Submit purchases.
3. Wait for game-confirmed purchased state / delivered inventory.
4. Re-snapshot inventory.
5. Re-run redundancy calculation.
6. Only then submit sales.

Never fund a purchase by assuming an old item will sell first. Never sell the incumbent merely because a purchase request was queued.

## Merchant balance

Automatic selling must respect the current merchant balance. A low-value redundant item may be sellable while a higher-value one is skipped if the merchant cannot afford it. Recompute after each accepted sale.

## Scoring adapter

The reference model intentionally does not hard-code Barotrauma-specific weapon/tool stats. Production should derive family and utility from the real prefab/components.

Suggested utility dimensions:

- weapons: delivered damage profile, penetration, rate of fire, handling, ammunition availability, role coverage;
- diving equipment: pressure protection, oxygen support, mobility, thermal/other protection;
- tools: repair/cutting efficiency, power requirements, versatility;
- medical equipment: treatment coverage, potency, condition/charges, specialist dependency;
- ship/device consumables: compatibility with actually installed devices and historical use.

Price is a constraint and resale signal, not the primary quality score.

## Anti-churn invariants

- no sale before replacement confirmation;
- minimum upgrade threshold;
- sale cooldown after acquisition;
- raised repurchase threshold shortly after selling the same family;
- active coverage and reserve coverage cannot be violated by a sale;
- protected assets never auto-sell;
- recent-use signal biases toward keeping an item;
- marginal ammo-family sidegrades are penalized.

## First production rollout

Automatic buying can continue using the existing mode. New automatic selling should start as `preview/confirm` until a Windows client round-trip demonstrates that item identity, sale origin, merchant balance, and state synchronization are all correct.
