# BAROTRAUMA_3D V4 client acceptance — in progress

Status: **IN PROGRESS**

Checkpoint: 2026-12-07 13:14 +08:00.

Confirmed so far:
- Barotrauma 1.15.34.1, Windows client, Simplified Chinese.
- BAROTRAUMA_3D V4 requires 17 Workshop items and 2 baseline QYZ local Chinese support packages.
- Initial local audit found 15/17 Workshop items present.
- Missing items were:
  - 3847199015 — Barotrauma 3D
  - 3850639038 — Barotrauma 3D 汉化补丁
- Both missing items were subscribed/downloaded through the logged-in Steam client.
- Barotrauma 3D current local root: modversion 0.1.5, gameversion 1.15.34.1, ~180 MB.
- Chinese patch current local root: modversion 1.0.0, gameversion 1.15.34.1.
- Post-sync audit: **17/17 present, 0 missing**.
- install_active_profile_windows.ps1 dry-run: PASS.

Next:
1. install BAROTRAUMA_3D V4;
2. launch client and verify 3D render path;
3. inspect Chinese patch in actual UI/render interaction;
4. load accepted campaign save and confirm movement/camera/render stability;
5. restart/reload and collect material-error evidence;
6. promote to formal PASS/FAIL artifact.

## Activation checkpoint — 13:19 +08:00

- Barotrauma imported both new Workshop subscriptions into its own Installed cache.
- Added reusable `scripts/activate_active_profile_windows.ps1` with dry-run, process guard, installed-package validation, config backup, exact profile-order activation and post-write verification.
- First implementation exposed a PowerShell XML attribute/name collision; verification stopped the bad write and the pre-write backup restored the original config.
- Fixed parser to use `LocalName/GetAttribute()`; dry-run then resolved exactly 19 regular packages.
- BAROTRAUMA_3D V4 activation completed successfully: 17 Workshop + 2 Local.
- 3847199015 root active: yes.
- 3850639038 Chinese patch active: yes.
- BetterHealthUI root 3231293294 active: no.
- Activation backup: `_QYZ_Backup/activation-20261207-131906`.

Next: launch the full 3D profile and perform render/camera/input/localization/save-reload/runtime-error smoke.
