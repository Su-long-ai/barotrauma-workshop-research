# LOCAL_HANDOFF_V1 — resume when Windows tunnel reconnects

Do not reopen broad Workshop discovery. The cloud/static/server work is already far beyond the original candidate stage.

## Current authority

Collection:
- 144 curated Workshop items.
- 144/144 live-valid; 0 invalid; 0 duplicates.
- collection/WORKSHOP_IDS_V1.txt
- collection/COLLECTION_MANIFEST_FINAL_V1.csv

Profiles:
- profiles/ACTIVE_PROFILE_INDEX_V3.md
- profiles/ACTIVE_PROFILE_INDEX_V3.json
- decisions/QYZ_LATEST_CN_RICH_CAMPAIGN_V3.xml
- decisions/LOAD_ORDER_V3.md

Windows tools:
- scripts/audit_local_barotrauma_windows.ps1
- scripts/install_active_profile_windows.ps1
- scripts/rollback_last_profile_windows.ps1
- scripts/collect_smoke_evidence_windows.ps1

Test plan:
- INSTALL_TEST_PLAN_V1.md
- decisions/OPTIONAL_FILE_DECISIONS_V3.md

## Already proven before touching the user's PC

Neutral:
- 16/16 Workshop items downloaded and parsed in cloud.
- neutral definition-collision audit has no unexplained cross-mod collision.
- V3 package/dependency/load-order validation passes.

Chinese visible-key closure:
- EA 1320/1320.
- Barotraumatic 422/422.
- BetterHealthUI 54/54.
- EK Armory 610/610.
- EK Gunnery 405/405.
- EK Utilities 563/563.
- Kubek 298/298.
- COL 1310/1310.
- NTCS 819/819.
- unified local-support validator passes.

Runtime:
- Linux dedicated: Neutral / NTCS / Real Sonar / EK Remastered / VWO / Baroverhaul / COL pass.
- Kubek Linux showed a platform user-data-path problem.
- Kubek Windows dedicated 1.15.34.1 then passed with LuaCs, C#, assembly compilation, all KAIO plugin activation and zero material errors.
- broader Windows server profile matrix is the next cloud/runtime authority once its result lands.

Windows tooling:
- installer dry-run across active profiles passes.
- real install -> backup -> rollback -> exact restore passes on Windows CI.
- post-smoke evidence collector passes both clean and intentional-failure Windows fixtures.

## First local session

Target:
- D:\steam\steamapps\common\Barotrauma

Sequence:

1. Run read-only environment audit for NEUTRAL.
2. Confirm:
   - game/client version;
   - Home & Harbor availability;
   - current running process state;
   - local Workshop cache;
   - existing ModLists/QYZ LocalMods;
   - disk headroom.
3. Run NEUTRAL installer with -DryRun.
4. Do not download the full 144-item collection merely for first smoke. Neutral needs 16 Workshop items (~943 MiB current known Workshop file-size sum).
5. Install NEUTRAL with scripts/install_active_profile_windows.ps1.
6. Launch the actual Barotrauma client.
7. Execute INSTALL_TEST_PLAN_V1.md:
   - plugin/C# startup;
   - Simplified Chinese UI/text;
   - new campaign/world generation;
   - Barotraumatic + T.S.M;
   - EA representative items/weapons/recipes;
   - beacon/wreck/ruin generation;
   - performance baseline.
8. After the run, execute scripts/collect_smoke_evidence_windows.ps1.
9. If a concrete regression appears:
   - fix/remove only the implicated delta/profile addition;
   - use scripts/rollback_last_profile_windows.ps1 when the profile should be reverted;
   - do not globally prune unrelated candidates.
10. Promote routes in current active-index order:
   - BETTER_HEALTH_UI
   - KUBEK
   - TACTICAL_SONAR
   - BAROTRAUMA_3D
   - REAL_SONAR
   - NTCS_ISOLATED
   - EK_REMASTERED
   - VWO_ISOLATED
   - BAROVERHAUL_ISOLATED
   - COL_ISOLATED

## Client-only / local-only gates

Do not claim these from cloud server probes:
- BetterHealthUI actual rendering.
- Barotrauma 3D visual behavior.
- Tactical/Real Sonar client presentation.
- final Chinese visual quality (line wrapping/layout/font).
- Home & Harbor content behavior when the user's DLC is enabled.
- campaign save/new-world behavior over real play.
- FPS/tick quality on the user's RTX 4060 Laptop.
- bot behavior over a real round rather than initialization alone.

## Promotion rule

Promote an active route only when:
- no startup/plugin exception loop;
- no missing package/dependency;
- no material player-visible Chinese blocker;
- no unacceptable runtime/performance regression;
- distinct route value justifies its conflicts/overlap.

High-overlap routes are not rejected merely because overlap exists; they are tested isolated first.

## Do not redo

- unrestricted 7,033-object discovery;
- 557/233 triage;
- old 1.13.5 / 1,488-root filtering;
- old Lua Neurotrauma;
- stale 2024 EA patch;
- broad Tiger pack as an active dependency;
- old Chinese AI fork as a substitute for current Kubek;
- DynamicEuropa in the Home & Harbor default while its DLC warning remains.
