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

## Neutral smoke profile V3

Files:
- decisions/QYZ_LATEST_CN_RICH_CAMPAIGN_V3.xml
- decisions/LOAD_ORDER_V3.md
- decisions/V3_VALIDATION.json
- local_support/QYZ_EA_CN_Delta_1.45
- local_support/QYZ_BT_CN_Delta_1.0.282
- local_support/VALIDATION_V1.json

V3 keeps the same 16 Workshop items as V2 and adds two tiny local text-only delta packages.

Cloud file-level validation:
- all 16 Workshop items downloaded successfully through anonymous SteamCMD;
- actual filelists/XML/text/code files were inspected;
- active definition-level collision scan reduced to one expected Barotraumatic root ↔ Barotraumatic translation Override (BTdistressbeacon);
- the earlier EA/TSM NPCSet suspicion was false: T.S.M registers its outpost NPCSet in the current filelist, while the similarly named EA XML is not registered as active NPCSet content;
- current game source confirms enabled regular packages load bottom-to-top and Dependency order="Below" means the dependency belongs lower in the visible list / loads first.

Explicit current dependencies:
- Rebound Guard -> LuaCs, Below.
- T.S.M -> LuaCs, Below.
V3 therefore places LuaCs at the bottom of the regular list beneath both dependents.

Chinese file-level closure:
- Enhanced Armaments 1.45: upstream CN covers 1344/1369 current root keys; QYZ EA delta adds the exact 25 missing keys; combined all-key coverage = **100%**.
- Barotraumatic 1.0.282: upstream CN leaves 43 current English keys uncovered, of which 3 are empty; QYZ BT delta adds the exact 40 non-empty keys; combined visible-text coverage = **100%**.
- both local deltas have zero overlap with upstream translation keys and zero extra keys outside the current roots.
- local delta dependency order and V3 ModLists ordering passed automated validation with no errors.

Neutral V3 enabled order is documented in LOAD_ORDER_V3.md. The two local support packages are placed above their upstream translations and roots; LuaCs is placed below its dependents.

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

When the PC reconnects:
1. copy the two validated QYZ local-support directories into Barotrauma/LocalMods using their filelist package names;
2. import the V3 modlist;
3. execute the neutral smoke sequence before layering optional profiles.

## One-day boundary

Broad ecosystem discovery is closed. Do not restart an unbounded crawl.

Remaining work should be limited to:
1. local neutral smoke test;
2. fix concrete runtime/language/load-order issues found by that test;
3. profile-by-profile validation;
4. publish/finalize the Steam collection representation.

Do not turn this back into a multi-day ecosystem catalog.
