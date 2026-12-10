# QuickBuyAll current state

### Scope

- Product: existing local-only QuickBuyAll / Buy All mod.
- Current target: v1.7 in-place upgrade over the existing v1.5 production package and v1.6 cloud decision engine.
- Target Barotrauma version: 1.15.38.1.
- Branch: `agent/quickbuy-smart-trade-v17-2026-12-11`.
- Draft PR: `#186` (HOLD until local integration/client acceptance).
- Baseline: v1.6 cloud-engine head `4dddf19d494f08c451272ccba72460a5d278a67d`.
- No new LocalMods package, Workshop item, or Steam collection member is created.

### Current decision

**CLOUD_ENGINE_PASS / LOCAL_INTEGRATION_PENDING**

v1.6 remains the supply-demand authority for learned targets, inventory pressure, budget profile and installed-equipment-compatible consumables. v1.7 adds a durable-equipment portfolio layer for coverage, upgrades and safe selling.

### Completed this round

- Removed the stale pre-purchase mission/selected-route dependency: v1.6 now derives only a secondary `EnvironmentRisk` from all outgoing connection difficulties at the current location.
- Added active-slot + reserve-slot equipment coverage.
- Added upgrade scoring and minimum improvement threshold.
- Added ammo/ecosystem switch cost to reject marginal sidegrades.
- Added recent-sale repurchase hysteresis.
- Added cash-reserve-aware equipment acquisition.
- Added separate post-purchase sale planner.
- Added protected/native-unsellable/recently-used/recently-acquired forced-keep rules.
- Protected/forced-keep items do not consume the normal coverage quota, preventing an unsellable or unique item from causing a useful normal item to be sold.
- Added merchant-balance-aware sale selection.
- Preserved exact concrete instance key and Character/Submarine sale origin in sale decisions.
- Added fixed and seeded randomized regression coverage.
- Extended the cloud API contract gate to current Barotrauma buy/sell surfaces.

### Evidence

- Workflow: `QuickBuyAll v1.7 cloud engine`
- Run: `48617900793`
- Head: `441dab0a5863922f4eb3b086e1baf2fdb5338eb9`
- Result: **PASS**
- v1.6 purchase-policy fixed cases + 2000 seeded randomized invariant states: PASS.
- v1.7 replacement/sale fixed cases + 2000 seeded randomized trade states: PASS.
- Current Barotrauma buy/sell/native-sellability API contract at `FakeFishGames/Barotrauma@7a1781da463d2cb955f56aa212e5ae047459745f`: PASS.
- Local recon parsing / no-parallel-package checks: PASS.
- This is a cloud decision-engine/API-contract PASS only; no Barotrauma runtime/client PASS is claimed.

### Blockers

- The owner PC/tunnel is currently unavailable, so the existing local QuickBuyAll v1.5 source/project/DLL cannot yet be re-read and merged.
- Production adapter still needs to map real Item/ItemPrefab data into equipment family, utility, ammo family, native sellability and concrete sale origin.
- Automatic selling must remain disabled until a post-purchase Windows client round-trip proves exact identity/origin synchronization.

### Next actions

1. Get the v1.7 cloud engine green.
2. When the local tunnel returns, run the existing v1.6 recon script and recover the exact v1.5 source/build path.
3. Merge v1.6 SmartPolicy + v1.7 SmartTradePolicy into the existing package.
4. Keep v1.5 EMA/peak/near-empty/manual targets and state format authoritative.
5. Wire native CargoManager sellability and adjusted sell prices; never reimplement native legality.
6. Roll out selling as preview/confirm first.
7. After Windows client transaction PASS, allow automatic post-purchase selling.

### Changed files

- `docs/preplay/qol/quickbuyall_v16_engine/SmartTradePolicy.cs`
- `docs/preplay/qol/quickbuyall_v16_engine/TradePolicyTests.cs`
- `docs/preplay/qol/quickbuyall_v16_engine/PolicyTests.cs`
- `docs/preplay/qol/QUICKBUYALL_V17_TRADE_DELTA.md`
- `docs/preplay/qol/QUICKBUYALL_V17_LOCAL_ACCEPTANCE.md`
- `.github/workflows/quickbuyall-v17-cloud-engine.yml`
