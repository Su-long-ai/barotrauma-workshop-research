# Latest unrestricted Chinese-first collection — 2026-12-07

## Target

- Barotrauma stable: **1.15.34.1**.
- Audience: Simplified-Chinese players.
- Time budget: one focused workday.
- Candidate universe: unrestricted Steam Workshop discovery.
- Content preference: none; strong mutually-exclusive directions are retained as profiles instead of being discarded.
- Home & Harbor is treated as a separate DLC/content-package prerequisite for the DLC-target profile.

## Discovery completed

Broad unrestricted public Workshop scan:
- 913 query pages.
- 0 failed queries.
- 7,033 unique Workshop objects.
- 5,544 root-ish gameplay/content candidates.
- 1,489 support/localization/framework/patch objects.
- 1,842 roots updated after the 2026-11-26 Companion Update.

Signals covered:
- total unique subscribers;
- all-time top rated;
- recent trend;
- last updated;
- most recent;
- 24 functional tags;
- Chinese / localization queries;
- functional keyword searches;
- collections;
- dependency/support closure.

The old 1,488 dual-top pool is **not** a boundary for this branch.

## Triage completed

- 7,033 -> 557 high-value root review queue.
- 557 -> 233 one-day manual shortlist.
- Current/stale/superseded warnings separated from quality/adoption.
- Language/support packages do not compete with roots in ranking.

## Chinese-first review

Current Chinese support is bound per selected root where possible.

Important bindings:
- Barotraumatic -> 3073925793.
- Enhanced Armaments -> 3736991687 provisionally; 3733675431 fallback.
- Neurotrauma CS profile -> 3850130219 preferred for current C# addon family; 3848073208 base-only alternative.
- Tactical Sonar -> 3816533832.
- Barotrauma 3D -> 3850639038.
- Baroverhaul -> 3272104490.
- BetterHealthUI (optional) -> 3638836658.

Not used as default:
- stale 2024 EA patch 2856700611;
- whole-game Chinese override 2965506707 (last updated 2025-06-05);
- broad Tiger translation aggregate 2861028841 as a selective dependency, because its Steam required-item closure pulls many unrelated gameplay mods.

False-negative rescue audits recovered:
- JobsExtended: built-in CN.
- Vanilla Weapons Overhaul (Draconis): built-in Chinese translation.
- New Wrecks For Barotrauma: current, low text burden.
- Touhou Deep Sea Operation Team: current large Chinese-community route + its four required dependencies.
- [LK]THE MOD: current Chinese-community major-content route.
- Better XP Rates: current, low player-visible text burden.
- Astrobiology: current creature/ecology route with low language burden.
- JanitorPlus: current lightweight RP/QOL route.
- Sellable Pirates: current low-text wreck/pirate economy extension.
- AVP-Aliens: current root + exact CN patch 3659141035, kept as an optional theme route with text-delta review.

## Collection V1

Curated Steam subscription collection:
- **142 total Workshop items**.
- 134 roots/support items.
- 8 language-support items.
- 14 default/default-test roots.
- 115 optional items.
- 1 technically-current AI item held as WATCH_CN.
- 8 high-value unresolved-Chinese items remain outside the collection/watchlist.

Live Steam API validation:
- **142 requested / 142 returned / 142 valid**.
- **0 invalid/missing IDs**.
- **0 duplicate IDs**.
- Only two harmless live-title changes were detected; IDs are stable.

Operational files:
- collection/COLLECTION_MANIFEST_FINAL_V1.csv
- collection/WORKSHOP_IDS_V1.txt
- collection/STEAM_COLLECTION_DRAFT_V1.md
- collection/COLLECTION_VALIDATION_V1.json

## Neutral smoke profile V2

File:
- decisions/QYZ_LATEST_CN_RICH_CAMPAIGN_V2.xml
- decisions/LOAD_ORDER_V2.md

Neutral enabled spine:
1. Barotraumatic Chinese patch.
2. Enhanced Armaments Chinese patch (provisional current standalone binding).
3. LuaCsForBarotrauma.
4. Rebound Guard.
5. Shadow Culling.
6. Enhanced Loading.
7. BetterFabricatorUI.
8. Chinese item-property display.
9. Improved Quick Interactions.
10. Barotraumatic.
11. Artifacts and Ruins Enhanced.
12. Movable and Sellable Wrecks.
13. Beacons Extended.
14. ADV Beacon Stations.
15. Enhanced Armaments.
16. T.S.M MISSIONS.

Both beacon packs deliberately survive the first smoke configuration: category overlap is not enough reason to discard additive high-quality content.

## Optional routes

Defined and preserved:
- Enhanced Armaments default weapon route.
- Vanilla Weapons Overhaul route.
- EK Definitive route.
- EK Remastered modular route.
- Combat Overhaul Legacy route.
- Neurotrauma CS deep-medical route.
- Baroverhaul route.
- Real Sonar Community route.
- Tactical Sonar route.
- Barotrauma 3D client route.
- Soundproof Walls/audio route.
- aggressive performance comparison route.
- JobsExtended route.
- Touhou Deep Sea Operation theme route.
- theme/crossover/submarine/job/tooling modules.
- DynamicEuropa no-DLC alternate.

## AI decision

- 3822006749 Kubek Advanced AI: technically preferred/current, but current Simplified Chinese coverage is unresolved. Keep in collection as WATCH_CN; disabled in neutral Chinese-first profile.
- 3761685843 更像队友 AII: Chinese-first and functionally attractive, but last updated 2026-07-22 and current users report DLC/update needs plus replenish-inventory / stack-overflow problems. Keep out of current collection until updated.

See:
- decisions/AI_ROUTES_V1.md
- decisions/FALSE_NEGATIVE_RESCUE_V1.md
- decisions/FALSE_NEGATIVE_RESCUE_V2.md

## Runtime / install plan

See:
- INSTALL_TEST_PLAN_V1.md

The current Windows Local Operator tunnel is offline. Therefore the following are **not yet claimed**:
- successful local launch;
- plugin/C# runtime success;
- final campaign generation;
- final in-game Chinese text coverage;
- final performance;
- final promotion of TEST items to ENABLE.

When the PC reconnects, the first local action is to import the V2 modlist and execute the neutral smoke sequence before layering optional profiles.

## One-day boundary

Broad ecosystem discovery is closed. Do not restart an unbounded crawl.

Remaining work should be limited to:
1. local neutral smoke test;
2. fix concrete runtime/language/load-order issues found by that test;
3. profile-by-profile validation;
4. publish/finalize the Steam collection representation.

Do not turn this back into a multi-day ecosystem catalog.
