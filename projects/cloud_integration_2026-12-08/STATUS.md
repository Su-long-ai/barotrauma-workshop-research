# Cloud integration status — 2026-12-08

Target: Barotrauma **1.15.34.1**, Simplified-Chinese-first curated collection.

## Integration baseline

- Base: `latest-unrestricted-cn-2026-12-07`.
- Integration: `integration/cloud-continuation-2026-12-08`.
- Do not wholesale-merge `main`: it is historically diverged from the accepted latest branch.
- Historical client-accepted core remains NEUTRAL / BETTER_HEALTH_UI / BAROTRAUMA_3D until a newer client pass supersedes it.

## Current cloud gates

- Integration static/global composition gate: **PASS** after military, localization and hostile evidence integration.
- Resilient cross-route content audit run 47878520038: **PASS** on the pre-SAFS union.
  - CORE/FULL/COMBAT/FLEET union: **25/25 Workshop targets downloaded**; missing 0; ERROR 0.
- After SAFS was staged into FULL + COMBAT, run 47880347121: **PASS**.
  - union: **26/26 Workshop targets downloaded**; missing 0; ERROR 0.
- Composed Windows runtime run 47880698161: **PASS**.
  - FULL + SAFS: server_started=true, material_errors=[]
  - COMBAT + SAFS: server_started=true, material_errors=[]
  - FLEET regression: server_started=true, material_errors=[]
- Current-snapshot cross-route rerun 47879185666: running; includes localization round 2.
- Windows dedicated-server startup evidence:
  - FULL: PASS, server started, 0 material errors.
  - COMBAT: PASS, server started, 0 material errors.
  - FLEET: PASS, server started, 0 material errors.
- Linux PTY round-start failures are tracked separately and are not treated as Windows profile startup failures.

## Localization

- Kubek current Workshop root is **3.5.4 / game 1.15.34.1**.
- Current-root revalidation run 47877860159: **309/309 keys, missing 0, extra 0, placeholder errors 0, PASS**.
- New pure-text support package: `QYZ Kubek CN Full 3.5.4`; KUBEK V4 profile and global binding now use it.
- Localization round 2 is integrated, including hard-coded UI review, dependency evidence, patch queue and three generated pure-text support drafts:
  - QYZ_ARE_CN_Delta_1.0
  - QYZ_Derelicts_CN_Delta_1.0
  - QYZ_MCFE_CN_Delta_1.0
- Generated drafts are evidence artifacts, not automatically active packages.

## Military / equipment

- MAIN baseline: Enhanced Armaments.
- **SAFS: GLOBAL MAIN extension**. Current text closure is 55/55; isolated + EA-pair runtime PASS; FULL and COMBAT composed Windows runtime PASS with SAFS actually downloaded/enabled.
- **Tidebreaker: OPTIONAL promoted candidate**; isolated, EA-pair and EK-pair server startup pass. Chinese replacement still needs re-audit against the current root.
- **FFE: highest-value next EA-native promotion frontier**; EA+FFE server startup PASS.
- Deep Sea Warfare: strong next frontier; EA pair startup PASS, but current root exposes 1120 candidate visible literals (1086 English-like, 0 CJK), so Chinese-first promotion is blocked pending a current-source text layer.
- Ammo Storage: focused logistics OPTIONAL; EA pair startup PASS, physical/editor behavior remains client-only.
- **DDA: HOLD / isolated**.
  - Original runtime: VCE missing `System.Collections.Immutable 9.0.0.0`.
  - Diagnostic with that assembly materialized advances further but still fails on `Field not found: Barotrauma.ItemPrefab.tags`.
  - Therefore DDA has a real current API/runtime blocker, not merely a missing assembly.

## Hostile ecology

- Baseline: Barotraumatic + Kubek.
- Enhanced Pirates reconstructed: **MAIN candidate, activation-gated**.
  - package-audited; 46 exact Lua patch targets + 3 C# method targets.
  - exact navigation overlap exists with Adaptive Europa on `ShipCommandManager.UpdateNavigation`.
  - requires standalone + mixed hostile-sub AI behavior smoke before default activation.
- Adaptive Europa: **MAIN candidate, activation-gated**; current 1.15.34.1 package, but AI/navigation/CPU behavior must be tested beside pirate/Kubek routes.
- AVP-Aliens: clean high-value OPTIONAL candidate; current 1.15.34.1, pure content in package audit, no Lua/C# patch layer.
- XCOM:TFTA: isolated total-conversion-scale route.
- Sellable Pirates and current Chimera Remake: HOLD under current Steam/runtime risk.
- Hostile package audit has been upgraded from description-level to actual package/method evidence; latest serialized full audit remains lane-owned.

## World / exploration

- **Astrobiology is now a GLOBAL FULL world MAIN extension.** WORLD_MAIN_V3 Windows startup PASS; after staging Workshop 3745737955 into FULL, static gate PASS, cross-route content closure PASS, and composed Windows FULL runtime PASS with 3745737955 actually downloaded/enabled.
- New Wrecks remains gated by its legacy override/gameplay surface, but it has crossed the server-start boundary: pinned WORLD_MAIN+New Wrecks V3 Windows Dedicated startup PASS with 0 material errors. Remaining gates are actual wreck generation/thalamus behavior, campaign transition, save/reload and client play.
- DynamicEuropa remains EXPERIMENTAL / isolated.
- 22/22 first world target packages were acquired with per-package reconnect and semantic collision analysis.
- Stable pinned Windows world runtime run 47881633679: WORLD_MAIN_V3 PASS and WORLD_MAIN+New Wrecks V3 PASS, both server_started=true with material_errors=[].
- Europa Ember and later world waves are being cross-audited rather than directly promoted.

## Fleet

- Actual `.sub` parsing is established; Guanwai baseline is calibrated at 22 turret entities, not the earlier overcount.
- Current strong MAIN candidates include DA-Maelstrom Remade, LY Yamato, new Purple Charm battleship, NIDHOGGR and KVR PROTOCETUS.
- Existing FLEET Windows dedicated startup: PASS, 0 material errors.
- Latest fleet audit is being rerun on the newest dependency/localization/role calibration snapshot; cancelled prior runs are not treated as candidate failures.

## Performance / freeze diagnostics

Exact current Workshop package/decompile audit:
- Shadow Culling: no named MapEntity.UpdateAll / Item.Update / ClientWriteIngame hits in the scanner.
- Enhanced Loading: no named MapEntity.UpdateAll / Item.Update / round/network target hits in the scanner.
- Rebound Guard: no MapEntity.UpdateAll / Item.Update hit; does expose ClientWriteIngame/network/parallel/lifecycle surfaces.
- ItemOptimizer: substantial MapEntity.UpdateAll + Item.Update + round lifecycle + parallel surface; remains isolated/high-risk.
- Earlier complete client freezes remain **unattributed**. Cloud evidence narrows the A/B matrix but does not claim a cause.

## Global policy

- Route outputs converge to MAIN / OPTIONAL / EXPERIMENTAL / HOLD / REJECT.
- Prefer actual package/XML/Lua/C#/runtime evidence over Workshop prose.
- Judge total collection value rather than rejecting a candidate for any isolated regression.
- Do not restart broad discovery unless a lane proves a concrete coverage gap.
- Cloud work should leave only true client gates for local Windows: visuals/UI, subjective FPS/freeze behavior, Steam cache behavior, long-session/save behavior and actual submarine driving.

## Final profile targets

- CORE — stable Chinese long-campaign baseline.
- FULL — CORE plus accepted high-value content.
- COMBAT — stronger player military ecosystem plus stronger hostile ecology.
- FLEET — curated player submarine fleet layer.
- EXPERIMENTAL — high-value save/performance/compat-risk routes.

## Current top blockers / next gates

1. Finish current-snapshot cross-route content rerun.
2. Finish hardened world dedicated-server smoke and decide New Wrecks promotion.
3. Finish latest fleet rerun and freeze the first real fleet shortlist.
4. Run Enhanced Pirates / Adaptive / Kubek behavior-isolation smoke; do not infer behavioral compatibility from startup alone.
5. Close Tidebreaker CN replacement drift and Deep Sea Warfare Chinese coverage.
6. Keep DDA out of default profiles until VCE API compatibility is repaired.
7. Reserve final client-only acceptance for the local machine.
