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

## Functional/render/localization checkpoint — 13:36 +08:00

Confirmed in the live Windows client:
- accepted campaign save loaded successfully under BAROTRAUMA_3D V4;
- Barotrauma 3D plugin log reports renderer ready and first-person camera available;
- physical-scan-code F8 switched the playable round from 2D to a true first-person 3D ship interior;
- F7 switched the same live round to third-person 3D;
- W/D movement and mouse look changed the live 3D scene, confirming this is not a static renderer-only path;
- standard Chinese NPC/chat/task UI remained visible around the 3D view.

Localization regression found and fixed:
- original V4 profile placed Workshop 3850639038 (Barotrauma 3D Chinese patch) before root 3847199015;
- live Mod Settings therefore showed English root strings such as MOVEMENT / Forward / Backward;
- the Chinese patch itself contains the full Simplified-Chinese keys, including movement, camera, graphics, water and volumetric settings;
- A/B test swapped the active order to root 3847199015 first, patch 3850639038 second;
- after a complete client restart, Mod Settings rendered Chinese labels including 移动 / 向前移动 / 向后移动 / 向左横移 / 向右横移 / 攀爬或向上游 / 疾跑或离开梯子;
- authoritative `profiles/QYZ_TEST_BAROTRAUMA_3D_V4.xml` has now been corrected to the empirically working root-then-patch order.

Validation:
- `validate_profiles_v4.py D:\steam` reports BAROTRAUMA_3D profile pass=true, 0 errors, 0 warnings;
- all 6 dependency-order checks for this profile pass;
- the validator's overall exit remains nonzero only because other optional profiles are not all downloaded to this Windows machine; its temporary global output was restored rather than committed.

Evidence currently captured:
- `evidence/BAROTRAUMA_3D_V4_MAIN_MENU.jpg`
- `evidence/BAROTRAUMA_3D_V4_PLAYABLE_SCENE.jpg`
- `evidence/BAROTRAUMA_3D_V4_3D_MODE.jpg`
- `evidence/BAROTRAUMA_3D_V4_THIRD_PERSON.jpg`
- `evidence/BAROTRAUMA_3D_V4_MOVEMENT_LOOK.jpg`
- `evidence/BAROTRAUMA_3D_V4_SETTINGS_CN.jpg`

Next:
1. close the A/B client cleanly;
2. re-activate the corrected authoritative V4 profile;
3. full restart/reload;
4. reconfirm true 3D toggle and Chinese Mod Settings;
5. collect material-error evidence;
6. promote to formal PASS/FAIL.
