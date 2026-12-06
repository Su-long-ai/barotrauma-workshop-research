# Research State — 2026-12-06

## Hard scope

All active Barotrauma candidates come only from the merged dual-leaderboard universe:
- Top Rated All Time top 1000.
- Total Unique Subscribers top 1000.
- Overlap: 512.
- Union: 1,488 unique Workshop IDs.

The old 5,243-item ecosystem survey is background only and may not introduce candidates.

## Corrected 1,488 staging

Live Steam metadata was refreshed for all 1,488 IDs.

After fixing false obsolete detection (generic words such as “废弃站点” and product names such as “Combat Overhaul Legacy” are no longer treated as abandonment), the current rough counts are:
- 1,023 content/QOL/mechanics candidates.
- 308 primarily submarine candidates.
- 83 explicitly obsolete/outdated/unmaintained candidates.
- 45 patch/support items.
- 25 translation/localization items.
- 4 framework/library items.

Stage counts:
- 499 REVIEW_NOW.
- 832 HOLD_SECONDARY.
- 74 SUPPORT_SEPARATE.
- 83 DROP_OBVIOUS.

The old pre-fix staging file is retained as STAGED_1488_V3_PRE_OBSOLETE_FIX.csv for provenance. The current STAGED_1488_V3.csv is the corrected version.

## Manual review complete enough for first install/test baseline

Seven manual decision passes now cover 96 unique high-value/ambiguous candidates. The consolidated ledger is:
- data/candidate_refresh_2026-12-06/MANUAL_DECISION_LEDGER_V1.csv

The first phased install/test configuration is:
- data/candidate_refresh_2026-12-06/FIRST_TEST_CONFIG_V1.csv
- data/candidate_refresh_2026-12-06/FIRST_TEST_CONFIG_V1.md

It contains exactly 20 unique Workshop IDs, and all 20 were mechanically verified to belong to the fixed 1,488 candidate universe.

## First baseline composition

Foundation/QOL/performance:
- LuaCsForBarotrauma.
- Shadow Culling.
- Enhanced Loading.
- ConditionBarsForInteractionLabels.
- BetterFabricatorUI.
- toomanybaro.
- Simple Scannable Plants.
- More Orders.

Arsenal:
- EK Armory Remastered.
- EK Gunnery Remastered.
- EK Utilities Remastered.
- EK Dockyard Remastered.
- Enhanced Armaments.
- Bullet Collision Fix.
- 老虎脱粒机汉化组整合补丁.

World/content:
- Barotraumatic汉化.
- Barotraumatic.
- T.S.M MISSIONS.
- Baroverhaul.
- Artifacts and Ruins Enhanced.

## Key closure decisions

- DynamicEuropa: frozen; author explicitly says not yet DLC-compatible.
- More Level Content [Swan Song]: removed; author says it will not survive the DLC.
- Baroverhaul main branch preferred over Classic.
- Current EK Remastered suite preferred over legacy EK.
- Combat Overhaul Legacy is active, not obsolete, but becomes an alternate weapon-system profile rather than stacking with EA + EK.
- Enhanced Armaments uses the current integrated Chinese patch pack (updated 2026-12-06) rather than relying on the stale 2024 standalone patch.
- Barotraumatic uses its in-pool Chinese patch; check newest December strings during testing.
- Performance Fix is not first-line because its author says it is old and gains may now be smaller.
- First performance layer is Shadow Culling + Enhanced Loading.
- ItemOptimizer is stage-2 only.
- Old Smarter Bot AI branches are outdated.
- Kubek Advanced AI is current but its Simplified Chinese patch is outside the fixed 1,488 universe, so it remains language-blocked.
- Humanlike AI is the current low-visible-text AI test candidate after baseline stability.
- Neurotrauma CS and Enhanced Medical Operation stay outside the Chinese main profile; they belong to separate deep-medical profiles.
- Visual/theme/job/exosuit content remains optional rather than default core.

## Second-stage tests

After the 20-item baseline is stable, test one at a time:
- Humanlike AI — 3843293549.
- Press R to Reload — 3413495302.
- ItemOptimizer — 3706355579.
- BaroCraftables (No Overrides) — 2499918466.

## Next work requires local game testing

Research is now intentionally stopped at the install/test boundary.

When the Windows PC is online:
1. Install/enable Phase A only and test.
2. Add Phase B and test.
3. Add C1, C2, C3, C4 one phase at a time.
4. Check visible Chinese text, startup/runtime errors, save/load, campaign generation, combat, ruins and performance.
5. Only after the baseline passes, test Humanlike AI and other second-stage candidates one at a time.

Do not expand the candidate universe or resume broad ecosystem crawling unless the user explicitly changes the rule.
