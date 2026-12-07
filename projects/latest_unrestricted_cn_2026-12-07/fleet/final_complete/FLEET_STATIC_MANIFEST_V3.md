# Static fleet manifest V3

Scope: actual .sub entity evidence for Barotrauma 1.15.34.1. This is a static/cloud gate, not a claim of in-client runtime validation.

## Default EA + T.S.M fleet

| Bucket | Role | Workshop | Submarine | Raw role | MAIN | Perf | Crew | Armor | Mobility | Logic | Guns | Large | Craft | Fab/Decon/Med | Game | Chinese gate |
|---|---|---:|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| MAIN | ATTACK | 3850067179 | Bastion F 1.06 | 2072.74 | 1940.33 | HIGH | 2.0-12.0 | 60 | 123.756 | 30 | 18 | 12 | 0 | 31/21/2 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | ATTACK | 3724580862 | 双鱼座~Pisces | 1297.39 | 1286.75 | LOW | 8.0-16.0 | 60 | 58.973 | 154 | 15 | 10 | 1 | 2/2/1 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | BATTLESHIP | 3851110956 | CRUX  欧若拉号  MK-X | 3151.41 | 2908.02 | HIGH | 5.0-10.0 | 60 | 140.197 | 534 | 48 | 29 | 0 | 2/10/1 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | BATTLESHIP | 3116931023 | [LRSS] D-15歼星舰 | 3041.41 | 2880.82 | HIGH | 5.0-12.0 | 60 | 1774.664 | 384 | 42 | 32 | 1 | 3/4/1 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN_BASELINE | BATTLESHIP | 2852411866 | 【TSM】重型火力支援舰 '关外' | 1310.3 | 1273.1 | MODERATE | 4.0-10.0 | 60 | 157.059 | 139 | 22 | 4 | 0 | 2/2/1 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | CARRIER | 3774257277 | Remora Plus | 3864.43 | 3027.5 | EXTREME | 15.0-20.0 | 60 | 77.162 | 957 | 59 | 30 | 3 | 3/2/1 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | CARRIER | 3330701878 | 海夜曲级洋誓歌号 | 2258.89 | 1825.71 | EXTREME | 3.0-6.0 | 60 | 254.664 | 881 | 21 | 4 | 6 | 1/1/1 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 2947218169 | The Patchwork Minelayer [FPS+] | 1890.22 | 1716.58 | HIGH | 5.0-16.0 | 60 | 23.709 | 409 | 19 | 10 | 1 | 2/4/2 | 1.15.33.2 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 3113876886 | Typhoon-Is-C -100th- | 1661.25 | 1501.0 | HIGH | 3.0-17.0 | 60 | 25.918 | 328 | 13 | 7 | 1 | 2/2/1 | 1.15.34.1 | PASS_CN_EVIDENCE |

## Role shortlists (default route MAIN + OPTIONAL)

These are static candidates ranked by performance-adjusted MAIN selection score; runtime acceptance remains a separate gate.

### BATTLESHIP

| Bucket | Workshop | Submarine | MAIN score | vs 关外 | Perf | Version | Language | Why role |
|---|---:|---|---:|---:|---|---|---|---|
| OPTIONAL | 3839366454 | 셸그라인더 | 4698.23 | 3098.44 | HIGH | EXACT | REVIEW_VISIBLE_TEXT | heavy_turret_count=77 |
| OPTIONAL | 3839366454 | Shellgrinder | 4696.19 | 3098.44 | HIGH | EXACT | REVIEW_VISIBLE_TEXT | heavy_turret_count=77 |
| OPTIONAL | 3839366454 | DSV Shellgrinder | 3800.66 | 2281.88 | HIGH | EXACT | REVIEW_VISIBLE_TEXT | heavy_turret_count=64 |
| MAIN | 3851110956 | CRUX  欧若拉号  MK-X | 2908.02 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=48 |
| OPTIONAL | 3851156918 | CRUX  欧若拉号  MK-EX PRO | 2907.06 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=48 |
| OPTIONAL | 3851657160 | CRUX  欧若拉号 MK-8 | 2887.83 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=48 |
| OPTIONAL | 3851849835 | CRUX  欧若拉号 MK-18 | 2887.83 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=48 |
| MAIN | 3116931023 | [LRSS] D-15歼星舰 | 2880.82 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=42 |
| OPTIONAL | 3113876886 | Typhoon-L -Storozhevoy- | 2735.48 | 1952.06 | EXTREME | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=68 |
| OPTIONAL | 3113876886 | Typhoon-M -Proryv- | 2694.2 | 2002.36 | EXTREME | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=69 |

### CARRIER

| Bucket | Workshop | Submarine | MAIN score | vs 关外 | Perf | Version | Language | Why role |
|---|---:|---|---:|---:|---|---|---|---|
| MAIN | 3774257277 | Remora Plus | 3027.5 |  | EXTREME | EXACT | PASS_CN_EVIDENCE | linked_craft_count=3 |
| OPTIONAL | 3561528390 | Remora Pro | 3006.74 |  | EXTREME | EXACT | PASS_CN_EVIDENCE | linked_craft_count=3 |
| MAIN | 3330701878 | 海夜曲级洋誓歌号 | 1825.71 | 116.59 | EXTREME | EXACT | PASS_CN_EVIDENCE | external_role_override |
| OPTIONAL | 3506299288 | RCP - S-7 SWARMER | 1785.29 |  | MODERATE | CURRENT_LINE | PASS_LOW_VISIBLE_TEXT | linked_craft_count=4 |
| OPTIONAL | 2888671244 | Humpback Großreinigung | 1272.08 | -136.26 | HIGH | CURRENT_LINE | PASS_CN_EVIDENCE | linked_craft_count=3 |
| OPTIONAL | 2888671244 | Humpback Großreinigung J | 1210.25 | -136.26 | HIGH | CURRENT_LINE | PASS_CN_EVIDENCE | linked_craft_count=3 |
| OPTIONAL | 3851349826 | Dome Three Eh | 1158.79 |  | LOW | EXACT | PASS_LOW_VISIBLE_TEXT | linked_craft_count=3 |
| OPTIONAL | 3851349826 | Dome Three Eh (2) | 1158.79 |  | LOW | EXACT | PASS_LOW_VISIBLE_TEXT | linked_craft_count=3 |

### ATTACK

| Bucket | Workshop | Submarine | MAIN score | vs 关外 | Perf | Version | Language | Why role |
|---|---:|---|---:|---:|---|---|---|---|
| MAIN | 3850067179 | Bastion F 1.06 | 1940.33 |  | HIGH | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 3428506670 | NewRadiantVoyager-FIX | 1580.49 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 3596686509 | NewRadiantVoyager-FIX | 1580.49 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 2959089810 | G.E.C Capital Ship | 1289.5 |  | MODERATE | EXACT | PASS_LOW_VISIBLE_TEXT | explicit_attack_cruiser_destroyer_name |
| MAIN | 3724580862 | 双鱼座~Pisces | 1286.75 |  | LOW | EXACT | PASS_CN_EVIDENCE | attack_turret_count=15 |
| OPTIONAL | 3724580862 | 天蝎座~Scorpio | 1283.55 |  | LOW | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 2801643929 | 潜龙级-镇海 | 1237.69 |  | MODERATE | CURRENT_LINE | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 3280940832 | 红色革命 | 1221.32 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | attack_turret_count=17 |
| OPTIONAL | 3428506670 | NewRadiantVoyager-T3 | 1208.09 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 3596686509 | NewRadiantVoyager-T3 | 1208.09 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |

### SUPPORT

| Bucket | Workshop | Submarine | MAIN score | vs 关外 | Perf | Version | Language | Why role |
|---|---:|---|---:|---:|---|---|---|---|
| MAIN | 2947218169 | The Patchwork Minelayer [FPS+] | 1716.58 |  | HIGH | CURRENT_LINE | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 2947218169 | The Patchwork Minelayer | 1675.01 |  | HIGH | CURRENT_LINE | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 2947218169 | The Patchwork Minelayer J | 1633.49 |  | HIGH | CURRENT_LINE | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| MAIN | 3113876886 | Typhoon-Is-C -100th- | 1501.0 | -271.05 | HIGH | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 2911269447 | 奇点级 | 1494.95 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 2959089810 | G.E.C Mother Bird | 1476.47 |  | LOW | EXACT | PASS_LOW_VISIBLE_TEXT | explicit_support_research_logistics_name |
| OPTIONAL | 3744659028 | 海鲨号MK1 | 1468.98 |  | LOW | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 3802690487 | -O·M·A DIJIANG帝江号 | 1392.17 |  | MODERATE | CURRENT_LINE | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 3032900225 | 夸克级 | 1290.15 |  | LOW | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 3506299288 | RCP - ATLAS | 1286.4 |  | LOW | CURRENT_LINE | PASS_CN_EVIDENCE | support_facilities=5 |

## HOLD distribution

| HOLD bucket | Count |
|---|---:|
| HOLD_VERSION | 1472 |
| HOLD_LOCALIZATION_REVIEW | 473 |
| HOLD_NON_FLEET_INCOMPLETE_VESSEL_EVIDENCE | 197 |
| HOLD_EK_RUNTIME | 66 |
| HOLD_NON_FLEET_SEMANTIC | 19 |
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

- MAIN is restricted to BATTLESHIP / CARRIER / ATTACK / SUPPORT, requires crew capacity >=3, and is deduplicated by Workshop root, exact vessel fingerprint, and normalized vessel family. Saved circuits/modules/templates are held out even when serialized as Player submarines.
- MAIN/OPTIONAL requires exact 1.15.34.1 or current 1.15.x-line static metadata and no detected EK/EA military-route conflict.
- Explicit high-confidence English UI literals (for example Docking/Undocking, hatch controls, ammunition/fabricator labels) force HOLD_LOCALIZATION_REVIEW even when the same .sub also contains Chinese. Branding/internal identifiers alone do not trigger this gate.
- HOLD_VERSION is a compatibility hold, not proof that a ship fails on 1.15.34.1.
- External Workshop dependency and recent runtime-bug evidence can force a stricter HOLD than the embedded filelist alone. Steam PublishedFileDetails required-item evidence is merged when available; detected EK vs Enhanced Armaments disagreement becomes MILITARY_CONFLICT.
- LinkedSubmarine is split into craft vs payload/structural child (missiles, mines, armor plates, bay doors, elevators/colliders, etc.). Automatic CARRIER classification requires an explicit carrier/mothership name or at least 3 actual linked craft.
- Mega content roots that also inject missions/factions/characters/world systems remain OPTIONAL for fleet purposes instead of taking default MAIN slots; the fleet route should not drag in an unrelated overhaul just to obtain one embedded ship.
- PerformanceLoadProxy is a static complexity proxy, not measured FPS. It only applies a moderate MAIN-selection penalty; strong ships are retained as OPTIONAL/HOLD rather than discarded.
- Runtime gameplay, pathfinding and performance acceptance still require an actual Barotrauma client pass.

## Counts

- parsed player candidates: **2601**
- default MAIN (including baseline): **9**
- OPTIONAL: **356**
- HOLD: **2236**
- EK-route candidates: **209**

Files emitted: full ranking, default MAIN, per-role MAIN, OPTIONAL, HOLD, and isolated EK-route CSVs.
