# Static fleet manifest V3

Scope: actual .sub entity evidence for Barotrauma 1.15.34.1. This is a static/cloud gate, not a claim of in-client runtime validation.

## Default EA + T.S.M fleet

| Bucket | Role | Workshop | Submarine | Raw role | MAIN score | Perf | Game | Turrets | Large | Linked craft | Docks | Chinese gate |
|---|---|---:|---|---:|---:|---|---|---:|---:|---:|---:|---|
| MAIN | ATTACK | 2888671244 | Humpback Großreinigung | 1200.11 | 1054.15 | HIGH | 1.15.33.2 | 17 | 5 |  | 8 | PASS_CN_EVIDENCE |
| MAIN | ATTACK | 3850064789 | 君王不朽号 | 1143.63 | 1056.7 | MODERATE | 1.15.34.1 | 14 | 7 | 1 | 3 | PASS_CN_EVIDENCE |
| MAIN | BATTLESHIP | 3113876886 | Typhoon-L -Storozhevoy- | 3322.36 | 2861.48 | EXTREME | 1.15.34.1 | 68 | 9 |  | 19 | PASS_CN_EVIDENCE |
| MAIN | BATTLESHIP | 3849615256 | 【LY】Yamato 大和号 | 2369.74 | 2289.92 | MODERATE | 1.15.34.1 | 33 | 22 |  | 3 | PASS_CN_EVIDENCE |
| MAIN_BASELINE | BATTLESHIP | 2852411866 | 【TSM】重型火力支援舰 '关外' | 1310.3 | 1273.1 | MODERATE | 1.15.34.1 | 22 | 4 |  | 1 | PASS_CN_EVIDENCE |
| MAIN | CARRIER | 3055500324 | DA-Maelstrom (Remade) | 2184.46 | 2133.47 | MODERATE | 1.15.34.1 | 38 | 14 |  | 3 | PASS_CN_EVIDENCE |
| MAIN | CARRIER | 2975238970 | 逐灵号攻击型巡洋潜艇 | 2156.43 | 2054.49 | MODERATE | 1.15.33.2 | 37 | 5 | 2 | 10 | PASS_CN_EVIDENCE |
| MAIN | GENERAL | 3271058407 | 最优功耗温控比例反应堆(支持单棒、增益补偿)(配电箱) | 173.33 | 173.33 | LOW | 1.15.34.1 | 0 | 0 | 0 | 0 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 3113876886 | Typhoon-Is-C -100th- | 1661.25 | 1510.0 | HIGH | 1.15.34.1 | 13 | 7 |  | 6 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 3678905054 | 迅猛龙号 | 1137.17 | 1126.6 | LOW | 1.15.34.1 | 7 | 7 | 0 | 1 | PASS_CN_EVIDENCE |

## EK isolated route

EK candidates are separate from the default Enhanced Armaments fleet. Old saved game-version metadata remains HOLD until a client/runtime acceptance pass.

| Bucket | Role | Workshop | Submarine | Score | Game | Dependencies |
|---|---|---:|---|---:|---|---|
| HOLD_VERSION | CARRIER | 3492526661 | AAFS-V2 Emberfall | 3801.62 | 1.12.7.0 |  |
| HOLD_VERSION | CARRIER | 3349537749 | EK WPR-06 WHISPER - VERTICAL | 2810.2 | 1.9.7.0 |  |
| HOLD_VERSION | CARRIER | 3349537749 | EK WPR-06 WHISPER - CLUSTER | 2292.77 | 1.9.7.0 |  |
| HOLD_VERSION | CARRIER | 3349537749 | EK WPR-06 WHISPER - FRAG | 2288.75 | 1.9.7.0 |  |
| HOLD_VERSION | BATTLESHIP | 3404628764 | ADAS-117 Dragoon | 2148.0 | 1.12.6.2 |  |
| HOLD_RUNTIME_KNOWN_BUG | BATTLESHIP | 3449626520 | NIDHOGGR 尼德霍格 | 1944.78 | 1.15.34.1 |  |
| HOLD_RUNTIME_KNOWN_BUG | BATTLESHIP | 3449626520 | NIDHOGGR 尼德霍格 idc just op | 1914.03 | 1.15.34.1 |  |
| HOLD_VERSION | BATTLESHIP | 2660830537 | EKM_Stiletto_Mk-V | 1830.52 | 0.16.6.0 |  |
| HOLD_VERSION | CARRIER | 3349537749 | EK WPR-06 WHISPER - FIRE | 1808.67 | 1.9.7.0 |  |
| HOLD_VERSION | SUPPORT | 3449300947 | KF700 HULK - Heavy Transport | 1702.99 | 1.7.7.0 |  |
| HOLD_VERSION | CARRIER | 3349537749 | EK WPR-13 WHISPER Mk. 2 | 1685.07 | 1.9.7.0 |  |
| HOLD_VERSION | BATTLESHIP | 3439052125 | ALCS-178 St. Ecclesia | 1613.22 | 1.12.6.2 |  |
| HOLD_VERSION | CARRIER | 3349537749 | EK WPR-06 WHISPER | 1606.05 | 1.9.7.0 |  |
| HOLD_VERSION | CARRIER | 3341794412 | EK_Cavuan_Mk-II | 1125.43 | 1.8.8.1 |  |
| HOLD_VERSION | SUPPORT | 3330607661 | EK_Daima_Mk-II | 1109.87 | 1.8.8.1 |  |

## Gates

- MAIN/OPTIONAL requires exact 1.15.34.1 or current 1.15.x-line static metadata and no detected EK/EA military-route conflict.
- Only explicit player-visible English evidence can trigger HOLD_LOCALIZATION_REVIEW. Legacy rows without visible-text evidence remain OPTIONAL/REVIEW rather than being rejected, but cannot take a MAIN slot until reviewed; internal identifiers do not count as player-visible English.
- HOLD_VERSION is a compatibility hold, not proof that a ship fails on 1.15.34.1.
- External Workshop dependency and recent runtime-bug evidence can force a stricter HOLD than the embedded filelist alone.
- PerformanceLoadProxy is a static complexity proxy, not measured FPS. It only applies a moderate MAIN-selection penalty; strong ships are retained as OPTIONAL/HOLD rather than discarded.
- Runtime gameplay, pathfinding and performance acceptance still require an actual Barotrauma client pass.

## Counts

- parsed player candidates: **412**
- default MAIN (including baseline): **10**
- OPTIONAL: **80**
- HOLD: **322**
- EK-route candidates: **42**
