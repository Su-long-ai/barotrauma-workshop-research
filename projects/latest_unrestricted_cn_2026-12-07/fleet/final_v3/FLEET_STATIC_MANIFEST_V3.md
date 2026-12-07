# Static fleet manifest V3

Scope: actual .sub entity evidence for Barotrauma 1.15.34.1. This is a static/cloud gate, not a claim of in-client runtime validation.

## Default EA + T.S.M fleet

| Bucket | Role | Workshop | Submarine | Role score | Game | Turrets | Large | Shuttles | Docks | Chinese gate |
|---|---|---:|---|---:|---|---:|---:|---:|---:|---|
| MAIN | ATTACK | 3113876886 | Typhoon-Os-FC -Potemkin- | 1577.99 | 1.15.34.1 | 19 | 8 | 0 | 35 | PASS_CN_EVIDENCE |
| MAIN | ATTACK | 2888671244 | Humpback Großreinigung J | 1200.11 | 1.15.33.2 | 17 | 5 | 1 | 8 | PASS_CN_EVIDENCE |
| MAIN | BATTLESHIP | 3839366454 | Shellgrinder | 4948.74 | 1.15.34.1 | 77 | 49 | 1 | 4 | REVIEW_VISIBLE_TEXT |
| MAIN | BATTLESHIP | 3839366454 | 셸그라인더 | 4948.74 | 1.15.34.1 | 77 | 49 | 1 | 4 | REVIEW_VISIBLE_TEXT |
| MAIN_BASELINE | BATTLESHIP | 2852411866 | 【TSM】重型火力支援舰 '关外' | 1310.3 | 1.15.34.1 | 22 | 4 | 0 | 1 | PASS_CN_EVIDENCE |
| MAIN | CARRIER | 3055500324 | DA-Maelstrom (Remade) | 2319.46 | 1.15.34.1 | 38 | 14 | 3 | 3 | PASS_CN_EVIDENCE |
| MAIN | CARRIER | 3055500324 | DA-Maelstrom (H&H) | 1995.45 | 1.15.34.1 | 37 | 1 | 3 | 3 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 3113876886 | Typhoon-Is-C -100th- | 1661.25 | 1.15.34.1 | 13 | 7 | 0 | 6 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 3463800949 | BASILOSAURUS 龙王鲸级—运输舰 | 999.92 | 1.15.34.1 | 6 | 6 | 0 | 2 | PASS_CN_EVIDENCE |

## EK isolated route

EK candidates are separate from the default Enhanced Armaments fleet. Old saved game-version metadata remains HOLD until a client/runtime acceptance pass.

| Bucket | Role | Workshop | Submarine | Score | Game | Dependencies |
|---|---|---:|---|---:|---|---|
| HOLD_VERSION | CARRIER | 3492526661 | AAFS-V2 Emberfall | 3936.62 | 1.12.7.0 |  |
| HOLD_VERSION | BATTLESHIP | 3404628764 | ADAS-117 Dragoon | 2148.0 | 1.12.6.2 |  |
| HOLD_VERSION | BATTLESHIP | 3439052125 | ALCS-178 St. Ecclesia | 1613.22 | 1.12.6.2 |  |
| HOLD_EK_RUNTIME | CARRIER | 3385888221 | SM U-1211 Gudrun | 1034.38 | 1.15.34.1 |  |
| HOLD_VERSION | ATTACK | 2218505792 | EK_Matriarch_Mk-VII | 888.64 | 0.15.22.1 |  |
| HOLD_VERSION | ATTACK | 3357551865 | EK_Marauder2_Mk-I | 602.25 | 1.8.8.1 |  |
| HOLD_VERSION | GENERAL | 2218505792 | EK_Matriarch_Lance_Mk-V | 319.44 | 0.15.22.1 |  |

## Gates

- MAIN/OPTIONAL requires exact 1.15.34.1 or current 1.15.x-line static metadata and no detected EK/EA military-route conflict.
- REVIEW_VISIBLE_TEXT is not automatic rejection; internal English identifiers are not treated as player-visible English.
- HOLD_VERSION is a compatibility hold, not proof that a ship fails on 1.15.34.1.
- Runtime gameplay, pathfinding and performance acceptance still require an actual Barotrauma client pass.

## Counts

- parsed player candidates: **144**
- default MAIN (including baseline): **9**
- OPTIONAL: **26**
- HOLD: **109**
- EK-route candidates: **7**
