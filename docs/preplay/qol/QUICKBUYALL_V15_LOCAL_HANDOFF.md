# QuickBuyAll v1.5 local handoff for v1.6

Status: historical local state to be re-read before mutation.

## Known prior local state

- Active package directory: `D:\steam\steamapps\common\Barotrauma\LocalMods\QuickBuyAll`.
- v1.4 was compiled with zero errors and configured from `LocalMods\QuickBuyAll\bin\QuickBuyAll_v14.dll`.
- v1.3 and v1.4 DLL generations were retained for rollback when v1.5 was installed.
- v1.5 was compiled with zero errors and installed; the running session at that time still required a restart to load it.
- v1.5 persists adaptive learning to `smart_stock_state.json`.
- User-facing controls previously recorded:
  - F8
  - `buyall` / `buyallstation`
  - `buyallstore`
  - `buystatus`
  - `buyprofile`
  - `buytarget <itemID> <quantity|auto|0>`
  - `buyresetlearning`

## v1.5 behavior to preserve

- counts onboard inventory plus pending delivery;
- learns only from actual inventory decline between replenishment cycles;
- repeated F8 without decline must not create fake demand;
- EMA plus recent peak consumption;
- near-empty pressure;
- abnormal mass inventory/submarine changes rebuild or protect the baseline;
- essential/survival priority before discretionary demand;
- cheaper duplicate-store offer is preferred;
- insufficient funds buy the highest-priority subset;
- historical protections:
  - absolute item cap: 6500
  - managed/purchasable cap: 3500
  - learned target cap: 1200
  - manual target cap: 2500

## Missing cloud evidence

The exact v1.5 source `.cs` path, project file and build command were not persisted in the repository. Do not guess them.

When local access returns, run:

`scripts/quickbuyall_v16_local_recon.ps1`

It performs a read-only inventory of the QuickBuyAll directory, hashes DLL/config/source candidates, finds command strings, and emits a JSON report under the temp directory. Only after this readback should v1.6 be merged and compiled.

## v1.6 cloud-ready pieces

- `docs/preplay/qol/QUICKBUYALL_V16_SMART_DELTA.md`
- `docs/preplay/qol/quickbuyall_v16_engine/SmartPolicy.cs`
- `docs/preplay/qol/quickbuyall_v16_engine/PolicyTests.cs`

The cloud engine intentionally accepts v1.5's already-computed `ExistingTarget`; therefore it does not duplicate or replace the existing learning/manual-target implementation.
