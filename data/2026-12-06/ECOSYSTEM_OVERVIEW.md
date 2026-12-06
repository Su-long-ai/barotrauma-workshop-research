# Barotrauma Steam Workshop Ecosystem Survey

Snapshot: 2026-12-06 (Steam Workshop live browse + published-file metadata).

## Scope and method

- 651 live Workshop browse queries completed, 0 query failures.
- 30 official tag filters, each sampled across trend, most-recent and top-rated sorting, pages 1–5 (up to 450 entries per tag).
- 31 text-search terms, each sampled across trend and most-recent sorting, pages 1–3.
- Collections were separately sampled across trend, most-recent and top-rated sorting, pages 1–5.
- 5,626 unique browse entries were captured: 5,243 mod/item entries and 383 collections.
- Collection contents: 15,032 membership records, 3,646 distinct child IDs; 3,514 child records resolved, 132 unresolved.
- No preference filters were applied: no Chinese-language filter, no version/compatibility filter, no single-player filter, no performance filter, and no quality cutoff.

Important: tag counts overlap; they are not additive. Keyword counts are text-search result totals and overlap heavily; they are not exact counts of semantically matching mods. Sample counts are not total ecosystem counts.

## Overall Workshop scale

| Segment | Live browse count |
|---|---:|
| Ready-to-use Workshop items | 85,606 |
| Collections | 75,422 |

Steam's general Workshop counter displayed approximately 85,662 items during the same snapshot; the ready-to-use browse result count was 85,606.

## Official tag taxonomy

| Tag | Live result count | Captured sample count |
|---|---:|---:|
| Submarine | 48510 | 1731 |
| Item | 7588 | 1406 |
| Item assembly | 3191 | 544 |
| Art | 2380 | 610 |
| Environment | 1473 | 492 |
| Monster | 1512 | 436 |
| Total conversion | 1173 | 407 |
| QOL | 1119 | 721 |
| Language | 1090 | 433 |
| Mission | 1053 | 378 |
| Gameplay mechanics | 846 | 621 |
| Equipment | 834 | 517 |
| Event set | 810 | 326 |
| Server-side | 659 | 462 |
| Client-side | 661 | 479 |
| Weapons | 645 | 402 |
| Medical | 478 | 328 |
| Outpost | 211 | 207 |
| Game mode | 161 | 161 |
| Wreck | 118 | 118 |
| Library | 94 | 94 |
| Beacon station | 85 | 85 |
| Ruin | 51 | 51 |
| Outdated | 45 | 45 |

The one-off or near-empty tags included Campaign, Character, Chinese, Lua, LuaCs and Multiplayer (one result each in the browse taxonomy). They should not be mistaken for broad category totals.

## Cross-cutting text searches

| Search term | Search result count | Sample entries |
|---|---:|---:|
| AI | 2019 | 90 |
| bot | 1634 | 90 |
| automation | 1133 | 90 |
| crew | 8705 | 90 |
| singleplayer | 312 | 90 |
| reactor | 6888 | 90 |
| sonar | 1554 | 90 |
| medical | 3602 | 90 |
| surgery | 255 | 90 |
| monster | 1450 | 90 |
| weapon | 5298 | 90 |
| mission | 2665 | 90 |
| campaign | 2909 | 89 |
| faction | 275 | 90 |
| cosmetic | 126 | 90 |
| sound | 1117 | 90 |
| performance | 1215 | 90 |
| LuaCs | 1593 | 90 |
| translation | 797 | 90 |
| Chinese | 372 | 90 |
| 汉化 | 2128 | 89 |
| 中文 | 2859 | 90 |
| submarine | 13058 | 90 |
| outpost | 1984 | 90 |
| wreck | 1232 | 90 |
| map | 753 | 90 |
| graphics | 57 | 57 |
| texture | 451 | 89 |
| animation | 509 | 90 |
| total conversion | 1045 | 90 |
| roleplay | 249 | 90 |

These terms supplement the Workshop tags. For example, AI, bot and automation are searchable themes but are not substantial standalone tag categories.

## Second-level ecosystem layers

These layers are an organizational view of overlapping Steam tags, not quality rankings or exclusive categories.

| Layer | Sample items | Share of 5,243-item sample |
|---|---:|---:|
| Submarine and vessels | 1731 | 33.0% |
| World and exploration | 963 | 18.4% |
| Creatures and events | 627 | 12.0% |
| Items, equipment and combat | 1964 | 37.5% |
| Systems and mechanics | 1437 | 27.4% |
| Visuals and localization | 970 | 18.5% |
| Execution layer | 656 | 12.5% |

An item can belong to several layers. Across these seven groups, the sample's number of layer memberships per item was:
0 layers: 682; 1 layers: 2344; 2 layers: 1247; 3 layers: 591; 4 layers: 228; 5 layers: 92; 6 layers: 48; 7 layers: 11

682 sampled items did not fall into these seven broad groups; they remain in the raw database rather than being discarded.

## Neutral quality and maintenance signals

Steam exposes a star-rating field and vote count. In this sample, star_rating = -1 means no rating was recorded; rated items use the 0?5 scale.

The following statistics use only the direct tag-query sample (trend, most-recent and top-rated pages 1?5), not every item in each tag. They are descriptive signals, not a quality ranking. The sample is stratified by ranking pages rather than randomly drawn.

| Tag | Direct sample | Rated share | Median stars among rated | Median votes | Median lifetime subs | Updated in last 365 days |
|---|---:|---:|---:|---:|---:|---:|
| Submarine | 420 | 36.4% | 4 | 3 | 48 | 78.6% |
| Item | 394 | 45.9% | 5 | 13 | 899 | 76.1% |
| Art | 375 | 57.1% | 4.0 | 47 | 1638 | 76.0% |
| QOL | 356 | 43.3% | 4.0 | 11 | 358 | 100.0% |
| Gameplay mechanics | 349 | 38.7% | 4 | 10 | 264 | 100.0% |
| Item assembly | 330 | 50.6% | 4 | 26 | 605 | 77.6% |
| Client-side | 325 | 39.7% | 4 | 14 | 493 | 99.7% |
| Environment | 323 | 55.7% | 4.0 | 45 | 1600 | 76.5% |
| Equipment | 319 | 41.7% | 4 | 15 | 391 | 100.0% |
| Monster | 313 | 55.0% | 4.0 | 40 | 1548 | 74.4% |
| Server-side | 307 | 34.9% | 4 | 11 | 390 | 100.0% |
| Total conversion | 301 | 54.8% | 4 | 37 | 1181 | 77.7% |
| Weapons | 296 | 38.5% | 4.0 | 12 | 314 | 100.0% |
| Language | 294 | 43.9% | 4 | 16 | 666 | 79.3% |
| Mission | 293 | 50.9% | 4 | 27 | 1343 | 82.3% |
| Event set | 282 | 53.2% | 4.0 | 36 | 1579 | 80.9% |
| Medical | 265 | 23.4% | 4.0 | 8 | 222 | 100.0% |
| Outpost | 192 | 15.1% | 4 | 1 | 21 | 100.0% |
| Game mode | 161 | 14.9% | 4.0 | 1 | 49 | 100.0% |
| Wreck | 118 | 13.6% | 4.0 | 1 | 29 | 100.0% |
| Library | 94 | 14.9% | 4.0 | 1 | 43 | 100.0% |
| Beacon station | 85 | 17.6% | 4 | 1 | 15 | 100.0% |
| Ruin | 51 | 13.7% | 4 | 1 | 19 | 100.0% |

Interpretation cautions:
- A high median rating with few votes is weak evidence; rated share and vote count must be read together.
- High lifetime subscriptions measure adoption, not necessarily current compatibility or quality.
- Recent updates may be maintenance, compatibility fixes or new content; they do not automatically mean quality.
- Tags overlap, and ranking-based sampling favors items visible in at least one of the three sort modes.

## Examples by tag (not recommendations)

### Submarine — 48510 tagged entries
- Popular examples in sampled results: DynamicEuropa [2532991202]; [VH] The Iroh [2602920829]; Baroverhaul [3279470465]
- Recent examples in sampled results: IO Storage - Global Inventory Terminal [3848470320]; Penumbra [3849378791]; 逆戟鲸+ [3851276229]

### Item — 7588 tagged entries
- Popular examples in sampled results: DynamicEuropa [2532991202]; [Legacy] EK | Armory [1769403760]; Barotraumatic [2518816103]
- Recent examples in sampled results: IO Storage - Global Inventory Terminal [3848470320]; Unlimited Items Ammo (Updated + DLC) [3851686693]; EasyAlarm [3851707597]

### Item assembly — 3191 tagged entries
- Popular examples in sampled results: EK Mods for 1.x.x.x [2954237072]; EuropaWar [2902324647]; Sounds Of Europa [2347002377]
- Recent examples in sampled results: Time of Sins（T.S.M Folk Tale Expansion Pack） [3776732396]; [LK]THE MOD [3595081653]; SET燃烬BurningAsh [3236043692]

### Art — 2380 tagged entries
- Popular examples in sampled results: DynamicEuropa [2532991202]; [EA-HI]木卫二萌化计划 [2809175631]; oClockRadar / Sonar [Alt Appearance] [2651492771]
- Recent examples in sampled results: QoL - Medical icons [3748775860]; ICEY - 潜渊症 [3830243682]; [LK]THE MOD [3595081653]

### Environment — 1473 tagged entries
- Popular examples in sampled results: Shipwrecks Extended [2095211492]; DynamicEuropa [2532991202]; Beacons Extended [2389600483]
- Recent examples in sampled results: ETZM [3697365066]; Farmer job [3828205555]; Advanced AI - Smarter Bots (AI Mining Order) [3822006749]

### Monster — 1512 tagged entries
- Popular examples in sampled results: Improved Husks [2085783214]; Barotraumatic [2518816103]; New Wrecks For Barotrauma (With sellable wrecks) [2184257427]
- Recent examples in sampled results: Time of Sins（T.S.M Folk Tale Expansion Pack） [3776732396]; [LK]THE MOD [3595081653]; StarCraft Mod-星际争霸模组 [3800111304]

### Total conversion — 1173 tagged entries
- Popular examples in sampled results: LuaCsForBarotrauma [2559634234]; DynamicEuropa [2532991202]; Performance Fix [2701251094]
- Recent examples in sampled results: ETZM [3697365066]; Advanced AI - Smarter Bots (AI Mining Order) [3822006749]; SET燃烬BurningAsh [3236043692]

### QOL — 1119 tagged entries
- Popular examples in sampled results: Soundproof Walls 2.0 [3153737715]; Anime Waifu [3100128373]; Better XP Rates [2652506080]
- Recent examples in sampled results: NTCS Assistent [3752965122]; IO Storage - Global Inventory Terminal [3848470320]; Unlimited Items Ammo (Updated + DLC) [3851686693]

### Language — 1090 tagged entries
- Popular examples in sampled results: T.S.M MISSIONS - 问君此去几时还 [2852411866]; Enhanced Husks [3101033027]; [BOS]中文优化 停止更新 [2608626775]
- Recent examples in sampled results: （老虎脱粒机汉化组整合）潜渊症模组汉化补丁整合包 [2861028841]; BaroVoices TTS [3743418569]; SET燃烬BurningAsh [3236043692]

### Mission — 1053 tagged entries
- Popular examples in sampled results: Shipwrecks Extended [2095211492]; DynamicEuropa [2532991202]; Barotraumatic [2518816103]
- Recent examples in sampled results: Time of Sins（T.S.M Folk Tale Expansion Pack） [3776732396]; [LK]THE MOD [3595081653]; StarCraft Mod-星际争霸模组 [3800111304]

### Gameplay mechanics — 846 tagged entries
- Popular examples in sampled results: Enhanced Armaments [2764968387]; Real Sonar [2936760984]; Soundproof Walls 2.0 [3153737715]
- Recent examples in sampled results: Private Screen Broadcast Horror UI [3851838014]; UNKNOWN INFECTION [3851837538]; Time of Sins（T.S.M Folk Tale Expansion Pack） [3776732396]

### Equipment — 834 tagged entries
- Popular examples in sampled results: Enhanced Armaments [2764968387]; T.S.M MISSIONS - 问君此去几时还 [2852411866]; Anime Waifu [3100128373]
- Recent examples in sampled results: Unlimited Items Ammo (Updated + DLC) [3851686693]; Time of Sins（T.S.M Folk Tale Expansion Pack） [3776732396]; Press R to Reload GE Compatible Patch (修复版) [3851823660]

### Event set — 810 tagged entries
- Popular examples in sampled results: DynamicEuropa [2532991202]; Improved Husks [2085783214]; Barotraumatic [2518816103]
- Recent examples in sampled results: Time of Sins（T.S.M Folk Tale Expansion Pack） [3776732396]; Enhanced Reactors — AI Awareness Addon [3850605209]; [LK]THE MOD [3595081653]

### Server-side — 659 tagged entries
- Popular examples in sampled results: LuaCsForBarotrauma [2559634234]; Movable and Sellable Wrecks [2772926011]; T.S.M MISSIONS - 问君此去几时还 [2852411866]
- Recent examples in sampled results: IO Storage - Global Inventory Terminal [3848470320]; Unlimited Items Ammo (Updated + DLC) [3851686693]; Multiplayer Character Switch [3792099006]

### Client-side — 661 tagged entries
- Popular examples in sampled results: LuaCsForBarotrauma [2559634234]; Movable and Sellable Wrecks [2772926011]; T.S.M MISSIONS - 问君此去几时还 [2852411866]
- Recent examples in sampled results: NTCS Assistent [3752965122]; IO Storage - Global Inventory Terminal [3848470320]; BaroUI — HTML/CSS UI framework [3840968580]

### Weapons — 645 tagged entries
- Popular examples in sampled results: Enhanced Armaments [2764968387]; T.S.M MISSIONS - 问君此去几时还 [2852411866]; Fully functional Russian roulette [3031160176]
- Recent examples in sampled results: Unlimited Items Ammo (Updated + DLC) [3851686693]; Time of Sins（T.S.M Folk Tale Expansion Pack） [3776732396]; Comically oversized physgun (currently non-functional; added purely for fun) [3851819557]

### Medical — 478 tagged entries
- Popular examples in sampled results: Enhanced Armaments [2764968387]; [OUTDATED] Neurotrauma [3190189044]; T.S.M MISSIONS - 问君此去几时还 [2852411866]
- Recent examples in sampled results: NTCS Assistent [3752965122]; QoL - Medical icons [3748775860]; Time of Sins（T.S.M Folk Tale Expansion Pack） [3776732396]

### Outpost — 211 tagged entries
- Popular examples in sampled results: T.S.M MISSIONS - 问君此去几时还 [2852411866]; More Content for Europa [3696204435]; Touhou Deep Sea Operation Team [2941124988]
- Recent examples in sampled results: EasyAlarm [3851707597]; Time of Sins（T.S.M Folk Tale Expansion Pack） [3776732396]; Enhanced Reactors — AI Awareness Addon [3850605209]

### Game mode — 161 tagged entries
- Popular examples in sampled results: Lethal Company Gamemode [3460834908]; Husk Survival Gamemode [3400356217]; Blue Archive Mod Epic Anime RPG [3467485193]
- Recent examples in sampled results: SET燃烬BurningAsh [3236043692]; NO MORE Scurrywag!!! 禁止窜窜怪生成 [3851700652]; NO MORE MOD ITEMS FRAME 站点乱刷物资修复框架 [3851699030]

### Wreck — 118 tagged entries
- Popular examples in sampled results: New Wrecks For Barotrauma (With sellable wrecks) [2184257427]; Movable and Sellable Wrecks [2772926011]; T.S.M MISSIONS - 问君此去几时还 [2852411866]
- Recent examples in sampled results: SET燃烬BurningAsh [3236043692]; Vanilla+ stuff [3837852515]; Touhou Deep Sea Operation Team [2941124988]

### Library — 94 tagged entries
- Popular examples in sampled results: LuaCsForBarotrauma [2559634234]; Vanilla_Components_Expanded [3606054332]; Hunter's Genetics - Base [3490462218]
- Recent examples in sampled results: SET燃烬BurningAsh [3236043692]; NO MORE Scurrywag!!! 禁止窜窜怪生成 [3851700652]; NO MORE MOD ITEMS FRAME 站点乱刷物资修复框架 [3851699030]

### Beacon station — 85 tagged entries
- Popular examples in sampled results: ADV Beacon Stations [2544952900]; More Content for Europa [3696204435]; Touhou Deep Sea Operation Team [2941124988]
- Recent examples in sampled results: [LK]THE MOD [3595081653]; StarCraft Mod-星际争霸模组 [3800111304]; SET燃烬BurningAsh [3236043692]

### Ruin — 51 tagged entries
- Popular examples in sampled results: T.S.M MISSIONS - 问君此去几时还 [2852411866]; Anomalous Artefacts [3169653196]; SET燃烬BurningAsh [3236043692]
- Recent examples in sampled results: SET燃烬BurningAsh [3236043692]; Barotrauma 2.5D & 3D Ship Editor [3849650272]; XCOM Enemy Unknown [3596686509]

### Outdated — 45 tagged entries
- Popular examples in sampled results: [OUTDATED] Neurotrauma [3190189044]; Paintable Items [2976945410]; Placebo's Performance Mod [3755843319]
- Recent examples in sampled results: Nehalennia-М [3567009669]; Neurotrauma [3846627004]; 座头鲸五 [3851379920]

## Collection ecosystem

- 383 distinct collections sampled across three sort modes and five pages per mode.
- 15032 collection-to-mod membership links.
- 3646 distinct child mod IDs.
- 3514 resolved child IDs; 132 unresolved.

### Most frequently included child items (sampled collections)

| Workshop ID | Collection count | Item |
|---|---:|---|
| 2559634234 | 279 | LuaCsForBarotrauma |
| 2518816103 | 166 | Barotraumatic |
| 2532991202 | 157 | DynamicEuropa |
| 3153737715 | 153 | Soundproof Walls 2.0 |
| 3231293294 | 148 | BetterHealthUI (Rework) |
| 2807566753 | 113 | Dont Open Debug Console On Errors |
| 2795927223 | 113 | UNRESOLVED |
| 2701251094 | 109 | Performance Fix |
| 2095211492 | 106 | Shipwrecks Extended |
| 3413495302 | 106 | Press R to Reload |
| 2389600483 | 103 | Beacons Extended |
| 2936760984 | 91 | Real Sonar |
| 2764968387 | 88 | Enhanced Armaments |
| 2184257427 | 81 | New Wrecks For Barotrauma (With sellable wrecks) |
| 2544952900 | 80 | ADV Beacon Stations |
| 2968896556 | 78 | Enhanced Immersion |
| 3217556378 | 75 | Immersive Ignitables |
| 2772926011 | 72 | Movable and Sellable Wrecks |
| 3114087512 | 71 | Immersive Repairs |
| 2767049553 | 69 | Wreck Locator |
| 2085783214 | 68 | Improved Husks |
| 2907491279 | 68 | DynamicEuropa - Stations From Beyond Outpost Pack |
| 2811300302 | 65 | BetterFabricatorUI |
| 3279470465 | 64 | Baroverhaul |
| 3239164008 | 62 | Immersive Crates |
| 3744761298 | 60 | Neurotrauma CS |
| 3190189044 | 60 | [OUTDATED] Neurotrauma |
| 2954998725 | 59 | Hungry Europans |
| 2986079116 | 59 | Total Russian Translation (TRT) |
| 3371925534 | 55 | Guns Enhanced |
| 2852411866 | 55 | T.S.M MISSIONS - 问君此去几时还 |
| 3000949045 | 51 | EK Gunnery Remastered（EK Gunnery 重製版） |
| 3008781099 | 49 | EK Utilities Remastered（EK Utilities 重製版） |
| 3089776991 | 48 | Immersive Ammunition Boxes |
| 2683570256 | 48 | 32x Stack |

This frequency measures presence in the sampled collections, not quality or suitability.

### Larger sampled collections

| Collection | Items | Last updated (UTC) |
|---|---:|---|
| 12月6日 (3851788543) | 228 | 2026-12-06 |
| GurmaN 6 (3851201523) | 207 | 2026-12-05 |
| Test (3851587711) | 180 | 2026-12-06 |
| лучшая игра в мире (3851449968) | 179 | 2026-12-05 |
| 科幻又不坏的潜艇们 Sci-fi and not bad submarines (3333739951) | 160 | 2026-10-13 |
| kolda (3851321912) | 155 | 2026-12-05 |
| Modded Server Preset (2901816864) | 153 | 2026-12-03 |
| Memdfmaefe (3851544341) | 151 | 2026-12-06 |
| Below The Abyss: Redux [Optimized Load Order] (3562506377) | 150 | 2026-10-20 |
| Давление на Капитана 2 (PRESSURE ON THE CAPTAIN 2) (3544838746) | 150 | 2026-02-20 |
| 多模组高难问君CQB神经创伤 (2026-11-3可用无崩溃) (3611523381) | 126 | 2026-11-03 |
| BABABABARATRAUUUUUUMA (3849639888) | 120 | 2026-12-02 |
| ZFC专用 (3851610259) | 118 | 2026-12-06 |
| BrainDeath_v1.6.6 (3469068287) | 116 | 2026-02-26 |
| Code: Excrementum (3663015661) | 116 | 2026-04-10 |
| 联机 (3738926984) | 115 | 2026-12-03 |
| 1 (3763155619) | 110 | 2026-09-21 |
| Cydron modpack (3851674443) | 110 | 2026-12-06 |
| IronTrauma │ The Most Complex Collection (3477840261) | 110 | 2026-12-06 |
| Bilibili 欢迎前往地狱 Welcome to the hell 同舟共寄 白鹰服 (2817643939) | 109 | 2023-11-07 |
| Теоретически мы не утонем (3827052043) | 105 | 2026-11-03 |
| Immersive masochism (3298487342) | 103 | 2026-01-10 |
| 菜鸟の自用合集 (2966153885) | 103 | 2024-03-16 |
| 88888 (3851123635) | 102 | 2026-12-05 |
| As Above... So Below... (3851579894) | 100 | 2026-12-06 |
| 合集 (3790851677) | 99 | 2026-12-05 |
| 超好玩的自用合集!!!!!! (3569590288) | 97 | 2026-08-05 |
| The Europan Skippers (3851568300) | 96 | 2026-12-06 |
| 【极境明烛】鲸跃深海，烛照极境 / 2026.02 / 无界巡游赛启用合集 (3664710513) | 96 | 2026-02-13 |
| цуукцпа (3851382634) | 95 | 2026-12-05 |
| 潜渊症MOD合集 (3759595769) | 94 | 2026-07-09 |
| 1245 (3851730938) | 92 | 2026-12-06 |
| 重度私宅的木卫二之梦 (3413370716) | 92 | 2025-07-16 |
| 佛伦の2024优化后整合包 (3239923697) | 91 | 2024-05-12 |
| Main BaraCollection by StiGMa and CO (2920963645) | 90 | 2026-02-02 |
| Waifutraumatic mods (3059351607) | 89 | 2023-11-19 |
| todos mis mods (3851504358) | 88 | 2026-12-06 |
| Баротравма головного мозга (3601907044) | 88 | 2026-05-25 |
| The Lavender Retinue (3766000402) | 87 | 2026-07-23 |
| 多人AI (3851648434) | 86 | 2026-12-06 |
| Smooth Sailing (3479427158) | 84 | 2025-11-11 |
| degotrauma v2 (3851131509) | 84 | 2026-12-05 |
| Barotrauma Сборка модов [Mod-Pack] RU (3532659347) | 83 | 2025-10-29 |
| Type Shi (3759133173) | 82 | 2026-11-22 |
| barotrauma (3851579634) | 82 | 2026-12-06 |
| multiplayer (3851616521) | 82 | 2026-12-06 |
| 1 (3563287643) | 81 | 2026-12-05 |
| New mods (3851630588) | 81 | 2026-12-06 |
| 渊深，启动！二次元化木卫二大冒险！ (3487974503) | 81 | 2026-06-20 |
| Clownada (3724596781) | 80 | 2026-06-13 |

## Files

- BROWSE_SAMPLE_EXPANDED.csv: deduplicated mod/item and collection browse records.
- BROWSE_SNAPSHOT_EXPANDED.json: raw page-level results, including collection child lists.
- QUERY_SUMMARY_EXPANDED.csv: all 651 query counts and page metadata.
- TAG_OVERVIEW_EXPANDED.csv: tag counts and examples.
- LAYER_OVERVIEW_EXPANDED.csv: neutral second-level ecosystem layers.
- TAG_QUALITY_SIGNALS_EXPANDED.csv: rating, vote, adoption and recency indicators.
- KEYWORD_OVERVIEW_EXPANDED.csv: keyword result counts and examples.
- COLLECTION_OVERVIEW_EXPANDED.csv: sampled collections and child counts.
- COLLECTION_MEMBERSHIP_EXPANDED.csv: collection-to-child ID relationships.
- COLLECTION_CHILD_DETAILS_EXPANDED.csv: resolved metadata for collection child mods.
- COLLECTION_COMMON_ITEMS_EXPANDED.csv: most frequently included mods across sampled collections.

## What this survey does not claim

- It is not a complete crawl of all 85,606 mod/item entries or all 75,422 collections.
- Trend, recency and top-rated sorting produce a stratified sample, not a random statistical sample.
- No sampled mod has been approved, rejected, installed or tested.
- The survey does not yet determine latest-game compatibility, localization completeness, dependency correctness or load-order compatibility.

Next stage should deepen coverage where pages remain large, then inspect ecosystem structure and representative works without applying user-preference filters.