# QOL Smart Trade / QuickBuyAll continuation

### Scope

- Goal: evolve the existing local QuickBuyAll / Buy All mod into a safe automatic logistics controller that can buy, upgrade, retain reserves, and sell true redundancy.
- Target game version: 1.15.38.1.
- Route boundary: pure decision logic only in this branch. No Steam collection mutation, no live game configuration mutation, and no claim of client/runtime PASS.
- Branch: `agent/qol-smart-trade-2026-12-11`.
- Baseline: main `850139355e2d1177292739dcc810aa213bad74ed`.

### Current decision

**EXPERIMENTAL / REFERENCE_MODEL_PASS**

The production QuickBuyAll source is local-only and was not present in the public project repository when this route started. This branch therefore does not rewrite the whole mod. It freezes and tests the new replacement/selling policy as an adapter-independent reference core that can be ported into the existing implementation once the local source is reachable.

### Completed this round

- Added portfolio coverage by equipment family: active slots + reserve slots.
- Added upgrade threshold rather than replacing equipment merely because a new item exists.
- Added ammo/ecosystem switch cost so marginal sidegrades do not cause equipment-family churn.
- Added cash reserve protection.
- Added sale-side store-balance cap.
- Added protected-asset rules for mission/quest/unique/installed/player-locked/irreplaceable assets.
- Added recent-use and recent-purchase sale cooldowns.
- Added post-sale repurchase hysteresis.
- Added two-phase replacement transaction: plan/buy first, sell old gear only after the new purchase is independently confirmed.
- Added deterministic unit scenarios covering the main failure modes.

### Evidence

- Validation type: pure decision-model unit scenarios, not Barotrauma runtime.
- Result: 10/10 reference scenarios PASS in an independent Python execution before commit.
- Repro command after checkout:
  `cd projects/qol_smart_trade_2026-12-11 && python -m unittest -v test_planner.py`
- Barotrauma source adapter review:
  - current CargoManager has distinct buy, inventory-sell, and submarine-sell state;
  - current sellability rejects unsellable/disallowed items, inaccessible/hidden containers, low-condition items when the prefab disallows broken-item sales, and other server-side invalid cases;
  - multiplayer distinguishes character-vs-submarine sale origin.
- These observations are adapter requirements only; this branch does not claim production API integration.

### Blockers

- Existing production QuickBuyAll source is not in this repository.
- Local machine/tunnel was unavailable at route start, so the reference core cannot yet be wired into the real mod DLL.
- Game-side item scoring still needs the production adapter to map real prefab/category/role/ammo data into the abstract `Asset.utility`, `family`, `ammo_family`, and protection flags.
- Windows client transaction acceptance is still required after integration.

### Next actions

1. When the local QuickBuyAll source becomes reachable, map the existing v1.6 demand learner into `Requirement(active, reserve)`.
2. Add a Barotrauma adapter that reads current inventory/submarine items, store stock, adjusted buy/sell values, sellability, store balance, and confirmed purchase state.
3. Port this planner policy into the production language without changing its observable invariants.
4. Add dry-run diagnostics in the mod: KEEP / BUY_SHORTAGE / BUY_UPGRADE / HOLD / SELL_REDUNDANT with reason and score delta.
5. Run synthetic inventory regression, then single-player store round-trip, then Windows client acceptance.
6. Only after game confirmation enable automatic selling by default; until then, selling stays preview/confirm.

### Changed files

- `planner.py`: adapter-independent portfolio/replacement/sale planner.
- `test_planner.py`: deterministic regression scenarios.
- `ADAPTER_NOTES.md`: production Barotrauma integration constraints.
- `RESULT.json`: reference-model validation receipt.
