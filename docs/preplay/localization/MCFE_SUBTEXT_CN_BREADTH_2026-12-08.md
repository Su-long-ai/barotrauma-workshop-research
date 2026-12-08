# MCFE subtext CN controlled breadth — 2026-12-08

GitHub Actions run **48117012714** validates `QYZ MCFE Subtext CN Runtime 1.0` across three deliberately selected current MCFE submarines on Barotrauma 1.15.34.1 Windows Dedicated Server.

All three jobs require:
- requested submarine equals final selected submarine;
- MCFE + LuaCs + QYZ support loaded;
- one real `Round started.`;
- cumulative exact patches > 0;
- post-patch target residual = 0;
- severe errors = 0.

Results:

| Submarine | Cumulative patches | Residual | Severe | Result | Artifact |
|---|---:|---:|---:|---|---|
| Black_Jackson_Revenge | 4 | 0 | 0 | PASS | ID 16193034446 / SHA-256 `de395ceb98dd8bc5099cc43778f15910ca6c44efe50c31a0c84817d9233b495c` |
| Large_Mongolian | 11 | 0 | 0 | PASS | ID 16194435041 / SHA-256 `5507149fe6539efe5a3c69152de652e652a1ec7c35384532501da2d05e22bc86` |
| R-30_Mongolian | 8 | 0 | 0 | PASS | ID 16191124767 / SHA-256 `70f7de99ef56dd5df5d578a519b0a722dc47193f8b7b8a2b79868574b0544081` |

This resolves the wave-1 anomalies:
- the earlier Black autorun omission did **not** reproduce;
- the earlier Coalition_LargeMongolian failure was a bad controlled-sub selection (server stayed on Azimuth), not a localization failure.

Gate interpretation:
- G0 PASS_EXACT
- G1 PASS_PROFILE
- G2 PASS_PROFILE
- representative exact-ItemLabel breadth: PASS_PROFILE
- G7 lifecycle: **still PENDING** because these are separate server processes, not repeated StartRound/EndRound in one process
- graphical client visibility/quality: LOCAL_GATE
- CircuitBox labels, selection metadata and G8: still open
