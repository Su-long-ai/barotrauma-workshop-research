# QuickBuyAll v1.6 state

Status: **CLOUD_ENGINE_PASS / LOCAL_INTEGRATION_PENDING**

Branch: `agent/quickbuy-smart-v1-2026-12-11`

Latest cloud gate:
- workflow: `QuickBuyAll v1.6 cloud engine`
- run: `48598851799`
- result: PASS
- head: `4dddf19d494f08c451272ccba72460a5d278a67d`

## Cloud-complete

- v1.6 delta is explicitly an in-place upgrade to existing QuickBuyAll v1.5.
- No second LocalMods/Workshop package exists.
- Pure decision engine compiles and passes deterministic regression tests.
- Seeded randomized invariants cover 2000 mixed inventory/store/mission/budget cases.
- Quick/Standard/Combat cash reserve behavior is covered.
- repeated invocation with no consumption buys nothing.
- mission risk raises relevant medical/ammo targets.
- manual targets remain authoritative.
- inventory bloat suppresses novel materials and reduces discretionary demand.
- installed-equipment-compatible novel ammo excludes unrelated novel ammo.
- no equipment match permits at most one conservative novel-ammo fallback.
- budget truncation prioritizes critical stock.
- discount ranking and deterministic ordering are covered.
- current upstream Barotrauma API contract checked at
  `FakeFishGames/Barotrauma@7a1781da463d2cb955f56aa212e5ae047459745f`
  (current v1.15.38.1 source line).
- current `ItemContainer.CanBeContained(ItemPrefab)` path matches both item identifiers and tags via RelatedItem, so modded tag-based ammo compatibility is supported by the planned adapter.
- local recon PowerShell parses and is statically gated as read-only toward the QuickBuyAll package.

## Local-only remaining work

When the owner's PC/tunnel returns:

1. Run `scripts/quickbuyall_v16_local_recon.ps1`.
2. Re-read the exact configured v1.5 DLL, source/project path, state file and rollback DLLs.
3. Merge `quickbuyall_v16_engine/SmartPolicy.cs` into the existing QuickBuyAll source tree.
4. Wire existing v1.5 inventory/store/learning data into `StockSignal`; keep v1.5 as authority for EMA/peak/near-empty/manual targets and cross-store offer selection.
5. Add mission-risk and installed-equipment compatibility extraction from current game APIs.
6. Compile v1.6 with zero errors.
7. Run `QUICKBUYALL_V16_LOCAL_ACCEPTANCE.md`.
8. Only after local behavior PASS, switch the existing QuickBuyAll assembly reference to v1.6 on game restart.

Do not mutate r20 collection or publish a new Workshop item for this work.
