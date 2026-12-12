# QYZ Quick Buy All 1.9.5 — GitHub Dedicated Server Acceptance

Date: 2026-12-12
Final workflow run: 48995585817
Head commit tested: bb80458b05f3b86de918ea1386efbf5c72bb782f
Source fix commit: b2e4cf693338e3f64d91c773e37824da897e039f
CI hardening commit: 5360e138385c4b0e4c690f3324a4a79d9ffed1ad
Artifact: 16625811817

## Result

**PASS**

The workflow installed the current Barotrauma dedicated server from SteamCMD and ran against:

- Barotrauma Dedicated Server 1.15.38.1
- ReleaseLinux
- branch release/dlc-hotfix-1
- revision 3e91b3ac4d

## Regression suites

- Adaptive logistics: 25/25 PASS
- Safe exact-prefix SELL: 11/11 PASS
- Trade classifier / commodity policy compiled against the real DedicatedServer assemblies: 72/72 PASS
- DedicatedServer probe plugin build: 0 warnings / 0 errors
- Server start #1: PASS
- Server runtime probe #1: PASS
- Server start #2: PASS
- Server runtime probe #2: PASS
- Probe #1 and #2 deterministic equality: PASS
- Fatal / unhandled / probe-failure log scan: PASS

## Real server ItemPrefab scan

First and second server runs returned the same result:

- total_prefabs: 1335
- adaptive_prefabs: 458
- utility_prefabs: 85
- utility_learnable: 0
- nonutility_adaptive_prefabs: 373
- nonutility_not_learnable: 0
- unaccounted: 0
- bad_utility: []
- bad_adaptive: []

This closes the live-audit defect where structural/station loading changes could inflate learned demand for wires, switches, detectors, displays, and other Utility/building components. Utility items retain only their static reserve target; medical, ammunition, materials, critical consumables and other genuine consumables remain adaptive.

## Notes

The first cloud run was blocked by a SteamCMD cold-cache Missing configuration error before the server installed. The CI was hardened with bounded install retries and Linux runtime preparation. The second run installed and launched the server but exposed missing plugin Authors metadata; that metadata was added. The third run is the final acceptance run above and completed successfully end-to-end.
