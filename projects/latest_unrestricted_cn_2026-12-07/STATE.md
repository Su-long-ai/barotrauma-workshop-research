# Latest unrestricted Chinese-first collection — current state

## Target

- Barotrauma **1.15.34.1**.
- Simplified-Chinese-first.
- One focused workday; unrestricted Steam Workshop discovery.
- No content preference: distinct high-quality directions survive as isolated profiles rather than being discarded.
- Home & Harbor remains a separate DLC prerequisite and still needs final owned/enabled client-campaign validation.

## Discovery / selection closed

- 913 query pages, 0 failures.
- 7,033 unique Workshop objects.
- 5,544 root-ish content/gameplay candidates.
- 1,489 support/localization/framework objects.
- 557 high-value review queue.
- 233 one-day manual shortlist.
- Broad crawling is closed; do not restart the old 1.13.5 / 1,488-root workflow.

## Curated Steam collection

Current authoritative collection artifacts:
- **145 Workshop items**.
- **145/145 live Steam API valid**.
- 0 invalid/missing IDs.
- 0 duplicate IDs.
- 8 unresolved-Chinese high-value watch items remain outside active routes.

Files:
- collection/COLLECTION_MANIFEST_FINAL_V1.csv
- collection/COLLECTION_VALIDATION_V1.json
- collection/COLLECTION_SUMMARY_V1.json
- collection/WORKSHOP_IDS_V1.txt
- collection/STEAM_COLLECTION_DRAFT_V1.md

## Neutral V4 — default route

Authoritative neutral profile:
- decisions/QYZ_LATEST_CN_RICH_CAMPAIGN_V4.xml
- profiles/ACTIVE_PROFILE_INDEX_V4.md
- profiles/ACTIVE_PROFILE_INDEX_V4.json
- profiles/PROFILE_VALIDATION_V4.json

Neutral V4:
- **15 Workshop items**.
- ~943 MiB known Workshop size.
- 2 local text-only support packages:
  - QYZ Barotraumatic CN Delta 1.0.282
  - QYZ EA CN Delta 1.45
- Improved Quick Interactions (3702794488) is intentionally absent from every V4 active profile because its embedded IgnoresAccessChecksToAttribute polluted later LuaCs C# compilations. It remains in the 145-item subscription collection as OPTIONAL_CSHARP_HOLD.

Current Windows Workshop snapshot:
- profiles/ACTIVE_WORKSHOP_SNAPSHOT_WINDOWS_V2.json
- NEUTRAL: **15/15 exact MATCH**.
- Movable and Sellable Wrecks auto-updated from 1.6.9 to **1.7**; the 1.7 behavior/XML/C# fingerprint is now the accepted Windows V2 snapshot after a complete client new-campaign/save/reload smoke.
- Its text fingerprint is unchanged from 1.6.9.

## Chinese closure

Unified current-source validator: **PASS**.

Current visible-key coverage:
- Enhanced Armaments 1.45: **1320/1320**.
- Barotraumatic 1.0.282: **422/422**.
- BetterHealthUI 2.3.0.2: **54/54**.
- EK Armory Remastered: **610/610**.
- EK Gunnery Remastered: **405/405**.
- EK Utilities Remastered: **563/563**.
- Kubek Advanced AI 3.5.2: **309/309**.
- Combat Overhaul Legacy 1.2: **1310/1310**.
- Neurotrauma CS 2.0.18: **819/819**.

All active QYZ local packages pass:
- zero current visible missing keys;
- dependency order checks;
- no unexpected extra root keys;
- no placeholder errors;
- no material English residue.

Kubek uses **QYZ Kubek CN Full 3.5.2**, a pure-text current-root package.

## Active profiles V4

Authoritative:
- profiles/ACTIVE_PROFILE_INDEX_V4.md
- profiles/ACTIVE_PROFILE_INDEX_V4.json

Priority order:
1. NEUTRAL
2. BETTER_HEALTH_UI
3. KUBEK
4. TACTICAL_SONAR
5. BAROTRAUMA_3D
6. REAL_SONAR
7. NTCS_ISOLATED
8. EK_REMASTERED
9. VWO_ISOLATED
10. BAROVERHAUL_ISOLATED
11. COL_ISOLATED

V4 dependency/order/route validation: **PASS**.

## Runtime evidence

Strict isolated Windows dedicated runtime matrix:
- NEUTRAL: PASS.
- KUBEK: PASS.
- NTCS_ISOLATED: PASS.
- REAL_SONAR: PASS.
- TACTICAL_SONAR: PASS.
- EK_REMASTERED: PASS.
- VWO_ISOLATED: PASS.
- BAROVERHAUL_ISOLATED: PASS.
- COL_ISOLATED: PASS.
- **9/9 server_started=true; 0 material errors; overall PASS**.
- Evidence: windows_runtime_v4/RESULT.json.

BAROTRAUMA_3D and BETTER_HEALTH_UI are client/UI-oriented routes and are not part of that dedicated-server matrix.

## NEUTRAL V4 client acceptance

Windows client **PASS** on Barotrauma 1.15.34.1, Simplified Chinese.

Completed with the full clean V4 profile, including Enhanced Loading:
- 15/15 required Workshop items present.
- both QYZ Chinese local packages present.
- main menu reached.
- new single-player campaign created.
- default Dugong campaign generated and entered.
- real round rendered; character movement input confirmed.
- Chinese crew/task/chat/NPC dialogue rendered.
- campaign autosave created.
- game closed gracefully.
- full V4 restarted.
- existing campaign save was listed and loaded.
- loaded save returned to the playable submarine/outpost scene.
- movement input confirmed again after reload.
- latest full-V4 client log contained **0 material Package/C# compile/unhandled/fatal errors**.
- collect_smoke_evidence_windows.ps1 reported **materialErrorCount=0, pass=true**.

Enhanced Loading remains enabled: its completed loading screen accepted a cross-frame held mouse input and proceeded normally. Earlier automation failures were caused by too-short synthetic input sampling, not a demonstrated game/mod deadlock.

Rebound Guard 0.4.16 loads successfully on the client. On the current LuaCs build it conservatively declines three unaudited/changed optimization hooks; these are safe fallback messages, not runtime failures.

Evidence:
- client_acceptance/NEUTRAL_V4_CLIENT_ACCEPTANCE_V1.json
- profiles/ACTIVE_WORKSHOP_SNAPSHOT_WINDOWS_V2.json

## BETTER_HEALTH_UI V4 client acceptance

Windows client **PASS** on Barotrauma 1.15.34.1, Simplified Chinese.

Completed with the full BETTER_HEALTH_UI V4 route:
- **17/17 Workshop items**, 0 missing, 0 extra.
- QYZ Barotraumatic CN Delta, QYZ EA CN Delta, and QYZ BetterHealthUI CN Delta present.
- main menu reached; BetterHealthUI update/news modals rendered and were dismissed.
- accepted NEUTRAL save `存档 0` listed and loaded successfully.
- playable submarine/outpost scene rendered; movement and Chinese NPC dialogue confirmed.
- BetterHealthUI medical body-region UI rendered correctly.
- BetterHealthUI settings UI rendered and localized controls were inspected.
- client exited gracefully.
- full 17/17 profile restarted.
- main menu and existing save were reached again.
- save reloaded into a playable scene; movement confirmed again.
- BetterHealthUI reopened after restart through the HUD medical entry point.
- latest restart log contained **0 material Package/C# compile/unhandled/fatal errors**.
- post-smoke collector reported **materialErrorCount=0, pass=true**.

Automation note: synthetic `H` pulses were timing-sensitive after restart while movement input remained valid. The medical UI itself reopened through the HUD, and `H` worked during the first run, so this is recorded as an automation-input nuance rather than a demonstrated user-facing regression.

Evidence:
- client_acceptance/BETTER_HEALTH_UI_V4_CLIENT_ACCEPTANCE_V1.json
- client_acceptance/BETTER_HEALTH_UI_V4_CLIENT_ACCEPTANCE_V1.md
- client_acceptance/evidence/BETTER_HEALTH_UI_V4_*.jpg

## BAROTRAUMA_3D V4 client acceptance

Windows client **PASS** on Barotrauma 1.15.34.1, Simplified Chinese.

The preferred full route is restored to **17 Workshop items + 2 Local support packages**.

Barotrauma 3D 0.1.5 required a reproducible local assembly repair because its embedded `IgnoresAccessChecksToAttribute` duplicated the public type in MonoMod.Utils 25.0.11 and polluted later LuaCs runtime compilation.

Accepted repair:
- script: `scripts/patch_barotrauma3d_ignores_access_checks_windows.ps1`;
- verifies the exact original DLL SHA256 and modversion;
- backs up the original DLL;
- retargets the sole assembly-level attribute to the public MonoMod.Utils implementation;
- removes the duplicate embedded type;
- validates the output and is idempotent;
- `activate_active_profile_windows.ps1` applies/verifies it automatically for BAROTRAUMA_3D.

Accepted patched SHA256:
- `6923E111B2CDB7123736DECE6ADE3D82B0E183619C8764A49C011E6B1CA3468C`.

Full patched-route validation:
- accepted save loaded into a playable round;
- LuaCs entered gameplay CSharp running state;
- the five previously failing runtime-CSharp packages compiled without CS0433;
- F8 first-person 3D: PASS;
- live movement in 3D: PASS;
- F7 third-person 3D: PASS;
- root-before-patch Chinese settings behavior remains verified;
- graceful exit: PASS;
- latest complete log `DebugConsoleLog_Client_12072026_1408.txt`: **0 material errors**;
- tight post-smoke collector: **materialErrorCount=0, pass=true**.

The previously proven 12-Workshop no-binary-patch route is retained only as:
- `profiles/QYZ_TEST_BAROTRAUMA_3D_ISOLATED_FALLBACK_V4.xml`.

Evidence:
- `client_acceptance/BAROTRAUMA_3D_V4_CLIENT_ACCEPTANCE_V1.json`
- `client_acceptance/BAROTRAUMA_3D_V4_CLIENT_ACCEPTANCE_V1.md`
- `client_acceptance/evidence/BAROTRAUMA_3D_PATCHED_V4_*.jpg`

## Windows handoff tooling

Validated:
- scripts/install_active_profile_windows.ps1
- scripts/rollback_last_profile_windows.ps1
- scripts/audit_local_barotrauma_windows.ps1
- scripts/preflight_active_profile_windows.ps1
- scripts/sync_profile_workshop_windows.ps1
- scripts/collect_smoke_evidence_windows.ps1

Local fixes now make audit/sync/snapshot verification V4-aware and Windows PowerShell 5.1-compatible.

SteamCMD must **not** be used for Barotrauma Workshop synchronization: the current app returns `No workshop depot defined`. Use the logged-in Steam client for missing Workshop content.

## Remaining client gates

Do not restart research. NEUTRAL V4, BETTER_HEALTH_UI V4 and BAROTRAUMA_3D V4 are accepted.

Next client work:
1. promote KUBEK, TACTICAL_SONAR and REAL_SONAR through client smoke in active-index priority;
2. promote the isolated medical/weapon/overhaul routes as needed;
3. validate Home & Harbor owned/enabled behavior;
4. perform deeper subjective FPS/performance judgment after the functional profile set is accepted.

The remaining work is profile/client/DLC/performance acceptance, not discovery, Chinese-key closure, dependency syntax, server initialization, NEUTRAL campaign viability, BetterHealthUI client/UI viability, or Barotrauma 3D render/runtime viability.

## Reduced first-release scope — 15:17 +08:00

To keep the one-day project bounded, first-release client acceptance is no longer gated on all 11 V4 profiles.

Release core:
- NEUTRAL — PASS;
- BETTER_HEALTH_UI — PASS;
- BAROTRAUMA_3D — PASS.

Near-complete optional routes:
- KUBEK — static/current-3.5.2 Chinese closure and deterministic direct-UI patch complete; one foreground client regression remains;
- REAL_SONAR — content ready and current 2.4.0 Simplified-Chinese key parity passes 123/123; one short client smoke remains.

TACTICAL_SONAR, NTCS_ISOLATED, EK_REMASTERED, VWO_ISOLATED, BAROVERHAUL_ISOLATED and COL_ISOLATED are preserved but deferred from first-release acceptance. See `decisions/DELIVERY_SCOPE_REDUCTION_V1.md`.

## Steam Workshop private upload — 16:04 +08:00

- QYZ Barotraumatic CN add-on uploaded: `3852297547` (Private); Steam dependencies `2518816103`, `3073925793` added.
- QYZ Enhanced Armaments CN add-on uploaded: `3852298238` (Private); dependencies `2764968387`, `3736991687` added.
- QYZ BetterHealthUI CN add-on uploaded: `3852298276` (Private); dependencies `3231293294`, `3638836658` added. It remains outside the default NEUTRAL collection.
- NEUTRAL collection created: `3852298337` (Private), 17/17 child items verified (15 existing Workshop items + the two QYZ core translation add-ons).
- Steam API readback confirmed all three QYZ items are Private and each has two dependencies; collection is Private with 17 children.
- Kubek direct-UI and 3D assembly patches remain local/reproducible patch workflows, not repackaged as independent Workshop mods.

See `WORKSHOP_PUBLISH_STATUS_V1.md` and `workshop_publish_staging/PUBLISH_RESULTS_PRIVATE.json`.

## Steam Workshop V1.1 owner-created collection ? 17:10 +08:00

- User-created collection 3852311895 (QYZ Barotrauma ?????? V1.1) is now the canonical collection; visibility Private.
- Added/read back all 17 children via Steamworks Query.Collections.WithFileId(...).WithChildren(true).
- User-uploaded preview retained; collection description update succeeded.
- Owner selected the Items that work together type during web creation; final visual confirmation of the Subscribe All button remains pending.
- Old API-created collection 3852298337 remains Private and untouched as superseded.
- Evidence: workshop_publish_staging/PUBLISH_RESULTS_PRIVATE_V11.json; status: WORKSHOP_PUBLISH_STATUS_V1.md.

## Steam Workshop V1.1 Subscribe All visual acceptance ? user confirmed

- User refreshed V1.1 collection and confirmed the Subscribe All button is now visible and correct.
- Collection type acceptance is complete: Items that work together.
- V1.1 remains Private; user can subscribe from the owner account. Public visibility is still a separate future decision.
- Machine-readable evidence: workshop_publish_staging/PUBLISH_RESULTS_PRIVATE_V11.json.

## NEUTRAL V1.1 subscription verification ? 17:23 +08:00

- Steam appworkshop_602960.acf contains all 17 collection IDs; last write 17:23:22.
- All 17 WorkshopMods/Installed/<id>/filelist.xml paths exist; Steam content log reports Workshop update No Error and Fully Installed.
- A staged config was built from the previously validated NEUTRAL V4 profile, replacing only the two local QYZ delta paths with their published Workshop package IDs. It validates with exactly 17 package entries and all paths present.
- Live config_player.xml was left untouched because Barotrauma.exe is running. Current live regular package list is only Home & Harbor; V1.1 activation remains pending normal game exit.
- Evidence: client_acceptance/SUBSCRIPTION_ACCEPTANCE_V1_1.md and .json; staged local config at D:\steam\steamapps\common\Barotrauma\_QYZ_Backup\NEUTRAL_V1_1_STAGED\config_player.xml.

## Mod settings Chinese translation addon ? 18:02 +08:00

- Audited installed mod settings text: LuaCsForBarotrauma and Shadow Culling only ship English settings text; BetterFabricatorUI already ships Simplified Chinese.
- Built QYZ_ModSettings_CN_Delta_1.0 with 41 Simplified Chinese text keys, 2 explicit dependencies, and no DLL/config/runtime logic changes.
- Published private Workshop item 3852323337; added Steam Required Items 2559634234 and 3621263586.
- Added item to user-created collection 3852311895; Steam Query.Collections readback confirms 18 children.
- Subscribed and downloaded to Steam workshop content. AppData Installed cache import and visual UI acceptance await game restart.
- Local test copy and 18-package staged config are ready; live config was not modified by this task.
- Collection description edit after adding item returned AccessDenied; prior description remains unchanged.
- Evidence: client_acceptance/SETTINGS_TRANSLATION_ACCEPTANCE_V1.md / .json.
\n- Final localization parity audit: LuaCsForBarotrauma 22/22 and Shadow Culling 20/20 keys covered (including the empty tooltip key); BetterFabricatorUI native 2/2. Updated Workshop item payload to 42 keys.\n
## Settings translation activation staging ? 18:10 +08:00

- Current Barotrauma process is still running in campaign (started 17:45:22); no forced close.
- Current live config has 19 package entries (DLC + 17 Workshop mods + existing BuyAllButton local mod).
- Prepared separate 20-entry config by adding settings translation package 3852323337. Existing BuyAllButton and all prior entries preserved.
- All 20 package paths exist; auto-order remains true; live config remains untouched.
- New Workshop item AppData cache currently has older 41-key copy; Steam workshop/content has updated 42-key copy. Normal game restart is needed to refresh it.
- Next: normal save/exit, confirm AppData cache 42 keys, apply staged config, restart and visually verify LuaCs/Shadow Culling settings in Chinese.
