# QOL / UI / campaign-convenience route — live state

Authority baseline: `latest-unrestricted-cn-2026-12-07` @ `22a6604ce6b97f2c7fc4f041d540a08f8030d233`.

Cross-route evidence is read from current integration/compat branches only when newer than the authority baseline. Historical `LOAD_ORDER_V2.csv` and the never-committed `OPTIONAL_QOL_V2.csv` are not fact sources.

## Inherited accepted baseline

- Barotrauma 1.15.34.1, Windows client, Simplified-Chinese-first.
- NEUTRAL V4 is the integration baseline.
- BetterHealthUI V4 is inherited **Windows CLIENT PASS**: 17/17 packages, medical/settings UI, Chinese, save reload and full restart passed, 0 material errors.
- BetterFabricatorUI 2811300302 is MAIN and already participates in accepted NEUTRAL V4.
- Improved Quick Interactions 3702794488 remains HOLD for proven C# compilation pollution.

## Primary lane

- ConditionBars fixed 3847124130: actual current source audited; local 4-key Simplified-Chinese delta built and static-gated; integration Dedicated Server + true round-start PASS with 0 compile/package errors; **client interaction-label/fabricator regression gate remains**.
- Crew Health Display 3715230190: actual DLLs decompiled; integration Dedicated Server + true round-start PASS with 0 compile/package errors; HUD/update hooks are bounded but visible UI/status strings are hard-coded English; **CN-blocked + client performance/overlap gate**.
- BetterFabricatorUI: current 1.4.6 source/current payload audited; **MAIN**.

## Wave 2 completed cloud evidence

- 47891958983: 9/9 live Workshop packages downloaded and structurally parsed, PASS.
- 47893027726: source/decompile behavior audit, PASS.
- 47893320621: exact All Jobs/Wreck XML semantics, PASS.
- 47892953490 and 47893194946: QOL profile/exclusion/CN gates, PASS.

Strongest new candidates:
- Remove GUI Window Position Restrictions: **OPTIONAL_TEST_NEAR_MAIN**.
- QuickInventoryKeys: **OPTIONAL_TEST_HOTKEY_COLLISION**, isolate from toomanybaro first.
- More Orders: **OPTIONAL_TEST_COMMAND_LAYER**; current 1.2.2 payload no longer carries the historical AI-controller patch files, and all 32 current setting/help text keys now have a local Simplified-Chinese delta.
- Wreck Locator: **OPTIONAL_TEST_CONTENT**.
- toomanybaro: useful and Chinese, but legacy build and shared Inventory.UpdateSlot target keep it isolated.

Holds/default exclusions:
- Sort Container UI: stale/crash-history HOLD.
- old All Jobs See Reports XML version: full five-order Override HOLD.
- More Informative Descriptions: **HOLD_DEFAULT_CN_BROAD_PATCH_SURFACE** after exact source capture; broad description-generation/patch surface, no CN, and lower incremental value beside the already-enabled item-detail mod. Its stray `LevelDarkness.lua` exists in the package but is not directly registered by the current filelist.
- Item Finder: optional only, CN-blocked.
- Crew Health: optional only, hard-coded English DLL.

See `evidence/QOL_WAVE2_DEEP_AUDIT_V1.md`, `QOL_CONFLICT_MATRIX_V1.md`, and `QOL_DECISIONS_V1.csv`.

## Active profiles

- ConditionBars fixed + QYZ CN delta
- Crew Health isolated
- accepted BHUI/Condition/Crew combined stress
- Remove GUI isolated
- QuickInventoryKeys isolated
- Medical Icons 2.1.1 + QYZ 37-key CN delta isolated

## Integration runtime sync

- current integration/compat evidence independently passes QOL_CONDITIONBARS, QOL_CREW_HEALTH and QOL_COMBINED at server startup + true round-start with zero compile/package errors or start rejections;
- this closes server/package startup risk only, not client rendering/hotkey/performance/localization acceptance;
- later Actions startup failures produced zero jobs and are treated as CI-platform startup incidents; route validation through the GitHub connector remained 0-error;
- see `evidence/QOL_INTEGRATION_RUNTIME_SYNC_V1.md`.

## Work in flight

- exact current source capture **47894403828 PASS** completed for More Informative Descriptions / More Orders / QuickInventoryKeys;
- More Orders 32-key Simplified-Chinese local support built; isolated profile added;
- wave 3 current-package audit **47894414016 PASS** and deep audit **47895707658 PASS** completed for Ammo Storage, IO Storage, Better XP Rates, JanitorPlus;
- Ammo Storage inherits the military route's current EA pair evidence: 0 exact Item-ID/Override-target collision and 1.15.34.1 Dedicated Server PASS with 0 material errors; QOL does not duplicate that server test;
- IO Storage is held out of the default single-player-oriented QOL stack and only remains a major create-server profile candidate;
- Better XP Rates is technically narrow but CN-blocked by hard-coded DLL settings text; compare other 1,488 XP roots before maintaining a fork;
- JanitorPlus is HOLD_DEFAULT_LOW_VALUE_CN_OVERRIDE;
- wave 4 live-package audit **47896121769 PASS** and deep audit **47897268857 PASS** completed;
- All Jobs See Reports (Lua) is the preferred near-MAIN replacement candidate for the old XML version;
- Medical Icons live payload is 2.1.1 / game 1.15.34.1; exact live text capture **47899039505 PASS** found 37 keys and `QYZ Medical Icons CN Delta 2.1.1` now closes **37/37** without logic changes; only Windows client menu/icon/persistence smoke remains;
- Fabricator Stock Display is native-CN/current but shares the exact `Fabricator.DrawInputOverLay` Prefix target with BetterFabricatorUI, so it is an alternative/combo-stress candidate rather than a second MAIN;
- Storage Icons, Repair Key, Order to Rest, Richer Merchant and Quick Swap Hand~Bag are default HOLD after deep audit;
- wave 5 alternatives audit **47897621149 PASS** and deep audit **47899041352 PASS** completed;
- Extra Info Repair Markers 3755568522 is the strongest new low-interference candidate: 1.15.34.1, native Simplified Chinese, no content Override; **OPTIONAL_TEST_NEAR_MAIN** with isolated profile; rebind its configurable default LeftAlt before combining with More Orders;
- Level Catchup Crew 3725585101 is **OPTIONAL_TEST_PREFERRED_PROGRESSION_CN**: 2.0.6/1.15.34.1, native Simplified Chinese, no XML Override; it wins the default Chinese-first catch-up comparison but does not replace Better XP Rates when raw multiplier semantics are explicitly desired;
- ExtraXP / More XP / Gain XP / Grid Inventory / ItemIO BetterMergeStack / Unconscious Healthbars are default HOLD after deeper global-value comparison;
- Advanced Personnal Inventory remains a major-profile-only candidate, not default QOL;
- Duffelbag Locator remains optional but behind additive Wreck Locator because it owns the vanilla duffelbag definition;
- active isolated profiles now also include Extra Info Repair Markers and Level Catchup Crew;
- Windows client acceptance remains required before promoting newly-added client plugins to MAIN.
- Wave6 low-interference successor audit is continuing on the live Windows machine with the existing local SteamCMD path rather than waiting on zero-job Actions startup failures.

## Wave6 local successor closure

The zero-job Actions startup incident no longer blocks QOL discovery. A separate Windows SteamCMD worktree was used read-only while the user's Barotrauma process remained running; no live game configuration or foreground state was changed.

Current high-value outcomes:
- **AI Gear Up 3851478070**: live payload 1.2.1 / game 1.15.34.1, native client+server C# assemblies, 22/22/22 EN/ZH-CN/ZH-TW keys, zero content Overrides. Preferred successor to old All Crew Suit Up; OPTIONAL pending isolated runtime and Kubek config gate.
- **Let Me Craft It 3586526700**: live root 1.3.1 plus Workshop CN patch. Patch covers 44/46 current English keys; local QYZ 2-key Safety Harness delta closes exact 46/46. OPTIONAL campaign-crafting profile, not default UI.
- **63 Stack 3775764508**: current 1.1 / 1.15.34.1 with native Simplified Chinese; retained as isolated balance-convenience profile rather than default.
- Broad/global mutations (62x Lua, 24-wearable slot override, broad texture vanilla overrides) are HOLD for the current EA/EK-rich ecosystem.
- Hotkey Reload-Swap is HOLD pending its current source config-key bug; no default fork is justified while overlapping inventory alternatives exist.

See `evidence/QOL_WAVE6_LOCAL_DEEP_AUDIT_V1.md` and `evidence/AI_GEAR_UP_KUBEK_COMPAT_GATE_V1.md`.

Wave6 runtime **47974418989 PASS** now additionally closes current-package Dedicated Server + compile/package + true round-start for:
- AI Gear Up standalone;
- Kubek + AI Gear Up composition;
- Let Me Craft It + exact 46/46 CN support composition;
- 63 Stack isolated profile.

All four reached `Round started` with 0 compile/package errors and 0 start rejections. Client/behavior/save/performance gates remain; see `evidence/QOL_WAVE6_DEDICATED_RUNTIME_V1.md`.

## Wave7 current-package pass

Current actual-package audit has produced three new active low-interference tests:
- **Press R to Reload 3413495302** — 1.0.26 / 1.15.33.2, native Simplified Chinese, 0 definitions/Overrides, one client-local control patch; preferred reload successor over Hotkey Reload-Swap.
- **AutoRecycleLoot 3819670743** — 1.0.6 / 1.15.34.1, native Simplified Chinese, event-driven server logic, additive recycler item. The old Barotraumatic Fractal Pylon report is no longer reproduced by the current static code path because the electrical pulse items are world-spawned rather than corpse-inventory items.
- **Display Ruin Map 3426396486** — tiny two-file item override; no exact `handheldstatusmonitor` target hit in current V4 packages, but it remains an ownership-sensitive optional world/UI candidate.

Other successful Wave7 captures:
- Immersive Repairs is major-profile-only after confirming broad core Override ownership.
- Multiplayer crew manager REVIVED is HOLD-default due campaign character/save/control semantics.
- Oxygen Reloader is low-priority optional and must be rebound away from Q if Item Finder is used.

Four discovery candidates (Lootbelt, Sellable Submarines, Pickable Diving Suits, Calic storage containers) still need a complete current package capture before classification.

## Wave7 dedicated runtime closure

GitHub Actions **47976237074 PASS** on current Workshop payloads and Barotrauma 1.15.34.1:
- Press R to Reload profile: server started + true round-start; 0 compile/package errors; 0 start rejections.
- AutoRecycleLoot profile: server started + true round-start; 0 compile/package errors; 0 start rejections.
- Display Ruin Map profile: server started + true round-start; 0 compile/package errors; 0 start rejections.

Artifact `qol-wave7-runtime` ID `16130002717`, SHA-256 `531a3683dbe644159fd166b886b0d4cc1b5f9a1572ebd2c0c86c323a2d41fc6b`.

Remaining higher-layer gates:
- Press R: Windows-client R input and representative EA weapons.
- AutoRecycleLoot: actual loot/economy/Kubek behavior plus a live Barotraumatic FractalPylon regression.
- Display Ruin Map: handheld status monitor / ruin-map behavior.

## Wave8 low-interference successor pass

Actual current Workshop payload audit now separates genuine QOL successors from misleadingly small full-override packages:

- **Simple Scannable Plants 3701257910** is the strongest new world/scanner convenience candidate: 1.1, two files, zero Lua/DLL/Override, only additive EventSets. It supersedes the failed-to-recapture older Lua scanner route for this collection.
- **No Role Balance v2** is HOLD despite only three files because it fully owns all six vanilla Job definitions.
- **Diving Suit Light** is HOLD because its single Override wrapper contains complete copied suit definitions and exactly collides with Enhanced Armaments on `combatdivingsuit`.
- **Enhanced Medical Operation** is current 1.15.34.1 but is a 240-file/575-override medical overhaul with English-only text; it belongs a separate major medical profile, not the QOL default.
- **12 Slots++** is HOLD under the BetterFabricatorUI-centered fabrication lane.
- **Press R GE Compatible Patch** is retained only as Guns Enhanced profile support.
- **Neurotrauma In-Game Guide** is useful but NTCS-only and currently **CN-partial**: 1740 Simplified-Chinese unique keys vs 1896 English, 206 English keys missing from Chinese. Base NTCS remains independently 819/819 closed.

See `evidence/QOL_WAVE8_CURRENT_PACKAGE_AUDIT_V1.md` and `evidence/NT_GUIDE_CN_PARITY_V1.md`.

## Wave8 dedicated runtime closure

GitHub Actions **47978170337 PASS**:
- Simple Scannable Plants current payload downloaded cleanly.
- Dedicated Server started.
- campaign reached true `Round started`.
- compile/package errors: 0.
- start rejections: 0.

Artifact `qol-wave8-runtime` ID `16130723560`, SHA-256 `7f09ee00b9acfaa454ef0bf196dcf392a3d16de06b56d28304b7284fcf0a781b`.

Remaining gate is actual scanner behavior and tag removal after plant detachment.

## Recommended QOL staging runtime closure

The combined `QYZ_TEST_QOL_STAGING_RECOMMENDED_V1.xml` has now passed GitHub Actions **47978560576** on Barotrauma 1.15.34.1 Dedicated Server:
- current Workshop dependency closure: PASS;
- all six QYZ local support packages materialized;
- server startup: PASS;
- true `Round started`: PASS;
- compile/package errors: 0;
- start rejections: 0.

Artifact `qol-staging-runtime` ID `16130994709`, SHA-256 `4b530714946f0897ee6068f0afbe25539673927dd09119d025fd5ff3687e1d7d`.

This makes **Windows-client combined acceptance** the primary remaining gate for the recommended low-interference QOL stack. Neutral V4 is still unchanged.

## Windows staging guard validation

A dedicated non-V4-index staging controller now exists at `scripts/qol_staging_windows.ps1`.

Live-machine guard validation passed while Barotrauma was running:
- read-only Status detected all 10 missing staging Workshop packages and all 6 repository local support packages;
- `SafeToMutate=false`;
- attempted `Sync -DryRun` was rejected with `GAME_OR_SERVER_RUNNING`;
- no staging state/config file was created;
- the running client was not touched.

See `evidence/QOL_STAGING_WINDOWS_GUARD_V1.md`. Actual sync/install/activation remains blocked until the game exits.

## Historical staging + Kubek 3.5.4 runtime closure — superseded

GitHub Actions **47983029005 PASS** tested both the recommended Neutral-derived QOL staging profile and the same staging stack plus Kubek 3.5.4 as it existed at that run:
- both servers started;
- both reached true `Round started`;
- compile/package errors: 0;
- start rejections: 0;
- Kubek local support at that run was **3.5.4**, validated **309/309** Simplified-Chinese keys.

Artifact `qol-staging-runtime` ID **16133139919**, SHA-256 `0c0acde72638a522c2ec7472d72d7e3661ed7e7bfedf6029e80f6d715fe791d9`.

The old QOL stress-profile reference to Kubek CN 3.5.2 was removed and 3.5.4 passed the then-current route gate **47983060806**. This evidence is retained only as history after the Workshop root advanced to 3.5.5.

This historical run closed server/package/round-start composition for Kubek 3.5.4, not the later 3.5.5 root and not client bot/order semantics. See `evidence/QOL_STAGING_KUBEK_RUNTIME_V1.md`.

## Wave9 targeted successor pass

Wave9 stayed inside the existing 1,488 universe and did not restart generic discovery.

Independent GitHub recapture **47983736930 PASS** downloaded and parsed **8/8** current Wave9 payloads after the Windows SteamCMD pass had produced misleading generic `Failure` statuses. Artifact `qol-rolling-wave9` ID **16133947783**, SHA-256 `140b49a26fa45e9f8b61bba43dbb0f8193677a72de451d4475cd636ac76c1a1b`.

Strongest result:
- **Missing No 3716489248** is now **OPTIONAL_TEST_STABILITY_CN_BLOCKED**, not capture-pending. Current 1.0.3 package has 2 DLLs and zero content definitions/Overrides. ILSpy audit proves its fail-soft behavior is limited to ClientNetError 0/1 around `GameClient.ReportError`, `ClientEntityEventManager.Read` and `GameServer.HandleClientError`; other server error values restore the message position and return to vanilla handling. Dedicated runtime **47984162711 PASS** reached true `Round started` on 1.15.34.1 with 0 compile/package errors and 0 start rejections. Its warning modal is hard-coded English and includes a profane dismiss label, so code-level localization/UX plus Windows missing-entity reproduction remain promotion blockers. Artifact `16133934347`, SHA-256 `5c357f3c4288b64bf3ceb0bc35a90fcc6e61a81a1e14a9b5fed7401dd90bdc44`.

Other Wave9 package outcomes:
- **Soundproof Walls 2.0**: 49 files / 6 DLLs, native Simplified Chinese, zero content definitions/Overrides; subsystem-scale audio route, not default QOL.
- **Enhanced Immersion Zoom**: 1.0.5 / 1.11.5.0, one Lua hook + one patch; default HOLD for camera-state risk.
- **Better Charging**: 1.5 / 1.13.4.0; owns battery, chargingdock and both oxygen shelf definitions; gameplay/balance OPTIONAL, not default QOL.
- **Traumatic Presence**: 17 files / 7 DLLs, English-only; default HOLD external presence.
- **Sandbox Menu**: 1.23.25, native Simplified Chinese, 6 Lua hooks + 1 patch; default HOLD debug/admin profile.
- **In Game Character Customizer**: current **1.4.1 / 1.15.34.1**, shipped client/server C# source, zero content definitions/Overrides; major cosmetic OPTIONAL with client/permission gate.
- **Cloaker**: 1.6, native Simplified Chinese, no code; current installed Workshop XML scan found 0 `Cloaker` hits; low-priority cosmetic OPTIONAL.

No Wave9 root was added to the recommended default staging stack. See `evidence/QOL_WAVE9_SUCCESSOR_AUDIT_V1.md` and `evidence/MISSING_NO_DEEP_AUDIT_V1.md`.

The current recommended staging focus remains BetterHealthUI, ConditionBars Fixed, Remove GUI Restrictions, QuickInventoryKeys, All Jobs Lua, Medical Icons, More Orders, Press R and Simple Scannable Plants.

## Wave10 stability/network successor pass

GitHub Actions **47984680030 PASS** downloaded/parses 4/4 current roots. Exact small-source capture **47985075648 PASS** produced artifact `qol-rolling-wave10` ID **16132764866**, SHA-256 `6361b5941da98607e3380e6132474a1a37b6fe90168475d327bdb9334d73ebdf`.

- **Dont Open Debug Console On Errors 2807566753** — **OPTIONAL_TEST_NEAR_MAIN_CLIENT_ONLY**. Current 1.0.6 / 1.15.33.2. Client-only Lua Before+After patches `DebugConsole.ThrowError`; it preserves the user's prior console-open state when `createMessageBox=false` and does not suppress errors/message boxes. No custom visible text. Isolated profile added; only a Windows error-trigger smoke remains.
- **Don't Crash 3462357985** — **HOLD_DEFAULT_BROAD_EXCEPTION_SUPPRESSION**. Current 1.1.0 / 1.15.33.2. Its client/server Harmony finalizers wrap `GameMain.Update`, `GameMain.Draw`, and `GameServer.Update`, suppress arbitrary lifecycle exceptions until a 100-frame error queue saturates and run simplified Update/Draw paths meanwhile. This can preserve a partially-failed state and harms freeze/desync attribution; diagnostic experiment only.
- **NetworkTweaks 3329396988** — **HOLD_DEFAULT_GLOBAL_NETWORK_POLICY**. Exact source globally rewrites health/position/event/hull sync intervals, event/kick/removal timing, round-start sync duration and mid-round sync timeout. It overlaps ReboundGuard/performance ownership and is declared against 1.5.9.2.
- **Disconnect Kill And Stun Remover 2658872348** — **OPTIONAL_MP_SEMANTICS_LEGACY**. Exact implementation is one call, `Game.DisableDisconnectCharacter(true)`; tiny but deliberately changes multiplayer disconnect semantics and is declared against 1.0.13.2.

The stability-risk ordering is now evidence-based: presentation-only No-Debug-Console < narrow Missing No fail-soft < explicit disconnect semantics < global NetworkTweaks policy < broad Don't Crash exception suppression.

See `evidence/QOL_WAVE10_STABILITY_AUDIT_V1.md`.



## Kubek 3.5.5 live-root migration

A fresh read of the user's installed Workshop root `3822006749/filelist.xml` confirms the live package is now **Kubek 3.5.5 / game 1.15.34.1**, expectedhash `2EDFB575D921952972638210923B8DAB`.

Current global-compat translation-drift validation independently produced `QYZ Kubek CN Full 3.5.5`:
- root keys: **309**
- previous 3.5.4 support keys: **309**
- carried keys: **309**
- missing keys: **0**
- retired keys: **0**
- placeholder errors: **0**
- contains code: **false**
- translation text reused unchanged: **true**

The QOL branch now:
- carries local support `QYZ_Kubek_CN_Full_3.5.5` plus its validation record;
- binds both the Kubek+AI Gear Up stress profile and recommended staging+Kubek profile to 3.5.5;
- treats both 3.5.2 and 3.5.4 support names as stale in active profiles;
- requires the 3.5.5 309/309 support closure in `validate_qol_route_v1.py`;
- reruns the registered staging runtime and patch-target graph against 3.5.5.

Until that rerun completes, the prior 3.5.4 server/round result is historical evidence only. Windows client More Orders × Kubek behavior remains a separate acceptance gate regardless of server success.


## Kubek 3.5.5 runtime + patch graph closure

GitHub Actions **47986240136 PASS** on current Kubek **3.5.5 / 1.15.34.1**:
- Recommended staging: server + true round-start PASS, 0 compile/package errors/start rejections.
- Recommended staging + Kubek 3.5.5: PASS under the same gate.
- Missing No isolated: PASS under the same gate.
- artifact `qol-staging-runtime` ID **16134812298**, SHA-256 `94dca7881525f573d6858cc1c9fd931d6dc88cf16235cb9a62c2f7002bd18d62`.

The integrated source/decompile graph scanned 16 high-value roots, **209 unique parsed method targets**, only **3 shared exact method targets**:
1. `GameMain::Update` — Enhanced Loading + Performance & Anti-Rubberband.
2. `GameScreen::Draw` — Shadow Culling + Performance & Anti-Rubberband.
3. `GameSession::EndRound` — Remove GUI Window Position Restrictions + Performance & Anti-Rubberband.

Shared Lua events:
- `item.removed`: Medical Icons + Kubek.
- `stop`: Medical Icons + Kubek.
- `think`: Press R + Kubek.

No exact parsed method collision was found between More Orders and Kubek; their remaining gate is semantic order/AI behavior rather than exact target ownership.

The `GameSession::EndRound` overlap means Remove GUI stays client-gated despite clean static/server evidence and must be included in end-round/load/restart stress. See `evidence/QOL_STAGING_KUBEK_RUNTIME_V2.md`.

## Missing No CN companion — source ready, client gate pending

The Missing No root remains an isolated high-value stability candidate, but its original warning modal was hard-coded English and included a profane dismiss label. A pure XML delta cannot affect those literals.

Added local support package `QYZ Missing Entity Guard CN Compat`:
- client-only `IsScript=true` C# assembly;
- depends on Workshop 3716489248 and loads after it;
- Harmony transpiler targets only `MissingEntityGuard.Client.Plugin.ShowWarning`;
- exact IL scan found **9/9** expected string literals in Missing No 1.0.3;
- maps all nine to Simplified Chinese;
- fail-closed: any upstream string drift means no partial replacement;
- original error handling, diagnostic IDs, buttons, throttling and server code remain unchanged.

Local .NET 8 Release compile against current Barotrauma 1.15.34.1 client + LuaCs client API: **0 errors** (two transitive-reference warnings). The isolated profile now includes this support package after Missing No.

Current root/runtime evidence remains valid:
- GitHub Actions **47986240136 PASS** revalidated the Missing No isolated server profile on 1.15.34.1, alongside Neutral staging and staging + Kubek **3.5.5**;
- all three reached true `Round started`, with 0 compile/package errors and 0 start rejections;
- artifact `qol-staging-runtime` ID **16134812298**, SHA-256 `94dca7881525f573d6858cc1c9fd931d6dc88cf16235cb9a62c2f7002bd18d62`.

The 47986240136 run predates the new CN companion; the next dedicated runtime pass validates package materialization/dependency closure with it included. The remaining real blocker is Windows client LuaCs/Harmony runtime verification and controlled missing-entity reproduction. Do not promote Missing No to MAIN until that passes.

See `evidence/MISSING_NO_DEEP_AUDIT_V1.md` and `local_support/QYZ_MissingEntityGuard_CN_Compat/README.md`.

## Missing No current-client ABI repair — Harmony harness PASS

A deeper client compatibility check found that the original 1.0.3 client DLL references `Barotrauma.LuaCs.IAssemblyPlugin` from `Barotrauma.dll`, while current Barotrauma 1.15.34.1 exposes that interface from `LuaCsForBarotraumaPluginClient.dll`. The old client DLL therefore has a stale interface identity; the previous Dedicated Server PASS was never sufficient to prove client loadability.

Upgraded `QYZ Missing Entity Guard CN Compat` into a mutually exclusive two-path client package:
- If the legacy plugin type is loadable, patch only its 9 hard-coded warning literals to Chinese.
- If not loadable (the current-client path), reimplement the original narrow client fail-soft behavior using reflection against current `GameClient.ReportError` and `ClientEntityEventManager.Read`, with a native Chinese modal.
- The replacement selects only error values 0/1, leaves all other errors on vanilla handling, and does not patch the server.
- It never installs both legacy and replacement network patches at once.

Local current-client .NET 8 Release build: **0 errors**.
Current-client Harmony harness: **PASS** — Read IL sequence matched; 1 ReportError prefix + 1 Read transpiler registered; Dispose returned both patch counts to 0/0.

The 1.15.34.1 Dedicated Server root profile had already passed true round-start in Actions **47986240136** alongside Neutral and Kubek **3.5.5**. The upgraded source now needs one more package-materialization/server regression run, followed by an actual in-game Windows LuaCs load and controlled warning reproduction. Keep Missing No at OPTIONAL_TEST until that final client gate passes.

See `evidence/MISSING_NO_DEEP_AUDIT_V1.md` and `local_support/QYZ_MissingEntityGuard_CN_Compat/README.md`.

## Character Customizer CN successor profile

Wave9 candidate **3726361404 — In Game Character Customizer 1.4.1** is now source-audited and has a client-only CN companion.

- Current package targets Barotrauma **1.15.34.1**, ships client/server C# source, and has no content definitions/Overrides.
- Server default permission is **CurrentCrew**; AnyCrew must be granted by the server owner or ManagePermissions admin. Names, head presets/tags, traits and attachment indices are validated before campaign persistence.
- CN companion maps **17 hard-coded UI literals across four methods** using per-method fail-closed transpilers.
- Local .NET 8 Release build: **0 errors**.
- Harmony fixture harness: **4/4 literal maps matched; 4 transpilers registered; Dispose returned 0/0/0/0**.

Added `QYZ_TEST_QOL_STAGING_CHARACTER_CUSTOMIZER_V1.xml` and `QYZ_InGameCharacterCustomizer_CN_Compat`. It is an isolated optional major cosmetic profile, not recommended MAIN. The next Actions runtime run checks the server plugin and package closure; actual client UI acceptance remains pending.

See `evidence/QOL_CHARACTER_CUSTOMIZER_CN_AUDIT_V1.md`.
