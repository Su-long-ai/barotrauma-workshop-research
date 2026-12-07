# Static fleet manifest V3

Scope: actual .sub entity evidence for Barotrauma 1.15.34.1. This is a static/cloud gate, not a claim of in-client runtime validation.

## Default EA + T.S.M fleet

| Bucket | Role | Workshop | Submarine | Raw role | MAIN | Perf | Crew | Armor | Mobility | Logic | Guns | Large | Craft | Fab/Decon/Med | Game | Chinese gate |
|---|---|---:|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| MAIN | ATTACK | 3428506670 | NewRadiantVoyager-FIX | 1667.53 | 1580.49 | MODERATE | 5.0-20.0 | 60 | 158.544 | 290 | 19 | 12 | 2 | 2/2/2 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | ATTACK | 3596686509 | NewRadiantVoyager-FIX | 1667.53 | 1580.49 | MODERATE | 5.0-20.0 | 60 | 158.544 | 290 | 19 | 12 | 2 | 2/2/2 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | BATTLESHIP | 3844743799 | 红晨T级超重型潜艇 | 5065.42 | 5008.29 | MODERATE | 10.0-20.0 | 60 | 54.939 | 270 | 67 | 64 | 0 | 1/1/2 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | BATTLESHIP | 3851110956 | CRUX  欧若拉号  MK-X | 3151.41 | 2908.02 | HIGH | 5.0-10.0 | 60 | 140.197 | 534 | 48 | 29 | 0 | 2/10/1 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN_BASELINE | BATTLESHIP | 2852411866 | 【TSM】重型火力支援舰 '关外' | 1310.3 | 1273.1 | MODERATE | 4.0-10.0 | 60 | 157.059 | 139 | 22 | 4 | 0 | 2/2/1 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | CARRIER | 3850067179 | Bastion F 1.06 | 4836.31 | 4703.9 | HIGH | 2.0-12.0 | 60 | 123.756 | 30 | 18 | 12 | 16 | 31/21/2 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | CARRIER | 2945804362 | 电路合集 | 4449.36 | 3858.49 | EXTREME | 1.0-1.0 | 40.54 | 181.249 | 1146 | 36 | 17 | 4 | 0/0/0 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 2947218169 | The Patchwork Minelayer [FPS+] | 1890.22 | 1716.58 | HIGH | 5.0-16.0 | 60 | 23.709 | 409 | 19 | 10 | 1 | 2/4/2 | 1.15.33.2 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 3850532671 | LINSHI | 1671.31 | 1536.78 | HIGH | 12.0-16.0 | 60 | 14.028 | 394 | 18 | 4 | 0 | 2/2/2 | 1.15.34.1 | PASS_CN_EVIDENCE |

## Role shortlists (default route MAIN + OPTIONAL)

These are static candidates ranked by performance-adjusted MAIN selection score; runtime acceptance remains a separate gate.

### BATTLESHIP

| Bucket | Workshop | Submarine | MAIN score | vs 关外 | Perf | Version | Language | Why role |
|---|---:|---|---:|---:|---|---|---|---|
| MAIN | 3844743799 | 红晨T级超重型潜艇 | 5008.29 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=67 |
| OPTIONAL | 3839366454 | 셸그라인더 | 4698.23 | 3098.44 | HIGH | EXACT | REVIEW_VISIBLE_TEXT | heavy_turret_count=77 |
| OPTIONAL | 3839366454 | Shellgrinder | 4696.19 | 3098.44 | HIGH | EXACT | REVIEW_VISIBLE_TEXT | heavy_turret_count=77 |
| OPTIONAL | 3839366454 | DSV Shellgrinder | 3800.66 | 2281.88 | HIGH | EXACT | REVIEW_VISIBLE_TEXT | heavy_turret_count=64 |
| OPTIONAL | 3844743799 | 红晨级重型潜艇 | 3650.65 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=48 |
| MAIN | 3851110956 | CRUX  欧若拉号  MK-X | 2908.02 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=48 |
| OPTIONAL | 3851156918 | CRUX  欧若拉号  MK-EX PRO | 2907.06 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=48 |
| OPTIONAL | 3851657160 | CRUX  欧若拉号 MK-8 | 2887.83 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=48 |
| OPTIONAL | 3851849835 | CRUX  欧若拉号 MK-18 | 2887.83 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=48 |
| OPTIONAL | 3116931023 | [LRSS] D-15歼星舰 | 2880.82 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=42 |

### CARRIER

| Bucket | Workshop | Submarine | MAIN score | vs 关外 | Perf | Version | Language | Why role |
|---|---:|---|---:|---:|---|---|---|---|
| MAIN | 3850067179 | Bastion F 1.06 | 4703.9 |  | HIGH | EXACT | PASS_CN_EVIDENCE | linked_craft_count=16 |
| MAIN | 2945804362 | 电路合集 | 3858.49 |  | EXTREME | EXACT | PASS_CN_EVIDENCE | linked_craft_count=4 |
| OPTIONAL | 3506299288 | RCP - Blach Hand | 3372.51 |  | MODERATE | CURRENT_LINE | PASS_LOW_VISIBLE_TEXT | linked_craft_count=6 |
| OPTIONAL | 3774257277 | Remora Plus | 3137.5 |  | EXTREME | EXACT | PASS_CN_EVIDENCE | linked_craft_count=4 |
| OPTIONAL | 3561528390 | Remora Pro | 3116.74 |  | EXTREME | EXACT | PASS_CN_EVIDENCE | linked_craft_count=4 |
| OPTIONAL | 3263259861 | SAO-Dry pot 干锅号 Submarine | 2663.7 |  | EXTREME | EXACT | PASS_CN_EVIDENCE | linked_craft_count=4 |
| OPTIONAL | 3841478895 | 碎月级运输舰 | 2030.31 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | linked_craft_count=5 |
| OPTIONAL | 3841478895 | 碎月级运输舰(dlc) | 2003.3 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | linked_craft_count=5 |
| OPTIONAL | 3330701878 | 海夜曲级洋誓歌号 | 1825.71 | 116.59 | EXTREME | EXACT | PASS_CN_EVIDENCE | external_role_override |
| OPTIONAL | 3506299288 | RCP - S-7 SWARMER | 1785.29 |  | MODERATE | CURRENT_LINE | PASS_LOW_VISIBLE_TEXT | linked_craft_count=4 |

### ATTACK

| Bucket | Workshop | Submarine | MAIN score | vs 关外 | Perf | Version | Language | Why role |
|---|---:|---|---:|---:|---|---|---|---|
| MAIN | 3428506670 | NewRadiantVoyager-FIX | 1580.49 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| MAIN | 3596686509 | NewRadiantVoyager-FIX | 1580.49 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 3850486179 | Mirage-class 02 Herbert May | 1377.0 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 3849749737 | MA—邮差(T1) | 1353.6 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 2959089810 | G.E.C Capital Ship | 1289.5 |  | MODERATE | EXACT | PASS_LOW_VISIBLE_TEXT | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 3724580862 | 双鱼座~Pisces | 1286.75 |  | LOW | EXACT | PASS_CN_EVIDENCE | attack_turret_count=15 |
| OPTIONAL | 3724580862 | 天蝎座~Scorpio | 1283.55 |  | LOW | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 3850583753 | 民主之锤-SSE2 | 1265.21 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 2801643929 | 潜龙级-镇海 | 1237.69 |  | MODERATE | CURRENT_LINE | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 3280940832 | 红色革命 | 1221.32 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | attack_turret_count=17 |

### SUPPORT

| Bucket | Workshop | Submarine | MAIN score | vs 关外 | Perf | Version | Language | Why role |
|---|---:|---|---:|---:|---|---|---|---|
| MAIN | 2947218169 | The Patchwork Minelayer [FPS+] | 1716.58 |  | HIGH | CURRENT_LINE | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 2947218169 | The Patchwork Minelayer | 1675.01 |  | HIGH | CURRENT_LINE | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 2947218169 | The Patchwork Minelayer J | 1633.49 |  | HIGH | CURRENT_LINE | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| MAIN | 3850532671 | LINSHI | 1536.78 |  | HIGH | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 3113876886 | Typhoon-Is-C -100th- | 1501.0 | -271.05 | HIGH | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 3707098164 | Kapteyn [T] | 1495.86 |  | LOW | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 2911269447 | 奇点级 | 1494.95 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 2959089810 | G.E.C Mother Bird | 1476.47 |  | LOW | EXACT | PASS_LOW_VISIBLE_TEXT | explicit_support_research_logistics_name |
| OPTIONAL | 3744659028 | 海鲨号MK1 | 1468.98 |  | LOW | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 3707098164 | Kapteyn [B] | 1437.72 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |

## HOLD distribution

| HOLD bucket | Count |
|---|---:|
| HOLD_VERSION | 1476 |
| HOLD_LOCALIZATION_REVIEW | 325 |
| HOLD_NON_FLEET_INCOMPLETE_VESSEL_EVIDENCE | 211 |
| HOLD_EK_RUNTIME | 66 |
| HOLD_RUNTIME_KNOWN_BUG | 9 |

## EK isolated route

EK candidates are separate from the default Enhanced Armaments fleet. Old saved game-version metadata remains HOLD until a client/runtime acceptance pass.

| Bucket | Role | Workshop | Submarine | Score | Game | Dependencies |
|---|---|---:|---|---:|---|---|
| HOLD_VERSION | BATTLESHIP | 3454722540 | C-X3K Dragon | 5965.77 | 1.12.7.0 |  |
| HOLD_VERSION | BATTLESHIP | 3454722540 | C-X3K-V Dragon | 5923.25 | 1.12.7.0 |  |
| HOLD_VERSION | CARRIER | 3582738667 | AAFS-V2 黑龙 | 4619.12 | 1.10.7.0 |  |
| HOLD_VERSION | CARRIER | 3510099848 | AAFS-V2 Emberfall CN 烬落级 | 4559.12 | 1.9.8.0 |  |
| HOLD_VERSION | CARRIER | 3510099848 | AAFS-V2 Emberfall CN 烬落级 价格修改 | 4559.12 | 1.9.8.0 |  |
| HOLD_EK_RUNTIME | BATTLESHIP | 3821564946 | 宇宙战舰大和号BBY-01 | 4306.98 | 1.15.34.1 |  |
| HOLD_EK_RUNTIME | BATTLESHIP | 3821564946 | 宇宙战舰大和号BBY-01（异种T1无限弹药智能版） | 4306.98 | 1.15.34.1 |  |
| HOLD_EK_RUNTIME | BATTLESHIP | 3821564946 | 宇宙战舰大和号BBY-01（异种T1无限弹药版） | 4306.98 | 1.15.34.1 |  |
| HOLD_EK_RUNTIME | BATTLESHIP | 3821564946 | 宇宙战舰大和号BBY-01（异种T1） | 4306.98 | 1.15.34.1 |  |
| HOLD_EK_RUNTIME | BATTLESHIP | 3821564946 | 宇宙战舰大和号BBY-01（异种T3） | 4306.98 | 1.15.34.1 |  |
| HOLD_VERSION | CARRIER | 3492526661 | AAFS-V2 Emberfall | 4131.62 | 1.12.7.0 |  |
| HOLD_VERSION | BATTLESHIP | 3775824911 | 末日凤凰座 | 3390.08 | 1.13.4.0 |  |
| HOLD_VERSION | BATTLESHIP | 3837754889 | Blank Shipyard - Count Dracula | 2912.0 | 1.13.5.0 |  |
| HOLD_EK_RUNTIME | BATTLESHIP | 3846344294 | ADAS‑117M1“DragoonⅡ” | 2892.3 | 1.15.33.2 |  |
| HOLD_VERSION | BATTLESHIP | 3207087655 | Medan 1.0 release | 2818.62 | 1.3.0.4 |  |

## Gates

- MAIN is restricted to BATTLESHIP / CARRIER / ATTACK / SUPPORT and globally deduplicated by Workshop root across role slots. A .sub must also pass a complete-vessel evidence gate (hulls, engine, crew, item/structure scale, physical area); saved assemblies/modules are held out even if Barotrauma can technically serialize them as Player submarines.
- MAIN/OPTIONAL requires exact 1.15.34.1 or current 1.15.x-line static metadata and no detected EK/EA military-route conflict.
- Only explicit player-visible English evidence can trigger HOLD_LOCALIZATION_REVIEW. Legacy rows without visible-text evidence remain OPTIONAL/REVIEW rather than being rejected, but cannot take a MAIN slot until reviewed; internal identifiers do not count as player-visible English.
- HOLD_VERSION is a compatibility hold, not proof that a ship fails on 1.15.34.1.
- External Workshop dependency and recent runtime-bug evidence can force a stricter HOLD than the embedded filelist alone. Steam PublishedFileDetails required-item evidence is merged when available; detected EK vs Enhanced Armaments disagreement becomes MILITARY_CONFLICT.
- LinkedSubmarine is split into craft vs obvious payload (ICBM/missile/torpedo/container/signal/decoy/mine). Automatic CARRIER classification requires an explicit carrier/mothership name or at least 3 linked craft; 1-2 auxiliary craft do not turn a battleship/attack ship into a carrier. Performance load still counts every linked entity.
- PerformanceLoadProxy is a static complexity proxy, not measured FPS. It only applies a moderate MAIN-selection penalty; strong ships are retained as OPTIONAL/HOLD rather than discarded.
- Runtime gameplay, pathfinding and performance acceptance still require an actual Barotrauma client pass.

## Counts

- parsed player candidates: **2601**
- default MAIN (including baseline): **9**
- OPTIONAL: **505**
- HOLD: **2087**
- EK-route candidates: **209**

Files emitted: full ranking, default MAIN, per-role MAIN, OPTIONAL, HOLD, and isolated EK-route CSVs.
