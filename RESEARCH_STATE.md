# Research State — 2026-12-06

## Candidate universe

All active Barotrauma candidates come only from the merged dual-leaderboard universe:
- Top Rated All Time top 1000.
- Total Unique Subscribers top 1000.
- Overlap: 512.
- Union: 1,488 unique Workshop IDs.

The old 5,243-item survey is background only and may not introduce candidates.

## Current latest-version selection state

Live Steam metadata was refreshed for all 1,488 IDs. The corrected staging pipeline uses Steam's real `description` field.

Current practical workset V4:
- 111 tracked items after high-value secondary promotions.
- 64 active non-submarine candidates.
- 37 submarine-library candidates.
- 6 confirmed drops inside the current workset.
- 2 holds.
- 2 high-value language-blocked items.
- 6 items moved from main review to the submarine library after actual description checks.

Active non-submarine breakdown:
- 12 KEEP_MAIN.
- 7 KEEP.
- 26 VERIFY.
- 19 OPTIONAL.

Current KEEP_MAIN set:
1. Barotraumatic.
2. T.S.M MISSIONS - 问君此去几时还.
3. Baroverhaul.
4. Enhanced Armaments.
5. EK Gunnery Remastered.
6. EK Utilities Remastered.
7. EK Armory Remastered.
8. EK Dockyard Remastered.
9. Shadow Culling.
10. More Orders.
11. BetterFabricatorUI.
12. ConditionBarsForInteractionLabels.

Important resolved decisions:
- DynamicEuropa: frozen; author explicitly says not yet compatible with DLC.
- More Level Content [Swan Song]: removed; author says it will not survive the DLC.
- Baroverhaul main branch preferred over Classic.
- EK Turret Vanilla Rework excluded from main path because it says it is incompatible with other EK mods.
- Ssparky's Gunnery and Tidebreaker Arsenals moved to optional because of role overlap with EK/Enhanced Armaments.
- Talent Enhancement and LeCrazyy's Talent Rework removed from main path because they override talent trees already owned by Baroverhaul.
- More Informative Descriptions removed from Chinese main profile because visible text is English/Russian only.
- BaroCraftables (No Overrides) preferred over No Limits within the fixed 1,488 universe.
- EA-HI / Europa Moe and Abyss Waifu families are optional visual profiles, not core.

AI findings:
- Old Smarter Bot AI and Daisy's patched branch are explicitly outdated.
- Kubek Advanced AI (3822006749) explicitly targets 1.15.34.1 / Home & Harbor and is feature-rich, but its Simplified Chinese patch (3831027736) is outside the fixed 1,488 universe. It is language-blocked under the user's rule.
- Enhanced Autopilot (3821418215) is current as of 2026-12-06 and compatible with Kubek AI, but has substantial visible English terminal/settings text and no in-pool Chinese evidence, so it is language-blocked.
- Humanlike AI (3843293549) is promoted for testing: behavior-only description, no added chat/menu/settings/text detected, updated 2026-11-28. It still needs a Home & Harbor compatibility test.
- More Orders is currently the safest main single-player crew-management enhancement.

## Current files

Under data/candidate_refresh_2026-12-06/:
- PRACTICAL_WORKSET_V4.csv
- PRACTICAL_MAIN_ACTIVE_V4.csv
- PRACTICAL_SUBMARINE_LIBRARY_V4.csv
- HIGH_VALUE_BLOCKED_LANGUAGE_V4.csv
- MANUAL_DECISIONS_01..04.csv/md
- STAGED_1488_V3.csv
- REVIEW_NOW_GATES_V2.csv
- STEAM_DETAILS_1488.json

## Next task

Only review the remaining 26 non-submarine VERIFY items. Do not expand the pool. Resolve obvious overlaps, text-language failures, and current-version uncertainty. Keep optional style/balance modules out of the default core unless they provide clear unique value.

After that, stop research and prepare the first install/test configuration.

## Stop conditions

- Do not expand beyond the 1,488 IDs.
- Do not resume the 5,243 crawl.
- Do not mass-download mods.
- Do not create more infrastructure.
- Keep the whole task within roughly one focused workday.
