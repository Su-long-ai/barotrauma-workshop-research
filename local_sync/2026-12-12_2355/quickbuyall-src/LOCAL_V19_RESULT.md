# QuickBuyAll / QYZ Logistics Controller v1.9.0 — local result

Date: 2026-12-11
Target game: Barotrauma 1.15.38.1

## Status

- MAIN_BUILD: PASS
- SELL_POLICY_ACCEPTANCE: PASS (11/11)
- DISPOSABLE_REAL_CLIENT_SELL: PASS
- EXACT_REMOVED_INSTANCE_SET: PASS
- SALE_VALUE_READBACK: PASS
- DISPOSABLE_SAVE_UNCHANGED: PASS
- V1.8.1_ROLLBACK_PRESERVED: PASS
- POST_PURCHASE_SAFE_SELL_WIRED: PASS
- PRE_PURCHASE_AUTO_SELL: intentionally disabled in v1.9.0
- CRAFT_EXECUTION: not yet enabled
- DECONSTRUCT_EXECUTION: not yet enabled
- COMPRESS_EXECUTION: not yet enabled

## Production candidate artifact

- Build artifact: bin_build_v19/QuickBuyAll_v19.dll
- Assembly/file version: 1.9.0.0
- Size: 143872 bytes
- MD5: 0260BAD9B5963790FAE2A46B1D4AD74F
- SHA-256: 818844C8429A6D843CD49A9564F4252CC6DB00482071C5A314CF2877C95BE08A

## Exact native-prefix sale model

The production adapter now records the actual order returned by
CargoManager.GetSellableItemsFromSub() and assigns a per-prefab
NativeSaleOrdinal to every durable asset.

Immediately before a sale commit it re-reads the live native sellable list.
For each prefab the planned exact instance-key set must equal the first N native
instance keys. Otherwise the entire transaction fails closed.

The adapter then validates current live sell value and merchant balance before
calling native CargoManager.SellItems(..., StoreTab.SellSub).

## Pure acceptance

11/11 PASS:

- exact prefix accepted
- reordered equivalent prefix set accepted
- non-prefix rejected
- duplicate planned key rejected
- oversized prefix rejected
- equal duplicates choose earliest native prefix
- protected instance never sold
- low-confidence instance never sold
- last capability provider preserved
- merchant-balance shortage blocks sale
- multi-prefab plan selects each prefab's safe prefix independently

## Disposable real-client acceptance

Result file: acceptance_v19_sell_client_result.json

- status: PASS
- planned exact instances: 71
- removed exact instances: 71
- planned set == removed set: true
- expected value: 709 Mk
- observed player-balance gain: 709 Mk
- save operation requested: false
- disposable save SHA-256 before/after:
  5C8EC53AD254743CFB86E654DF0037AF33F7879E3815642F1907F872A7125596

The client test temporarily replaced the already-enabled DLL bytes at the same
plugin path, updated the local approved-assembly hash, loaded the disposable save,
executed one native sale, verified exact instance disappearance and currency gain,
then stopped the client. The v1.8.1 live DLL and approved-assembly file were restored
byte-for-byte after acceptance.

## Normal station-cycle behavior

v1.9.0 keeps the proven v1.8.1 buy path. After consumable and durable purchases
complete, the station cycle takes a fresh onboard snapshot, rebuilds the durable
sale plan, and executes one exact-prefix safe sale pass.

The cycle deliberately completes after this post-purchase sale. It does not run a
final purchase replan in v1.9.0; this prevents a sold family from being immediately
re-purchased before a dedicated sold-family suppression ledger is added.

Pre-shopping surplus is still previewed but not automatically sold.

## Rollback

- v1.8.1 live rollback artifact remains available.
- Full pre-v1.9 backup:
  D:\steam\steamapps\common\Barotrauma\LocalMods\QuickBuyAll_backup_pre_v19_2026-12-11
