# BAROTRAUMA_3D V4 client acceptance — in progress

Status: **PASS**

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

## C# reference-pollution blocker — 13:42 +08:00

Formal PASS is **blocked** despite successful 3D rendering and Chinese UI.

Final authoritative-profile restart evidence:
- corrected authoritative profile reactivated successfully;
- accepted save reloaded;
- F8 switched the live save into true first-person 3D again;
- corrected root-then-patch order still rendered Chinese Barotrauma 3D Mod Settings after restart;
- client closed gracefully and wrote `DebugConsoleLog_Client_12072026_1341.txt`.

Material runtime audit then found a new blocker:
- post-smoke collector: **pass=false**, **materialErrorCount=50**;
- **20 CS0433** instances all reference duplicate `IgnoresAccessChecksToAttribute` existing in both `Barotrauma3D.Workshop, Version=0.1.5.0` and `MonoMod.Utils 25.0.11`;
- affected later LuaCs `InternalsAwareAssembly` compilation includes:
  - Enhanced Loading;
  - 显示物品属性-可显示详细信息;
  - Movable and Sellable Wrecks;
  - Barotrauma Performance & Anti-Rubberband / Rebound Guard;
  - T.S.M MISSIONS-问君此去几时还.
- visually working 3D therefore does **not** qualify as route PASS while these later C# packages fail to compile.

This is the same class of reference-pollution failure previously proven for IQI, but the polluting assembly is now `Barotrauma3D.Workshop.dll`.

Next mitigation order:
1. A/B Barotrauma 3D root/patch after all other C# packages but before LuaCs;
2. A/B root/patch after LuaCs;
3. if ordering cannot isolate the preloaded assembly, derive a minimal-loss 3D profile that removes only conflicting `InternalsAwareAssembly` packages;
4. only consider a local rebuilt/patched Barotrauma3D assembly if a trustworthy source/build route is available.

## Pollution mitigation A/B-1 — 13:47 +08:00

A non-destructive order-only mitigation is now proven.

Test order:
- keep all 17 Workshop items;
- keep all 2 QYZ Local packages;
- move Barotrauma 3D root 3847199015 + Chinese patch 3850639038 from the early profile position to **after T.S.M 2852411866 and immediately before LuaCs 2559634234**;
- preserve root-before-patch for Chinese override behavior.

Independent client startup reached the main menu and then exited gracefully. New log:
- `DebugConsoleLog_Client_12072026_1347.txt`
- Package Error: **0**
- Compilation failed for assembly: **0**
- CS0433: **0**
- Unhandled Exception: **0**
- Fatal Error: **0**

Therefore the earlier reference pollution is order-sensitive and can be eliminated without dropping Barotrauma 3D or any of the five affected C# packages.

The authoritative `QYZ_TEST_BAROTRAUMA_3D_V4.xml` is now updated to this late root-then-patch placement. Current-Workshop validation for this profile reports:
- pass=true;
- errors=0;
- warnings=0;
- all 6 declared dependency-order checks pass.

Next: re-activate from the corrected authoritative profile and repeat save-load / F8 true-3D / F7 view / movement-look / Chinese Mod Settings / post-smoke audit before formal PASS.

## Pollution mitigation A/B-1 full-load verdict — 13:53 +08:00

The earlier main-menu-only result was a false positive for acceptance.

Full authoritative-profile restart from the reordered profile (Barotrauma 3D root + Chinese patch after T.S.M and before LuaCs) completed the functional path again:
- accepted save loaded;
- first-person 3D rendered;
- third-person 3D and movement worked;
- Chinese Barotrauma 3D settings remained correct.

However the final log `DebugConsoleLog_Client_12072026_1353.txt` proves the order does **not** isolate the assembly once LuaCs enters the full running state:
- Package Error: present;
- Compilation failed for assembly: present;
- CS0433 duplicate `IgnoresAccessChecksToAttribute`: present;
- same affected later runtime-CSharp packages as before;
- post-smoke collector remains `pass=false`.

Conclusion: **A/B-1 FAIL**. Reaching the main menu without errors is insufficient; full save-load/running-state evidence is mandatory for this route.

Next: A/B-2 places Barotrauma 3D root + Chinese patch after LuaCs and repeats a full save-load/runtime audit.

## A/B-1 correction — 13:53 +08:00

The earlier “late-before-LuaCs” mitigation is **not sufficient for a playable round**.

Why the first A/B looked clean:
- the independent run was stopped at the main menu;
- LuaCs had not yet entered its gameplay CSharp running state, so the runtime `InternalsAwareAssembly` compile wave had not occurred.

Authoritative full re-acceptance from that same order then:
- loaded `存档 0`;
- entered true 3D via F8;
- switched to third person via F7;
- confirmed W/D + mouse-look movement;
- confirmed Barotrauma 3D Mod Settings remained Chinese;
- then wrote `DebugConsoleLog_Client_12072026_1353.txt`.

The full-round log reproduces the blocker:
- Package Error: **5**
- Compilation failed for assembly: **5**
- CS0433: **20**
- duplicate type remains `IgnoresAccessChecksToAttribute` in `Barotrauma3D.Workshop 0.1.5` and `MonoMod.Utils 25.0.11`.
- affected packages remain Enhanced Loading, item-details mod, Movable and Sellable Wrecks, Rebound Guard, and T.S.M.

Therefore formal PASS remains blocked. Main-menu-only logs are no longer accepted as sufficient evidence for this class of issue.

Next A/B:
- move LuaCs before Barotrauma 3D root/patch;
- load the campaign save;
- require LuaCs gameplay CSharp running state and 0 CS0433 before evaluating 3D render.

## A/B-2 — LuaCs before Barotrauma 3D — FAIL — 13:58 +08:00

Strict test order:
- T.S.M 2852411866;
- LuaCsForBarotrauma 2559634234;
- Barotrauma 3D 3847199015;
- Barotrauma 3D Chinese patch 3850639038.

The client was clean-started after confirming no Barotrauma process existed, then `存档 0` was loaded into a playable round. The resulting independent log is `DebugConsoleLog_Client_12072026_1357.txt`.

Result after `LuaCs running state entered`:
- Package Error: **5**
- Compilation failed for assembly: **5**
- CS0433: **20**
- same duplicate `IgnoresAccessChecksToAttribute` between Barotrauma3D.Workshop 0.1.5 and MonoMod.Utils 25.0.11.
- same five affected runtime C# packages.

Conclusion:
- placing LuaCs before the 3D assembly does **not** prevent Barotrauma3D.Workshop from entering the later runtime compiler reference set;
- pure load-order mitigation is exhausted.

Next experiment is minimal-loss isolation: remove only the five packages empirically proven to fail under the 3D reference pollution, while preserving the rest of the rich route and 3D itself.

## Pollution mitigation A/B-2 verdict — 13:57 +08:00

Moving Barotrauma 3D root + Chinese patch after LuaCs does **not** solve the reference pollution.

Observed full client path:
- startup completed, but much slower than the normal ordering;
- accepted save became playable;
- F8 still entered true first-person 3D;
- Barotrauma3D renderer initialized successfully.

Latest log `DebugConsoleLog_Client_12072026_1357.txt` still reproduced the same material errors at LuaCs running-state compilation:
- Enhanced Loading compilation failure;
- item-details compilation failure;
- Movable and Sellable Wrecks compilation failure;
- Performance & Anti-Rubberband compilation failure;
- T.S.M compilation failure;
- repeated CS0433 against Barotrauma3D.Workshop and MonoMod.Utils.

Conclusion: **A/B-2 FAIL**. Package ordering cannot isolate the duplicate type because the Barotrauma3D plugin assembly is already loaded before LuaCs compiles InternalsAwareAssembly packages.

Next: preserve the full 17-item route by testing a reproducible Mono.Cecil repair that retargets Barotrauma3D's assembly-level IgnoresAccessChecksToAttribute to the public MonoMod.Utils implementation and removes the duplicate embedded type.

## A/B-3 — minimal-loss isolated 3D route — PASS at runtime compiler boundary — 14:01 +08:00

A/B-3 removed only the five packages empirically proven to fail once `Barotrauma3D.Workshop.dll` enters the LuaCs runtime compiler reference set:
- 3623124595 — Enhanced Loading;
- 3783463427 — 显示物品属性-可显示详细信息;
- 2772926011 — Movable and Sellable Wrecks;
- 3848036735 — Barotrauma Performance & Anti-Rubberband / Rebound Guard;
- 2852411866 — T.S.M MISSIONS-问君此去几时还.

Everything else was retained, including:
- Barotraumatic + Chinese support;
- Enhanced Armaments + Chinese support;
- Shadow Culling;
- BetterFabricatorUI;
- Artifacts and Ruins Enhanced;
- Beacons Extended;
- ADV Beacon Stations;
- LuaCs;
- Barotrauma 3D + Simplified-Chinese patch.

Resulting route: **12 Workshop + 2 Local**.

The A/B loaded a playable campaign far enough for `LuaCs running state entered`. Independent log `DebugConsoleLog_Client_12072026_1400.txt` reports:
- Package Error: **0**
- Compilation failed for assembly: **0**
- CS0433: **0**
- error CS: **0**
- Unhandled Exception: **0**
- Fatal Error: **0**

The 58 `tsm_* location type` warnings are expected old-save residue because the test reused a campaign originally created with T.S.M. They are not presentable as release evidence for this isolated route, so formal acceptance will use a **new campaign created under the isolated profile**.

Authoritative BAROTRAUMA_3D V4 is now intentionally reduced to this 12-Workshop isolated route rather than pretending incompatible runtime-CSharp packages are supported.


## Final patched full-route acceptance — 14:08 +08:00

Preferred route: **17 Workshop + 2 Local**, with the deterministic Barotrauma3D attribute repair.

Patch facts:
- original SHA256: `14BD63D7B5918A1E51103B8AD4CC42BBDA9E90C94CD39E1D23B78E2CB1039AD4`;
- patched SHA256: `6923E111B2CDB7123736DECE6ADE3D82B0E183619C8764A49C011E6B1CA3468C`;
- duplicate local `IgnoresAccessChecksToAttribute` removed;
- assembly-level attribute retargeted to public MonoMod.Utils 25.0.11;
- patch script backs up, hash-gates, validates and is idempotent.

Final clean run:
- accepted save loaded;
- LuaCs running state entered;
- previous five C# compile failures absent;
- first-person 3D worked;
- movement worked;
- third-person 3D worked;
- Chinese settings ordering remains correct;
- graceful exit;
- `DebugConsoleLog_Client_12072026_1408.txt`: 0 material errors;
- 2-minute smoke collector: `pass=true`.

Formal artifacts:
- `BAROTRAUMA_3D_V4_CLIENT_ACCEPTANCE_V1.json`
- `BAROTRAUMA_3D_V4_CLIENT_ACCEPTANCE_V1.md`

The 12-item isolated route is retained as `profiles/QYZ_TEST_BAROTRAUMA_3D_ISOLATED_FALLBACK_V4.xml`.
