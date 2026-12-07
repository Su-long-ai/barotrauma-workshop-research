# Reduced delivery scope — 2026-12-07

The one-day collection work is now deliberately capped. The project will **not** expand into full client acceptance of every V4 profile before the first usable release.

## Release core

1. **NEUTRAL V4** — formal Windows client PASS.
2. **BETTER_HEALTH_UI V4** — formal Windows client PASS.
3. **BAROTRAUMA_3D V4** — formal Windows client PASS with reproducible hash-gated assembly patch.

These three routes form the accepted first release surface.

## Near-complete optional routes

### KUBEK V4

Keep as the next optional route, but do not block the core release on it.

Current closure:
- Workshop 3822006749 is current 3.5.2;
- 309/309 XML text keys translated;
- 0 missing / 0 extra / 0 placeholder mismatch;
- deterministic display-only direct-UI patch covers 253/253 known direct render occurrences;
- patch changes display strings only (`logic_changes=0`);
- exact 16 Workshop + 3 Local profile content is present.

Remaining gate: one foreground client regression with patched settings UI visible, save load, movement/runtime, graceful exit and latest-log scan. Until then status remains **IN PROGRESS**, not PASS.

### REAL_SONAR V4

Keep as a quick optional route after Kubek.

Current static closure:
- Real Sonar Community Update 2.4.0;
- gameversion 1.15.34.1;
- English/Simplified-Chinese text keys: 123/123;
- missing Chinese keys: 0;
- placeholder mismatches: 0;
- Simplified-Chinese NPC conversation file is shipped by the mod;
- all required Workshop and local support content for the profile is present.

Remaining gate: one short client smoke. Do not perform a broad localization rewrite unless that smoke shows material visible English.

## Deferred profiles

The following remain preserved in the 145-item collection/profile system but are **deferred from the first release acceptance workload**:

- TACTICAL_SONAR
- NTCS_ISOLATED
- EK_REMASTERED
- VWO_ISOLATED
- BAROVERHAUL_ISOLATED
- COL_ISOLATED

Do not spend release-blocking time downloading/testing these before the core release is packaged. Existing profile definitions, localization artifacts and server/runtime evidence stay in the repository for later continuation.

## Release rule

Do not reopen broad Workshop discovery. Do not require 11/11 client profile acceptance for the first usable collection. Prioritize a stable default, a small number of proven optional routes, deterministic switching/rollback, and clear evidence.
