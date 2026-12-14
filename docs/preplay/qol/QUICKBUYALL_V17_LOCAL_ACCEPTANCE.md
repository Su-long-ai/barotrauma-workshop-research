# QuickBuyAll v1.7 local acceptance

This extends the existing v1.6 acceptance. It does not replace v1.5 rollback assets or state.

## Phase A — exact local recovery

1. Run `scripts/quickbuyall_v16_local_recon.ps1`.
2. Confirm the configured v1.5 DLL SHA-256 and assembly reference.
3. Recover the exact source/project/build path if present.
4. Preserve v1.5 DLL, config and `smart_stock_state.json` before changes.
5. Do not hot-replace a loaded DLL.

## Phase B — merge

Merge, in place:

- mature v1.6 `SmartPolicy.cs`;
- v1.7 `SmartTradePolicy.cs`.

Execution ownership after merge:
- consumables: v1.6 purchase plan remains executable;
- durables: v1.6 supplies quantity policy only; v1.7 is the sole concrete durable buy/upgrade/sell executor;
- set `SmartBuyContext.DelegateDurableExecutionToTradePolicy = true` for the v1.7-integrated F8 path;
- build v1.7 family requirements through `RequirementFromDurableSignal`; the v1.6 plan must contain no durable purchase line in this mode;
- create the v1.7 purchase context through `ContextFromSharedBudget` after v1.6 consumable execution, using the refreshed live balance;
- preserve one absolute Quick/Standard/Combat cash reserve across pre-sale, v1.6 consumables, v1.7 durables and the optional final replan;
- drive the live adapter through `StationTradeCycle`; do not bypass phase transitions after a failed/unconfirmed native transaction.

Keep F8 and all existing commands/profile/state compatibility.

## Phase C — adapter contract

For every owned equipment instance provide:

- exact instance identity;
- prefab/item id;
- equipment family;
- utility score;
- utility-confidence score (how reliably the adapter can compare this item's role/value);
- condition;
- adjusted current sell value;
- ammo/ecosystem family;
- capability tags for specialty functions whose last provider must be preserved;
- recent-use signal;
- native sellability;
- protection/manual-lock state;
- acquisition station marker if known;
- Character vs Submarine sale origin.

For offers provide adjusted buy price, available quantity and the same family/utility/ammo classification.

Native Barotrauma sellability is evaluated before the smart policy.

## Phase D — dry-run behavior

Before enabling sale writes, expose diagnostic decisions:

- KEEP_PROTECTED
- KEEP_ACTIVE
- KEEP_RESERVE
- BUY_COVERAGE
- BUY_UPGRADE
- HOLD_SIDEGRADE
- HOLD_COOLDOWN
- HOLD_UNCERTAIN
- HOLD_SPECIALTY
- KEEP_SPECIALTY
- KEEP_UNCERTAIN
- SELL_REDUNDANT

Validate at least:

1. better weapon over threshold is proposed as upgrade;
2. marginal sidegrade is rejected;
3. ammo-family switch cost can reject an otherwise small upgrade;
4. protected/mission/unique/manual-lock item never sells;
5. unsellable/inaccessible/native-blocked item never sells;
6. recently used item stays;
7. recently acquired item stays through cooldown;
8. active + reserve coverage survives every sale;
9. merchant balance caps the sale set;
10. character/submarine origin is preserved;
11. the last provider of a specialty capability is never sold;
12. a stronger generic item cannot replace the sole provider of a specialty capability;
13. environment preparedness is derived from all outgoing connection difficulties and does not require a selected mission or route;
14. low-confidence apparent upgrades are held rather than auto-replaced;
15. low-confidence surplus equipment is kept rather than auto-sold until its comparison evidence is reliable;
16. v1.6 durable target and v1.7 family requirement resolve to the same active+reserve quantity;
17. one F8 cycle cannot purchase the same durable deficit once through v1.6 and again through v1.7;
18. v1.6 consumable spend plus v1.7 durable spend cannot cross the single profile cash reserve;
19. safe sale proceeds can increase spendable cash only above that unchanged reserve;
20. skipping a station-cycle phase is rejected;
21. the final acquisition replan cannot be entered twice.

## Phase E — transaction round-trip

Using a disposable campaign/save copy:

1. enter a station with one known true-surplus item plus a controlled equipment upgrade available;
2. preview the pre-shopping sale plan and verify only independent surplus is selected;
3. execute that sale and verify player/merchant balances refresh;
4. run F8 / smart buy using the refreshed balance;
5. verify the new item is actually confirmed/delivered;
6. re-snapshot inventory;
7. preview the post-purchase sale plan;
8. confirm that only the now-redundant old concrete instance is selected;
9. execute sale and verify money, merchant balance, inventory and state sync;
10. allow at most one final acquisition replan with the refreshed balance;
11. save/reload;
12. repeat at the next station and confirm no buy/sell oscillation.

## Phase F — activation

Automatic selling stays preview/confirm until Phase E passes on Windows client. After PASS, automatic post-purchase selling may be enabled as the default smart mode. Rollback remains the preserved v1.5 assembly/config/state snapshot.
