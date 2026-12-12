# QuickBuyAll / QYZ Logistics Controller v1.8.1 — local result

Date: 2026-12-11
Target game: Barotrauma 1.15.38.1

## Final gate status

- DYNAMIC_CAPACITY_IMPLEMENTED: PASS
- MAIN_BUILD: PASS
- PURE_ACCEPTANCE: PASS (19/19)
- DISPOSABLE_CLIENT_ACCEPTANCE: PASS
- REAL_SAVE_COPY_CAPACITY_DIAGNOSTIC: PASS
- PRODUCTION_DLL_SMOKE: PASS
- PACKAGE_ACTIVATED: PASS
- LIVE_HASH_MATCH: PASS
- V1.8_ROLLBACK_PRESERVED: PASS
- V1.7_ROLLBACK_PRESERVED: PASS
- TEST_ONLY_APPROVAL_LEFT_ACTIVE: NO
- TEST_REQUEST_FLAGS_LEFT_ACTIVE: NO

## Active production artifact

- Live DLL: `bin/QuickBuyAll_v181.dll`
- Build artifact: `bin_build_v181/QuickBuyAll_v181.dll`
- Assembly/file version: `1.8.1.0`
- MD5: `7CD61C8B4F9FB2716359FA8F8CB4BBE0`
- SHA-256: `3A3090785050F933126C8DB27F7D56A63F16AFB99092B2A427B37137B3ED226B`

Live and build SHA-256 match exactly.

## Dynamic budget model

For each loaded player submarine/connected-sub set:

- count physical onboard entities
- derive a structural baseline from root-level non-pickable submarine items
- count fixed root-level ItemContainer components
- sum only their main-container capacity when capacity >= 4
- exclude nested/portable containers to prevent recursive capacity inflation

Storage-derived hard budget:

```
structural + max(1500, fixedStorageSlots * 8)
```

Performance-derived hard budget:

```
clamp(6500 + structural/2, 6500, 9000)
```

with additional protection so it never sits below unavoidable structural load.

Effective HARD is the tighter practical limit; SOFT/WARNING are approximately 65%/82%
through the cargo window above structural baseline.

## Pure acceptance

19/19 PASS, including:

- existing MIN/TARGET/MAX behavior
- manual target 0 safety
- emergency behavior under hard pressure
- pending-delivery accounting
- learned demand above the old 1200 cap
- anti-oscillation
- bulk compression preference
- uncertainty HOLD
- small-ship minimum floor
- increased fixed storage raises budget
- large ships may exceed the old 6500 hard line
- huge ships remain performance capped
- hard line never falls below unavoidable structure

## Disposable client acceptance

Real client / disposable campaign: PASS.

- preview caused no campaign mutation
- first purchase executed through the native purchase path
- immediate repeated invocation did not duplicate purchased items
- save/reload preserved purchased stock
- post-reload same-item repurchase loop check passed
- no automatic selling was committed

Evidence:
`acceptance_v181_client_result_pass.json`

## Real campaign capacity diagnostic

The latest non-QYZ campaign save was copied byte-for-byte to a temporary diagnostic save.

Original source SHA-256 before/after diagnostic:
`8C2E540CEB7B91156310D78EFED4026D6DBDFAADA72CF7589273883E3B4248DE`

Diagnostic copy hash matched exactly before load.

The diagnostic mode:
- loaded only the copy
- performed no purchase
- performed no sale
- did not call SaveGame
- wrote only capacity metrics
- was then stopped
- deleted the temporary diagnostic save copy

Measured current real campaign submarine:

- physical entities: **3457**
- structural baseline: **693**
- fixed storage containers: **180**
- fixed main storage slots: **3918**
- SOFT: **4692**
- WARNING: **5738**
- HARD: **6846**

Evidence:
`capacity_v181_result.json`

## Production smoke

Real Barotrauma client Init: PASS.

Readback:

```
QuickBuyAll 1.8.1 logistics controller loaded successfully at 2026-12-11T17:20:28.6295246+08:00
```

The smoke-test client was stopped afterward.

## Rollback

- v1.8 remains at `bin/QuickBuyAll_v18.dll`
- v1.7 remains at `bin/QuickBuyAll_v17.dll`
- full pre-v1.8.1 backup:
  `D:\steam\steamapps\common\Barotrauma\LocalMods\QuickBuyAll_backup_pre_v181_2026-12-11`
