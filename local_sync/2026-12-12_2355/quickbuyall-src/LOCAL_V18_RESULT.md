# QuickBuyAll / QYZ Logistics Controller v1.8 — local result

Date: 2026-12-11
Target game: Barotrauma 1.15.38.1

## Final gate status

- SOURCE_IMPLEMENTED: PASS
- MAIN_BUILD: PASS
- PURE_ACCEPTANCE: PASS (14/14)
- V1.6_DOWNSTREAM_TARGET_ACCEPTANCE: PASS
- DISPOSABLE_CLIENT_RUNTIME_ACCEPTANCE: PASS
- PRODUCTION_DLL_SMOKE: PASS
- PACKAGE_ACTIVATED: PASS
- LIVE_V1.8_HASH_MATCH: PASS
- V1.7_ROLLBACK_PRESERVED: PASS
- TEST_ONLY_ACTIVATION_LEFT_BEHIND: NO
- RELEASE_READY: PASS for BUY/logistics-controller scope

## Active production artifact

- Live DLL: `bin/QuickBuyAll_v18.dll`
- Assembly/file version: `1.8.0.0`
- MD5: `D03EAAE19620956F56CF0E686BA17EE6`
- SHA-256: `8E2EBFA05AA732058B4F782FC4AD36101C72963212D9D0FC975ECE5CE1FEB102`
- `PluginInfo.xml` points to `%ModDir%/bin/QuickBuyAll_v18.dll`
- `filelist.xml` is `modversion="1.8.0"`
- Production MD5 is present in Barotrauma `Data/approvedassemblies.xml`.

The exact same SHA-256 is present in `bin_build_v18/QuickBuyAll_v18.dll`.

## Production smoke

Real Barotrauma client production DLL Init: PASS.

Readback:

```
QuickBuyAll 1.8 logistics controller loaded successfully at 2026-12-11T16:51:46.5067209+08:00
```

The smoke-test client was then stopped. No Barotrauma test process was left running.

## Disposable client acceptance

Acceptance save: `QYZ_B1_CLIENT_ACCEPTANCE.save`

Result: PASS.

Key observations:

- Preview mutation: none.
- Starting balance: 99,991,000 mk.
- Starting physical onboard entities: 664.
- First real `buyallstation`: 148 pending items bought through the existing native CargoManager path.
- Balance after first buy: 99,989,436 mk.
- Immediate repeated `buyallstation`: 0 extra pending items, 0 extra spend.
- Save/reload: purchased items persisted and pending delivery was materialized into onboard inventory.
- Repeated `buyallstation` after reload: 0 duplicate purchase, 0 extra spend.
- Purchased-item preservation across reload: PASS.
- Balance never increased during buy execution: PASS.
- Automatic sell commit: false.

Result evidence is retained in `acceptance_v18_client_result_pass.json`.

## Pure deterministic acceptance

All 14 checks PASS:

1. below MIN -> BUY toward TARGET
2. within MIN/MAX -> HOLD
3. above MAX -> excess action, non-executable
4. manual target 0 -> HOLD / never sell-to-zero
5. hard entity pressure preserves emergency MIN
6. hard entity pressure defers non-emergency acquisition
7. pending deliveries count toward coverage but not current physical entity burden
8. extreme learned demand can exceed the legacy 1200 target cap
9. existing v1.6 purchase core accepts a v1.8 target above 1200
10. recently sold -> no immediate repurchase
11. BULK under pressure -> COMPRESS before SELL when compression capability exists
12. uncertainty -> HOLD
13. CRAFT is recommendation-only
14. ledger physical entity burden excludes pending deliveries

## v1.8 behavior

### Unified logistics ledger

The pure ledger supports ready physical stock, equipped/carried stock, pending deliveries,
protected/locked stock, virtual/deep stock, usable total, known total and physical-entity burden.

The current production adapter uses real onboard physical stock + pending delivery data.
Additional typed bot/IO adapters can fill the remaining fields without changing planner semantics.

### MIN / TARGET / MAX hysteresis

For managed stock:

- below MIN -> acquisition may run
- MIN..MAX -> HOLD
- above MAX -> excess-handling recommendation

`buytarget <id> 0` remains a disable-auto-buy switch. It never means sell stock to zero.

The logistics target can grow beyond the legacy v1.5 learned-target ceiling when sustained
real consumption warrants it. The confirmed-use observation ceiling is now 2000 per cycle,
while the existing whole-ship anomaly guard still rejects mass-cleanup/submarine-swap events.

### Physical entity budget

- SOFT: 4500
- WARNING: 5500
- HARD: 6500

Pending deliveries count against future purchase headroom but not current physical pressure.
The old 3500 manageable/buyable count is diagnostic only.

At WARNING, non-emergency refill is reduced toward MIN.
At HARD, non-emergency acquisition is deferred while emergency stock may still restore MIN
when physical headroom exists.

### Existing mature purchase stack retained

v1.8 guards/caps demand and then reuses the proven v1.6/v1.7 mechanisms:

- shared cash reserve
- cross-store cheapest allocation
- priority-aware partial buying
- pending-delivery protection
- same-station anti-duplicate behavior
- novelty control
- durable portfolio / upgrade logic
- StationTradeCycle
- native CargoManager purchase execution
- v1.5 buy-only fallback below the v1.7 core

If the v1.8 guard itself throws, the proven v1.7 planning path remains available.

## Runtime safety boundary

Production v1.8 action semantics:

- BUY: live/executable
- HOLD: live safe default
- SELL: preview only
- CRAFT: recommendation only
- DECONSTRUCT: recommendation only
- COMPRESS: recommendation only

`buyautosellsafe|buysellsafe` deliberately remains a safe preview alias. It does not call
`SellItems` until exact-instance runtime safety is proven.

## Commands

- `F8`, `buyall`, `buyallstation`: adaptive all-store logistics purchase
- `buyallstore`: selected-store purchase
- `buylogisticspreview`, `buylogpreview`: read-only v1.8 logistics preview
- `buystockstatus`, `buystatus`: stock / pending / entity-pressure status
- `buyprofile`: learned demand profile
- `buytarget <identifier> <count|auto>`: manual target override
- `buytradepreview`, `buysellpreview`: durable trade preview
- `buyautosellsafe`, `buysellsafe`: safe logistics preview alias
- `buyresetlearning`: reset learning only

## Rollback

v1.7 DLL remains at `bin/QuickBuyAll_v17.dll`.

Full pre-v1.8 package backup remains at:

`D:\steam\steamapps\common\Barotrauma\LocalMods\QuickBuyAll_backup_pre_v18_2026-12-11`

No client-acceptance DLL approval or request flag is left active.
