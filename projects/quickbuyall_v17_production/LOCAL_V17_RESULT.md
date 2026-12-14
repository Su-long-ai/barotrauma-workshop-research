# QuickBuyAll v1.7 local integration result

Date: 2026-12-11
Target: Barotrauma 1.15.38.1

## Current status

**LOCAL_BUILD_PASS / PACKAGE_ACTIVATED / CLIENT_LOAD_PASS**

The existing QuickBuyAll v1.5 package was upgraded in place. No second LocalMods package was created.

## Safety / rollback

- Full pre-v1.7 package backup:
  `D:\steam\steamapps\common\Barotrauma\LocalMods\QuickBuyAll_backup_pre_v17_2026-12-11`
- Preserved rollback DLL: `bin\QuickBuyAll_v15.dll`
- v1.5 SHA-256: `e33d1c0270180ce67193f1f84290ef45ca5ba57d8490f6acd4518c0a60a9df38`
- The live v1.5 DLL hash exactly matched the pre-v1.7 backup.

## v1.7 build

- Assembly: `QuickBuyAll_v17`
- Assembly version: `1.7.0.0`
- Build: `dotnet build QuickBuyAll.csproj -c Release`
- Result: **0 errors**
- Activated DLL: `bin\QuickBuyAll_v17.dll`
- v1.7 SHA-256: `e84b65360e6adc69bf221c9f50cea045c39ef7a7e5600b5fbc89dcc418c5f857`
- v1.7 Barotrauma approval MD5: `804141BC6249974F47D03EB5A153F7D1`
- Build and activated DLL hashes matched.

## Package activation

- `PluginInfo.xml` points to `%ModDir%/bin/QuickBuyAll_v17.dll`
- `filelist.xml` is version `1.7.0`
- Quick Buy All remains enabled in `config_player.xml`
- v1.7 was added through Barotrauma's native `Data/approvedassemblies.xml` approval format; v13/v14/v15 approvals remain.

## Production behavior

- v1.5 F8/commands/state/learning/caps/fallback preserved.
- mature v1.6 drives consumable planning, dock-time environment/stress forecast, bloat control and durable quantity policy.
- durable IDs are excluded from consumable-use learning.
- v1.7 is the sole concrete durable buy/upgrade executor.
- v1.6 durable execution is delegated off to prevent double purchasing.
- v1.6/v1.7 share one absolute cash reserve.
- pending durable deliveries count as protected virtual owned assets.
- active/reserve coverage, upgrade threshold, confidence gating, specialty capability preservation and explainable diagnostics are live in source.
- manual `buytarget <id> 0` is protected from sell interpretation.
- bounded `StationTradeCycle` is integrated.

## Selling status

**PREVIEW ONLY**

Commands: `buytradepreview` / `buysellpreview`.

The planner uses native sellability/current sell values, but automatic sale commit is intentionally disabled because the client `CargoManager.SellItems` API requests prefab/count and internally selects concrete instances. No production adapter call to `SellItems(...)` exists.

## Client load acceptance

- Main-menu-level plugin initialization: **PASS**
- `loaded.txt` confirms v1.7 `Init()` executed successfully.
- No campaign/save was opened and F8 was not triggered during this load test.
- Direct non-Steam launch produced the expected Steam IPC warning; this is unrelated to QuickBuyAll.

## Remaining acceptance

- main-menu plugin Init readback: **PASS** — `QuickBuyAll 1.7 smart logistics loaded successfully at 2026-12-11T08:38:30.7525711+08:00`
- disposable-save F8 purchase round-trip: pending
- pending-delivery repeated-F8 regression: pending
- save/reload state compatibility: pending
- sell preview live inspection: pending
- automatic selling: disabled until exact-instance commit safety is solved
