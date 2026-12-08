# Fleet continuation log V1

## 2026-12-08 11:55 +08:00 — active 8-ship fleet accepted; successor substitution phase

Canonical active state:
- `ACTIVE_FLEET_INDEX_V1.json` = `ACCEPTED / EXTENDED_8SHIP_DTVN`.
- Active profile: `profiles/QYZ_FLEET_RUNTIME_ACCEPTED_PLUS_DTVN_V1.xml`.
- Exact role shape: 2 ATTACK / 2 BATTLESHIP / 2 CARRIER / 2 SUPPORT.
- Full V4 + DTV-N exact 8-vessel runtime: PASS for all 8; every vessel reached exact selection + real round start with zero hard runtime errors/rejections.
- DTV-N generated Chinese package: zero visible literal-English after generation; carrier closure 4/4 real Player craft.
- DTV-N child craft runtime: Bomber Drone, N-01 Shuttle, Recon Drone, DPV - 1 all individually exact-selected and round-started PASS.

Carrier hardening already closed:
- 海夜曲级洋誓歌号: 6/6 linked craft resolve to real Player .sub files.
- S7 SWARMER: 0/4 linked craft resolve in current RCP root -> HOLD_DANGLING_LINKED_CRAFT.
- Humpback Großreinigung: 0/3 linked craft resolve -> HOLD_DANGLING_LINKED_CRAFT.
- Raw LinkedSubmarine counts are not sufficient carrier evidence; current finalizer requires verified craft closure.

Current high-value successors:
- BATTLESHIP `红晨T级超重型潜艇` (3844743799): exact 1.15.34.1; generated CN package removes the four visible-English labels; isolated EA+TSM runtime PASS. Next gate is full V4 + DTV-N equal-size substitution for weaker current battleship.
- ATTACK `狮子座~Leo` (3724580862): exact 1.15.34.1; zero literal-English without translation; isolated EA+TSM runtime PASS.
- ATTACK `金牛座~Taurus` (3724580862): exact 1.15.34.1; one visible phrase translated by deterministic local recipe; zero literal-English after generation; isolated EA+TSM runtime PASS.
- Leo/Taurus next gate is full V4 + DTV-N equal-size substitution for weaker current attack slot.

Promotion rule:
- Do not replace an accepted ship from isolated evidence alone.
- Candidate must pass the exact active full-V4 composition with DTV-N, with the roster kept at eight vessels and 2/2/2/2 roles.
- Promotion requires exact vessel selection, real round start, zero hard runtime errors/rejections, Chinese gate closure, and no new dependency/profile conflict.
- If a candidate passes but creates a meaningful performance or integration regression, retain it as an optional profile rather than discarding it.

The fleet line is now in successor/hardening mode, not discovery mode. Do not restart the 2601-vessel sweep unless a new evidence defect invalidates the current ranking facts.

