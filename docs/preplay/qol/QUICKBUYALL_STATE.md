# QuickBuyAll current state

### Scope

- Product: existing local-only QuickBuyAll / Buy All mod.
- Current target: v1.7 in-place upgrade over the existing v1.5 production package.
- Target Barotrauma version: 1.15.38.1.
- Branch: `agent/quickbuy-smart-trade-v17-2026-12-11`.
- Draft PR: `#186` (HOLD until local integration/client acceptance).
- Mature v1.6 lineage recovered from `agent/quickbuy-smart-v1-2026-12-11@fbfad82836e795cfb9ab31ec69094e342f9422eb`, which was 35 commits ahead of the earlier v1.6 base.
- No new LocalMods package, Workshop item, or Steam collection member is created.

### Current decision

**CLOUD_ENGINE_PASS / LOCAL_INTEGRATION_PENDING**

Execution ownership is now explicit:

- v1.5 remains authoritative for persisted `smart_stock_state.json`, EMA/recent-peak/near-empty learning, anomaly protection, manual targets, store discovery, commands/F8 and existing hard caps.
- mature v1.6 is the consumable purchase executor and the single durable-quantity-policy authority.
- v1.7 is the sole concrete durable-equipment buy/upgrade/keep/sell executor.

### Mature v1.6 behavior retained

- Shopping does not depend on an accepted mission or a selected route.
- Dock-time forecast:
  - recent operational stress: 60%;
  - departure environment: 40%.
- Recent operational stress can use richer telemetry later, but already derives from v1.5 learned average consumption, recent peak consumption and near-empty frequency.
- Departure environment uses the reachable outgoing connection distribution (about the 75th percentile), current/fallback level difficulty, and only the aggregate fraction of reachable Hunting Grounds.
- Inventory bloat pressure suppresses low-priority/novel stock while preserving critical/medical safety stock.
- Installed-equipment compatibility favors ammo/consumables accepted by the current ship's equipment.
- Durable goods use coverage + bounded spare + bounded confirmed-loss reserve, not consumable EMA.
- Condition-weighted durable ownership is supported; refill/charge depletion is not treated as physical item loss.
- Quick/Standard/Combat cash reserve and deterministic priority behavior remain intact.

### v1.7 behavior added

- Active-slot + reserve-slot equipment portfolio.
- Minimum improvement threshold for upgrades.
- Ammo/ecosystem switching cost to reject marginal sidegrades.
- Recent-sale repurchase hysteresis.
- Utility-confidence gates:
  - uncertain apparent upgrade -> `HOLD_UNCERTAIN`;
  - uncertain surplus -> `KEEP_UNCERTAIN`.
- Specialty capability preservation:
  - the last provider of a capability cannot be auto-sold;
  - a generic high-score item cannot replace the sole specialty provider.
- Explainable preview diagnostics: BUY/HOLD/KEEP/SELL reason codes.
- Native sellability remains authoritative; protected, recently used and recently acquired assets are conservatively kept.
- Merchant balance is respected.
- Exact concrete instance identity and Character/Submarine sale origin are preserved.
- Two safe sale windows:
  1. independent true surplus may be sold before shopping;
  2. replacement-dependent old gear may be sold only after the new item is game-confirmed.
- v1.6 consumables and v1.7 durables share one absolute Quick/Standard/Combat cash reserve; sale proceeds only increase money above that fixed safety line.
- `StationTradeCycle` enforces the confirmed order: pre-sale -> consumables -> durables -> post-purchase sale -> optional one final consumable+durable replan -> complete.
- Invalid phase skips are rejected and the final acquisition replan can be used only once.

### Durable single-owner bridge

`SmartBuyPolicy.ComputeDurableTarget` is the one quantity formula.

`SmartTradePolicy.RequirementFromDurableSignal` converts that quantity policy into v1.7 active/reserve requirements.

When the v1.7 F8 path is active, production sets:

`SmartBuyContext.DelegateDurableExecutionToTradePolicy = true`

Then v1.6 emits no durable purchase lines while consumable purchasing remains active. This prevents the same durable deficit from being bought once by v1.6 and again by v1.7.

### Evidence

- Workflow: `QuickBuyAll v1.7 cloud engine`
- Run: `48622730347`
- Validated head: `bd7c65df78c49bf88cf60f95d5e6bbabf8ac1386`
- Result: **PASS**
- mature v1.6 fixed regressions + 2000 seeded randomized purchase/inventory/store/risk/budget states: PASS.
- v1.7 fixed regressions + 2000 seeded randomized replacement/sale states: PASS.
- Shared durable quantity bridge and enforced v1.7 durable execution delegation: PASS.
- Shared absolute cash reserve across v1.6/v1.7 and fixed-reserve final replan: PASS.
- Bounded `StationTradeCycle` phase ordering and one-final-replan invariant: PASS.
- Route/mission-independent 60/40 forecast, inventory-bloat control, installed-equipment compatibility and durable coverage model: PASS.
- Specialty capability preservation, confidence gating, explainable decisions and two-window safe sale invariants: PASS.
- Current Barotrauma buy/sell/native-sellability, Item.ConditionPercentage, Map/LocationConnection/LevelData/Hunting Grounds API contract at `FakeFishGames/Barotrauma@7a1781da463d2cb955f56aa212e5ae047459745f`: PASS.
- Local recon PowerShell parse + read-only/inventory-only constraints: PASS.
- No parallel QuickBuyAll mod package: PASS.
- This is a cloud decision-engine/API-contract PASS only; no Barotrauma runtime/client PASS is claimed.

### Cloud source recovery result

All visible repository branches plus account-wide default-branch code search were checked for production signatures such as `buyallstation`, `smart_stock_state.json`, `buyresetlearning` and `QuickBuyAll`.

The mature cloud policy/test lineage was recovered, but the actual configured v1.5 production source/project/DLL source tree is still local-only. No second cloud production copy was found.

### Blockers

- The owner PC/tunnel is currently unavailable, so the configured local QuickBuyAll v1.5 source/project/DLL cannot be re-read or rebuilt.
- The production adapter still needs real Item/ItemPrefab/component data for equipment family, utility, utility confidence, capability tags, ammo family, native sellability and concrete sale origin.
- Automatic selling remains preview/confirm until a Windows client round-trip proves exact identity/origin/balance synchronization.

### Next actions

1. When the local tunnel returns, run `scripts/quickbuyall_v16_local_recon.ps1`.
2. Recover the exact v1.5 source/project/build path and preserve the current DLL/config/state rollback snapshot.
3. Merge mature v1.6 `SmartPolicy.cs` + v1.7 `SmartTradePolicy.cs` into the existing package.
4. Set `DelegateDurableExecutionToTradePolicy = true` on the integrated v1.7 F8 path.
5. Build the real Barotrauma adapter, including utility-confidence and specialty-capability extraction.
6. Drive it through `StationTradeCycle`, using the shared absolute reserve helpers for every refreshed balance.
7. Wire native CargoManager sellability/adjusted prices and exact Character/Submarine sale origin.
8. Run dry-run diagnostics, then disposable-save two-window transaction acceptance.
9. After Windows client PASS, enable the bounded automatic trade cycle.

### Changed files

- `docs/preplay/qol/quickbuyall_v16_engine/SmartPolicy.cs`
- `docs/preplay/qol/quickbuyall_v16_engine/SmartTradePolicy.cs`
- `docs/preplay/qol/quickbuyall_v16_engine/PolicyTests.cs`
- `docs/preplay/qol/quickbuyall_v16_engine/TradePolicyTests.cs`
- `docs/preplay/qol/quickbuyall_v16_engine/StationTradeCycle.cs`
- `docs/preplay/qol/quickbuyall_v16_engine/README.md`
- `docs/preplay/qol/QUICKBUYALL_V16_SMART_DELTA.md`
- `docs/preplay/qol/QUICKBUYALL_V16_LOCAL_ACCEPTANCE.md`
- `docs/preplay/qol/QUICKBUYALL_V17_TRADE_DELTA.md`
- `docs/preplay/qol/QUICKBUYALL_V17_LOCAL_ACCEPTANCE.md`
- `.github/workflows/quickbuyall-v17-cloud-engine.yml`
