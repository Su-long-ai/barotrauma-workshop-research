# QuickBuyAll current state

### Scope

- Product: existing local-only QuickBuyAll / Buy All mod, upgraded in place.
- Current target: v1.7 over the preserved v1.5 production package.
- Target Barotrauma version: 1.15.38.1.
- Branch: `agent/quickbuy-smart-trade-v17-2026-12-11`.
- Draft PR: `#186`.
- No second LocalMods package, Workshop item, or Steam collection member was created.
- Mature v1.6 lineage was recovered from `agent/quickbuy-smart-v1-2026-12-11@fbfad82836e795cfb9ab31ec69094e342f9422eb`.

### Current decision

**CLOUD_ENGINE_PASS / LOCAL_INTEGRATION_PASS / CLIENT_LOAD_PASS / RUNTIME_TRANSACTION_PENDING**

The actual configured v1.5 production source/project was recovered locally, merged with mature v1.6 + v1.7, compiled into a new v1.7 DLL, activated in the same package, approved through Barotrauma's native plugin-approval mechanism, and successfully initialized by the Windows client.

Automatic selling remains intentionally **PREVIEW ONLY** until exact concrete-instance sale commit can be proven safe.

### Production source is now preserved in cloud

Exact locally compiled production source is stored under:

`projects/quickbuyall_v17_production/`

including:
- `QuickBuyAll.cs`
- `QuickBuyAllV17Adapter.cs`
- `QuickBuyAll.csproj`
- `SmartPolicy.cs`
- `SmartTradePolicy.cs`
- `StationTradeCycle.cs`
- `PluginInfo.xml`
- `filelist.xml`
- `LOCAL_V17_RESULT.md`

This closes the previous historical gap where the real QuickBuyAll production source existed only on the owner's PC.

### Rollback

- Full pre-v1.7 package backup:
  `D:\steam\steamapps\common\Barotrauma\LocalMods\QuickBuyAll_backup_pre_v17_2026-12-11`
- Preserved rollback DLL:
  `bin\QuickBuyAll_v15.dll`
- v1.5 SHA-256:
  `e33d1c0270180ce67193f1f84290ef45ca5ba57d8490f6acd4518c0a60a9df38`
- The active pre-upgrade v1.5 DLL and backup v1.5 DLL were hash-identical before activation.

### Local v1.7 build / activation

- Assembly: `QuickBuyAll_v17`
- Assembly version: `1.7.0.0`
- Build command: `dotnet build QuickBuyAll.csproj -c Release`
- Build result: **0 errors**
- Activated DLL: `bin\QuickBuyAll_v17.dll`
- SHA-256:
  `e84b65360e6adc69bf221c9f50cea045c39ef7a7e5600b5fbc89dcc418c5f857`
- Barotrauma byte-perfect MD5 approval hash:
  `804141BC6249974F47D03EB5A153F7D1`
- `PluginInfo.xml` points to `QuickBuyAll_v17.dll`.
- `filelist.xml` is version `1.7.0`.
- Quick Buy All remains enabled in `config_player.xml`.
- v1.7 was approved in `Data/approvedassemblies.xml` using the exact native Barotrauma format; earlier v13/v14/v15 approvals remain.

### Client load evidence

**PASS**

`loaded.txt` readback:

`QuickBuyAll 1.7 smart logistics loaded successfully at 2026-12-11T08:38:30.7525711+08:00`

The client reached v1.7 `Init()` successfully. No campaign/save was opened and F8 was not triggered during this main-menu load acceptance.

The direct non-Steam test launch also produced the expected Steam IPC warning because Steam was not running for that direct executable launch; this is unrelated to QuickBuyAll.

### v1.5 authority retained

- F8 / `buyall` / `buyallstation`
- `buyallstore`
- `buystatus`
- `buyprofile`
- `buytarget`
- `buyresetlearning`
- persisted v1.5 state format
- EMA / recent peak / near-empty learning
- anomaly/submarine-change protection
- cheapest valid store routing
- insufficient-funds priority
- hard caps 6500 / 3500 / 1200 / 2500
- proven v1.5 `ExecuteAdaptiveRestock` remains available as fail-closed fallback

### mature v1.6 production behavior

- Shopping does not require an accepted mission or selected route.
- Forecast combines:
  - 60% recent operational stress;
  - 40% dock-time departure environment.
- Recent stress derives from v1.5 consumption/peak/near-empty history when richer telemetry is unavailable.
- Environment uses reachable outgoing connection distribution, current/fallback level difficulty, and aggregate Hunting Grounds fraction.
- Inventory-bloat pressure suppresses low-value/novel overstock.
- Installed-equipment-compatible consumables are preferred.
- Consumables continue through native `PurchaseItems`.
- Durable quantity policy is separate from consumable learning.
- Recognized durable IDs are excluded from v1.5 consumable-use learning.

### v1.7 production behavior

- v1.7 is the sole concrete durable buy/upgrade executor.
- `DelegateDurableExecutionToTradePolicy = true` prevents v1.6 from double-buying durable deficits.
- `ComputeDurableTarget` remains the single durable quantity formula.
- `RequirementFromDurableSignal` bridges that target into v1.7 active/reserve requirements.
- pending durable deliveries are represented as protected virtual owned assets, preventing repeated F8 reorders before delivery.
- already-owned durable families remain in coverage even if the current store has no matching offer.
- active + reserve portfolio.
- upgrade threshold.
- ammo/ecosystem switch penalty.
- repurchase hysteresis.
- utility-confidence fail-closed behavior.
- specialty capability preservation.
- explainable BUY/HOLD/KEEP/SELL diagnostics.
- manual `buytarget <id> 0` is protected from sell interpretation.
- v1.6 and v1.7 share one absolute cash reserve.
- `StationTradeCycle` enforces bounded stage order and at most one final replan.

### Selling status

**PREVIEW ONLY**

Commands:
- `buytradepreview`
- `buysellpreview`

The adapter reads Barotrauma's native sellable-item set and current sell values, but it has **no production call to `SellItems(...)`**.

Reason: current client `CargoManager.SellItems` accepts prefab/count requests and internally selects concrete instances. That does not prove the exact v1.7-planned instance will be sold, which is required for safe protected/specialty/condition-aware selling.

### Cloud engine evidence

- Workflow: `QuickBuyAll v1.7 cloud engine`
- Run: `48622730347`
- Validated head: `bd7c65df78c49bf88cf60f95d5e6bbabf8ac1386`
- Result: **PASS**
- mature v1.6 fixed regressions + 2000 seeded randomized purchase/inventory/store/risk/budget states: PASS.
- v1.7 fixed regressions + 2000 seeded randomized replacement/sale states: PASS.
- shared durable quantity bridge/delegation: PASS.
- shared absolute cash reserve/final replan: PASS.
- bounded `StationTradeCycle`: PASS.
- upstream Barotrauma buy/sell/native-sellability/condition/map API contract: PASS.

### Remaining acceptance

1. Use a disposable copy of a real campaign/save.
2. Verify F8 purchase round-trip at a station.
3. Verify pending-delivery + repeated-F8 does not duplicate durable purchases.
4. Verify save/reload keeps v1.5 learning/state compatibility.
5. Run `buysellpreview` against real mixed inventory and inspect protected/specialty/low-confidence decisions.
6. Resolve exact-instance sale commit semantics before enabling automatic selling.
7. After transaction acceptance, update PR #186 from HOLD/draft toward merge.

### Current blocker

There is no remaining cloud/build/client-load blocker.

The only product blocker is **runtime transaction acceptance**, especially exact-instance-safe sale commit.
