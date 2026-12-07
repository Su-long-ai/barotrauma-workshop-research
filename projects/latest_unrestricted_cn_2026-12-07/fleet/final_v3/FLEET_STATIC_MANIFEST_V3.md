# Static fleet manifest V3

Scope: actual .sub entity evidence for Barotrauma 1.15.34.1. This is a static/cloud gate, not a claim of in-client runtime validation.

## Default EA + T.S.M fleet

| Bucket | Role | Workshop | Submarine | Raw role | MAIN score | Perf | Game | Turrets | Large | Linked craft | Docks | Chinese gate |
|---|---|---:|---|---:|---:|---|---|---:|---:|---:|---:|---|
| MAIN | ATTACK | 3659708320 | LIVYATAN 利维坦鲸级—攻击舰 | 1003.35 | 998.07 | LOW | 1.15.34.1 | 11 | 9 | 0 | 3 | PASS_CN_EVIDENCE |
| MAIN | ATTACK | 3821498755 | 明河丨Lumina | 913.75 | 913.75 | LOW | 1.15.34.1 | 9 | 8 | 0 | 2 | PASS_CN_EVIDENCE |
| MAIN | BATTLESHIP | 3849615256 | 【LY】Yamato 大和号 | 2369.74 | 2280.92 | MODERATE | 1.15.34.1 | 33 | 22 | 1 | 3 | PASS_CN_EVIDENCE |
| MAIN | BATTLESHIP | 3247598120 | 紫魅级 | 2310.06 | 2232.84 | MODERATE | 1.15.33.2 | 34 | 19 | 1 | 3 | PASS_CN_EVIDENCE |
| MAIN_BASELINE | BATTLESHIP | 2852411866 | 【TSM】重型火力支援舰 '关外' | 1310.3 | 1273.1 | MODERATE | 1.15.34.1 | 22 | 4 | 0 | 1 | PASS_CN_EVIDENCE |
| MAIN | CARRIER | 3113876886 | Typhoon-M -Proryv- | 4192.66 | 3514.2 | EXTREME | 1.15.34.1 | 69 | 9 | 8 | 21 | PASS_CN_EVIDENCE |
| MAIN | CARRIER | 3055500324 | DA-Maelstrom (Remade) | 2294.46 | 2234.47 | MODERATE | 1.15.34.1 | 38 | 14 | 1 | 3 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 3113876886 | Typhoon-Is-C -100th- | 1661.25 | 1501.0 | HIGH | 1.15.34.1 | 13 | 7 | 1 | 6 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 3463800949 | BASILOSAURUS 龙王鲸级—运输舰 | 999.92 | 999.92 | LOW | 1.15.34.1 | 6 | 6 | 0 | 2 | PASS_CN_EVIDENCE |

## EK isolated route

EK candidates are separate from the default Enhanced Armaments fleet. Old saved game-version metadata remains HOLD until a client/runtime acceptance pass.

| Bucket | Role | Workshop | Submarine | Score | Game | Dependencies |
|---|---|---:|---|---:|---|---|
| HOLD_VERSION | CARRIER | 3492526661 | AAFS-V2 Emberfall | 4131.62 | 1.12.7.0 |  |
| HOLD_VERSION | BATTLESHIP | 3404628764 | ADAS-117 Dragoon | 2148.0 | 1.12.6.2 |  |
| HOLD_RUNTIME_KNOWN_BUG | BATTLESHIP | 3449626520 | NIDHOGGR 尼德霍格 | 1944.78 | 1.15.34.1 |  |
| HOLD_RUNTIME_KNOWN_BUG | BATTLESHIP | 3449626520 | NIDHOGGR 尼德霍格 idc just op | 1914.03 | 1.15.34.1 |  |
| HOLD_VERSION | BATTLESHIP | 3439052125 | ALCS-178 St. Ecclesia | 1613.22 | 1.12.6.2 |  |
| HOLD_VERSION | CARRIER | 2218505792 | EK_Matriarch_Mk-VII | 1129.88 | 0.15.22.1 |  |
| HOLD_EK_RUNTIME | CARRIER | 3385888221 | SM U-1211 Gudrun | 1054.38 | 1.15.34.1 |  |
| HOLD_VERSION | ATTACK | 3357551865 | EK_Marauder2_Mk-I | 602.25 | 1.8.8.1 |  |
| HOLD_VERSION | GENERAL | 2218505792 | EK_Matriarch_Lance_Mk-V | 319.44 | 0.15.22.1 |  |

## Gates

- MAIN/OPTIONAL requires exact 1.15.34.1 or current 1.15.x-line static metadata and no detected EK/EA military-route conflict.
- NO_CHINESE_EVIDENCE is held from default MAIN until visible-text review; internal English identifiers alone are not treated as player-visible English.
- HOLD_VERSION is a compatibility hold, not proof that a ship fails on 1.15.34.1.
- External Workshop dependency and recent runtime-bug evidence can force a stricter HOLD than the embedded filelist alone.
- PerformanceLoadProxy is a static complexity proxy, not measured FPS. It only applies a moderate MAIN-selection penalty; strong ships are retained as OPTIONAL/HOLD rather than discarded.
- Runtime gameplay, pathfinding and performance acceptance still require an actual Barotrauma client pass.

## Counts

- parsed player candidates: **145**
- default MAIN (including baseline): **9**
- OPTIONAL: **19**
- HOLD: **117**
- EK-route candidates: **9**
