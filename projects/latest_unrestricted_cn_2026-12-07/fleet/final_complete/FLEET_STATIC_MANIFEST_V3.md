# Static fleet manifest V3

Scope: actual .sub entity evidence for Barotrauma 1.15.34.1. This is a static/cloud gate, not a claim of in-client runtime validation.

## Default EA + T.S.M fleet

| Bucket | Role | Workshop | Submarine | Raw role | MAIN | Perf | Crew | Armor | Mobility | Logic | Guns | Large | Craft | Fab/Decon/Med | Game | Chinese gate |
|---|---|---:|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| MAIN | ATTACK | 3850067179 | Bastion F 1.06 | 2072.74 | 2020.33 | HIGH | 2.0-12.0 | 60 | 123.756 | 30 | 18 | 12 | 0 | 31/21/2 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | ATTACK | 2801643929 | 潜龙级-镇海 | 1350.98 | 1317.69 | MODERATE | 6.0-15.0 | 60 | 136.325 | 394 | 17 | 10 | 2 | 2/3/1 | 1.15.33.2 | PASS_CN_EVIDENCE |
| MAIN | BATTLESHIP | 3851110956 | CRUX  欧若拉号  MK-X | 3151.41 | 2988.02 | HIGH | 5.0-10.0 | 60 | 140.197 | 534 | 48 | 29 | 0 | 2/10/1 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | BATTLESHIP | 3116931023 | [LRSS] D-15歼星舰 | 3041.41 | 2960.82 | HIGH | 5.0-12.0 | 60 | 1774.664 | 384 | 42 | 32 | 1 | 3/4/1 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN_BASELINE | BATTLESHIP | 2852411866 | 【TSM】重型火力支援舰 '关外' | 1310.3 | 1353.1 | MODERATE | 4.0-10.0 | 60 | 157.059 | 139 | 22 | 4 | 0 | 2/2/1 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | CARRIER | 3330701878 | 海夜曲级洋誓歌号 | 2258.89 | 1905.71 | EXTREME | 3.0-6.0 | 60 | 254.664 | 881 | 21 | 4 | 6 | 1/1/1 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 2911269447 | 奇点级 | 1535.57 | 1574.95 | MODERATE | 6.0-8.0 | 60 | 225.89 | 259 | 17 | 9 | 1 | 1/1/1 | 1.15.34.1 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 3744659028 | 海鲨号MK1 | 1468.98 | 1548.98 | LOW | 4.0-7.0 | 60 | 36.661 | 112 | 19 | 5 | 1 | 1/1/1 | 1.15.34.1 | PASS_CN_EVIDENCE |

## Role shortlists (default route MAIN + OPTIONAL)

These are static candidates ranked by performance-adjusted MAIN selection score; runtime acceptance remains a separate gate.

### BATTLESHIP

| Bucket | Workshop | Submarine | MAIN score | vs 关外 | Perf | Version | Language | Why role |
|---|---:|---|---:|---:|---|---|---|---|
| MAIN | 3851110956 | CRUX  欧若拉号  MK-X | 2988.02 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=48 |
| MAIN | 3116931023 | [LRSS] D-15歼星舰 | 2960.82 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=42 |
| OPTIONAL | 3851156918 | CRUX  欧若拉号  MK-EX PRO | 2907.06 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=48 |
| OPTIONAL | 3851657160 | CRUX  欧若拉号 MK-8 | 2887.83 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=48 |
| OPTIONAL | 3851849835 | CRUX  欧若拉号 MK-18 | 2887.83 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=48 |
| OPTIONAL | 3595564764 | Primas | 2606.8 |  | MODERATE | EXACT | PASS_LOW_VISIBLE_TEXT | heavy_turret_count=61 |
| OPTIONAL | 3595564764 | Primas | 2606.8 |  | MODERATE | EXACT | PASS_LOW_VISIBLE_TEXT | heavy_turret_count=61 |
| OPTIONAL | 3447009588 | -精卫-JINGWEI-Цзинвэй- | 2590.37 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=36 |
| OPTIONAL | 3849615256 | 【LY】Yamato 大和号 | 2360.92 | 843.44 | MODERATE | EXACT | PASS_CN_EVIDENCE | external_role_override |
| OPTIONAL | 2876864061 | 幽灵-旋齿鲨号[plus]—DW | 2258.89 |  | HIGH | EXACT | PASS_CN_EVIDENCE | heavy_turret_count=33 |

### CARRIER

| Bucket | Workshop | Submarine | MAIN score | vs 关外 | Perf | Version | Language | Why role |
|---|---:|---|---:|---:|---|---|---|---|
| MAIN | 3330701878 | 海夜曲级洋誓歌号 | 1905.71 | 116.59 | EXTREME | EXACT | PASS_CN_EVIDENCE | external_role_override |
| OPTIONAL | 3724580862 | 天蝎座~Scorpio | 1745.36 |  | LOW | EXACT | PASS_CN_EVIDENCE | semantic_linked_craft_count=3 |

### ATTACK

| Bucket | Workshop | Submarine | MAIN score | vs 关外 | Perf | Version | Language | Why role |
|---|---:|---|---:|---:|---|---|---|---|
| MAIN | 3850067179 | Bastion F 1.06 | 2020.33 |  | HIGH | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 3724580862 | 狮子座~Leo | 1594.72 |  | LOW | EXACT | PASS_CN_EVIDENCE | external_role_override |
| OPTIONAL | 3428506670 | NewRadiantVoyager-FIX | 1580.49 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 3596686509 | NewRadiantVoyager-FIX | 1580.49 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| MAIN | 2801643929 | 潜龙级-镇海 | 1317.69 |  | MODERATE | CURRENT_LINE | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 2959089810 | G.E.C Capital Ship | 1289.5 |  | MODERATE | EXACT | PASS_LOW_VISIBLE_TEXT | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 3724580862 | 双鱼座~Pisces | 1286.75 |  | LOW | EXACT | PASS_CN_EVIDENCE | attack_turret_count=15 |
| OPTIONAL | 3280940832 | 红色革命 | 1221.32 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | attack_turret_count=17 |
| OPTIONAL | 3428506670 | NewRadiantVoyager-T3 | 1208.09 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |
| OPTIONAL | 3596686509 | NewRadiantVoyager-T3 | 1208.09 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_attack_cruiser_destroyer_name |

### SUPPORT

| Bucket | Workshop | Submarine | MAIN score | vs 关外 | Perf | Version | Language | Why role |
|---|---:|---|---:|---:|---|---|---|---|
| MAIN | 2911269447 | 奇点级 | 1574.95 |  | MODERATE | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| MAIN | 3744659028 | 海鲨号MK1 | 1548.98 |  | LOW | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 2959089810 | G.E.C Mother Bird | 1476.47 |  | LOW | EXACT | PASS_LOW_VISIBLE_TEXT | explicit_support_research_logistics_name |
| OPTIONAL | 3802690487 | -O·M·A DIJIANG帝江号 | 1392.17 |  | MODERATE | CURRENT_LINE | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 3032900225 | 夸克级 | 1290.15 |  | LOW | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |
| OPTIONAL | 3026448628 | Hermes | 1271.57 |  | MODERATE | CURRENT_LINE | REVIEW_VISIBLE_TEXT | explicit_support_research_logistics_name |
| OPTIONAL | 2959089810 | C.V.D Large Cargo ship | 1257.07 |  | LOW | EXACT | PASS_LOW_VISIBLE_TEXT | explicit_support_research_logistics_name |
| OPTIONAL | 3678905054 | 迅猛龙号 | 1206.6 |  | LOW | EXACT | PASS_CN_EVIDENCE | support_facilities=5 |
| OPTIONAL | 2959089810 | G.E.C Redge Under Construction | 1110.85 |  | LOW | EXACT | PASS_LOW_VISIBLE_TEXT | support_facilities=4 |
| OPTIONAL | 3724580862 | 水瓶座~Aquarius | 1099.44 |  | LOW | EXACT | PASS_CN_EVIDENCE | explicit_support_research_logistics_name |

## HOLD distribution

| HOLD bucket | Count |
|---|---:|
| HOLD_VERSION | 1469 |
| HOLD_LOCALIZATION_REVIEW | 582 |
| HOLD_NON_FLEET_INCOMPLETE_VESSEL_EVIDENCE | 197 |
| HOLD_EK_RUNTIME | 66 |
| HOLD_NON_FLEET_SEMANTIC | 19 |
| HOLD_RUNTIME_KNOWN_BUG | 10 |
| HOLD_DANGLING_LINKED_CRAFT | 6 |

## EK isolated route

EK candidates are separate from the default Enhanced Armaments fleet. Old saved game-version metadata remains HOLD until a client/runtime acceptance pass.

| Bucket | Role | Workshop | Submarine | Score | Game | Dependencies |
|---|---|---:|---|---:|---|---|
| HOLD_VERSION | BATTLESHIP | 3454722540 | C-X3K Dragon | 5965.77 | 1.12.7.0 |  |
| HOLD_VERSION | BATTLESHIP | 3454722540 | C-X3K-V Dragon | 5923.25 | 1.12.7.0 |  |
| HOLD_VERSION | CARRIER | 3510099848 | AAFS-V2 Emberfall CN 烬落级 | 4559.12 | 1.9.8.0 |  |
| HOLD_VERSION | CARRIER | 3510099848 | AAFS-V2 Emberfall CN 烬落级 价格修改 | 4559.12 | 1.9.8.0 |  |
| HOLD_VERSION | BATTLESHIP | 3582738667 | AAFS-V2 黑龙 | 4446.12 | 1.10.7.0 |  |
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
- LinkedSubmarine is split into craft vs payload/structural child. Declared craft references are only capability claims until their files/dependencies resolve; a per-sub override can HOLD dangling carrier links without suppressing the rest of the Workshop root.
- A deployable CARRIER MAIN slot additionally requires CarrierIntegrityGate=PASS from a current-root linked-craft resolution audit; unaudited or dangling craft claims cannot take a default carrier slot.
- Automatic carrier role from linked children now requires at least three semantically craft-like references (shuttle/drone/fighter/bomber/艇/无人机 etc.); generic modular .sub children do not establish carrier identity.
- When a full-V4 exact-roster accepted runtime exists, its eligible incumbents are pinned as MAIN; static rescoring alone cannot replace them. Challengers remain successors until an explicit replacement/full-profile runtime promotion.
- Mega content roots that also inject missions/factions/characters/world systems remain OPTIONAL for fleet purposes instead of taking default MAIN slots; the fleet route should not drag in an unrelated overhaul just to obtain one embedded ship.
- PerformanceLoadProxy is a static complexity proxy, not measured FPS. It only applies a moderate MAIN-selection penalty; strong ships are retained as OPTIONAL/HOLD rather than discarded.
- PASS_GLOBAL_FLEET_SELECTED_ROUND means a separate global FLEET profile proved exact selection plus real Round started with no hard server error. It is reusable evidence, but it does not replace the final default-fleet dedicated/client gate.
- A reusable exact selected-round PASS contributes only a small +80 MAIN-selection confidence bonus; it cannot rescue language, dependency, version, military-route, semantic-vessel, or known-runtime blockers.
- Runtime gameplay, pathfinding and performance acceptance still require an actual Barotrauma client pass.

## Counts

- parsed player candidates: **2601**
- default MAIN (including baseline): **8**
- OPTIONAL: **244**
- HOLD: **2349**
- EK-route candidates: **209**

Files emitted: full ranking, default MAIN, per-role MAIN, OPTIONAL, HOLD, and isolated EK-route CSVs.
