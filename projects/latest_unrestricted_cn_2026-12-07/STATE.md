# Latest unrestricted Chinese-first collection — current state

## Target

- Barotrauma **1.15.34.1**.
- Simplified-Chinese-first.
- One focused workday; unrestricted Steam Workshop discovery.
- No content preference: distinct high-quality directions survive as isolated profiles rather than being discarded.
- Home & Harbor remains a separate DLC prerequisite and still needs final local client/campaign validation.

## Discovery / selection closed

- 913 query pages, 0 failures.
- 7,033 unique Workshop objects.
- 5,544 root-ish content/gameplay candidates.
- 1,489 support/localization/framework objects.
- 557 high-value review queue.
- 233 one-day manual shortlist.
- Broad crawling is closed; do not restart the old 1.13.5 / 1,488-root workflow.

## Curated Steam collection

Current manifest:
- **144 Workshop items**.
- **144/144 live Steam API valid**.
- 0 invalid/missing IDs.
- 0 duplicate IDs.
- 8 intentionally unresolved-Chinese high-value items remain outside the active collection/watch path.

The count grew from 142 because two genuine hard dependencies were closed:
- 3211134748 — 东方潜渊行动组测试4.3.
- 3606054332 — Vanilla_Components_Expanded.

Current files:
- collection/COLLECTION_MANIFEST_FINAL_V1.csv
- collection/WORKSHOP_IDS_V1.txt
- collection/STEAM_COLLECTION_DRAFT_V1.md
- collection/COLLECTION_VALIDATION_V1.json

A fresh **144-item filelist hard-dependency closure audit is currently running**. The previous missing-required findings are already represented in the 144-item manifest; the rerun is the final proof that no required Workshop dependency remains outside the collection.

## Neutral V3

Authoritative neutral profile:
- decisions/QYZ_LATEST_CN_RICH_CAMPAIGN_V3.xml
- decisions/LOAD_ORDER_V3.md
- decisions/V3_VALIDATION.json

Neutral V3:
- 16 Workshop items.
- ~943 MiB current known Workshop file-size sum.
- 2 local text-only support packages:
  - QYZ Barotraumatic CN Delta 1.0.282
  - QYZ EA CN Delta 1.45

All 16 Workshop items were actually downloaded through SteamCMD and inspected at file level.

Definition-level neutral collision result:
- only the expected Barotraumatic translation Override remains;
- the earlier EA/TSM NPCSet suspicion was false after active-filelist inspection.

Current dependency/order evidence:
- Rebound Guard -> LuaCs, Below.
- T.S.M -> LuaCs, Below.
- Barotrauma loads enabled regular packages bottom-to-top; V3 ordering was validated against actual Dependency declarations.

## Chinese closure

Unified current-source validator: **PASS**.

Current visible-key coverage:
- Enhanced Armaments 1.45: **1320/1320**.
- Barotraumatic 1.0.282: **422/422**.
- BetterHealthUI 2.3.0.2: **54/54**.
- EK Armory Remastered: **610/610**.
- EK Gunnery Remastered: **405/405**.
- EK Utilities Remastered: **563/563**.
- Kubek Advanced AI 3.5.0: **298/298**.
- Combat Overhaul Legacy 1.2: **1310/1310**.
- Neurotrauma CS 2.0.18: **819/819**.

All active QYZ local packages pass:
- zero current visible missing keys;
- dependency order checks;
- no unexpected extra root keys;
- no placeholder errors;
- no material English residue.

Kubek uses **QYZ Kubek CN Full 3.5.0**, a pure-text current-root package. Older code-bearing translations are not active dependencies.

## Active profiles V3

Authoritative:
- profiles/ACTIVE_PROFILE_INDEX_V3.md
- profiles/ACTIVE_PROFILE_INDEX_V3.json
- profiles/subscription_sets/

First-choice profiles:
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

The profile validator currently passes required Workshop dependencies, LocalMod resolution, load ordering and route-exclusivity sanity checks for the active V2/V3 files.

## Runtime evidence

Linux dedicated runtime matrix:
- NEUTRAL: PASS.
- NTCS: PASS.
- REAL_SONAR: PASS.
- EK_REMASTERED: PASS.
- VWO: PASS.
- BAROVERHAUL: PASS.
- COL: PASS.
- KUBEK: Linux-only user-data-path failure in the unmodified probe.

Kubek was then tested on **Windows dedicated server 1.15.34.1**:
- server started;
- LuaCs loaded;
- C# enabled;
- Kubek assembly compiled;
- all KAIO IAssemblyPlugin instances activated;
- Lua initialization completed;
- AI bridges/rules initialized;
- **0 material errors; PASS**.

This resolves the Linux-path failure as a platform/probe issue rather than a Windows blocker.

A broader **Windows dedicated runtime matrix** for NEUTRAL/KUBEK/NTCS/Real Sonar/Tactical Sonar/EK Remastered/VWO/Baroverhaul/COL is currently running.

Dedicated-server runtime evidence does not replace:
- client UI/render validation;
- Home & Harbor owned/enabled behavior;
- campaign generation/playability;
- in-game Chinese visual inspection;
- FPS/tick/performance judgment.

## Windows handoff tooling

Validated:
- scripts/install_active_profile_windows.ps1
  - dry-runs every active profile;
  - installs only selected LocalMods/ModList;
  - records exact install state;
  - preserves replaced files in _QYZ_Backup.
- scripts/rollback_last_profile_windows.ps1
  - removes the last QYZ-installed local packages/profile;
  - restores the exact replaced LocalMods/ModList from backup.
- Install -> verify -> rollback -> verify has passed on a Windows GitHub Runner.
- scripts/audit_local_barotrauma_windows.ps1
  - read-only game/profile/cache/process/disk audit.
- scripts/collect_smoke_evidence_windows.ps1
  - scans recent logs/config evidence after a smoke run;
  - classifies material runtime failures;
  - clean/failing fixtures pass Windows CI.

## Local boundary

The user's Windows Local Operator tunnel is still offline.

When it reconnects, do **not** restart research. The first local sequence is:
1. read-only environment audit;
2. NEUTRAL installer dry-run;
3. ensure its 16 Workshop IDs are locally present;
4. install NEUTRAL;
5. launch client and run the smoke checklist;
6. collect post-smoke evidence;
7. fix only concrete failures;
8. promote profiles in active-index order;
9. use one-click rollback whenever a route fails.

The only gates that genuinely require the user's Windows client are now client/campaign/visual/performance/DLC behavior, not basic package discovery, dependency syntax, Chinese key coverage or server-side initialization.
