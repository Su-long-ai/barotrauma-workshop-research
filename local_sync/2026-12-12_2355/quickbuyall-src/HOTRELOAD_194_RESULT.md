# QYZ Quick Buy All v1.9.4 Hot Reload Result

Completed: 2026-12-12

## Release

- Workshop item: 3854340017
- Workshop owner readback updated: 2026-12-12 23:25:59 +08:00
- Published version: 1.9.4
- Client Loader SHA-256: 9118990A68ADA54337BF1BCF8A4BA69070B034BE861F72D4E8D002455BAB1B2D
- Runtime SHA-256: 82113F259BBAECBCBD5BC2B9DBDF18CCDD264476452F27954E552B51C0291415

## Hot-reload lifecycle

- Normal replacement 9.9.3 -> 9.9.6: PASS
- Old collectible AssemblyLoadContext reclaimed: PASS
- Intentional Init failure 9.9.7: automatic rollback to 9.9.6 PASS
- Rollback status retains failure reason: PASS
- Simulated process death during replacement: startup restores .previous.dll before Runtime load PASS
- .next.dll and transaction marker cleanup: PASS
- Client/Server build intermediate isolation via Directory.Build.props: PASS
- Client Loader build: 0 warnings / 0 errors
- Server Loader build: 0 warnings / 0 errors
- Production Runtime build: 0 warnings / 0 errors

## Logistics regression

- Adaptive logistics: 25/25 PASS
- Exact-prefix safe SELL: 11/11 PASS
- Trade classifier / surplus policy: 67/67 PASS

## Local state

- Workshop/local on-disk package is mirrored to 1.9.4 Loader + Runtime.
- Local approval entries for both new DLL hashes are present.
- The Barotrauma process that started at 22:15 still has v1.9.3 QuickBuyAll_v192.dll loaded in memory and remains responsive.
- Do not restart it automatically. The next normal plugin/game reload performs the one-time 1.9.4 bootstrap. After that, Runtime-only updates use buyhotreload / buyreload.
- Remaining live verification after bootstrap: buyhotstatus, buycoverage with unaccounted=0, preview, one controlled real BUY/SELL transaction.
