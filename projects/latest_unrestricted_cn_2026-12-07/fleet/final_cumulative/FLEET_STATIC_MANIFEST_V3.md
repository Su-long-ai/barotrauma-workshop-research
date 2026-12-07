# Static fleet manifest V3

Scope: actual .sub entity evidence for Barotrauma 1.15.34.1. This is a static/cloud gate, not a claim of in-client runtime validation.

## Default EA + T.S.M fleet

| Bucket | Role | Workshop | Submarine | Raw role | MAIN score | Perf | Game | Turrets | Large | Craft | Payload | Docks | Chinese gate |
|---|---|---:|---|---:|---:|---|---|---:|---:|---:|---:|---:|---|
| MAIN | ATTACK | 3850486179 | Mirage-class 02 Herbert May | 1469.76 | 1377.0 | MODERATE | 1.15.34.1 | 18 | 14 | 1 | 0 | 4 | PASS_CN_EVIDENCE |
| MAIN | ATTACK | 3724580862 | 双鱼座~Pisces | 1297.39 | 1286.75 | LOW | 1.15.34.1 | 15 | 10 | 1 | 0 | 3 | PASS_CN_EVIDENCE |
| MAIN | BATTLESHIP | 3844743799 | 红晨T级超重型潜艇 | 5065.42 | 5008.29 | MODERATE | 1.15.34.1 | 67 | 64 | 0 | 0 | 2 | PASS_CN_EVIDENCE |
| MAIN | BATTLESHIP | 3113876886 | Typhoon-L -Storozhevoy- | 3322.36 | 2735.48 | EXTREME | 1.15.34.1 | 68 | 9 | 1 | 6 | 19 | PASS_CN_EVIDENCE |
| MAIN_BASELINE | BATTLESHIP | 2852411866 | 【TSM】重型火力支援舰 '关外' | 1310.3 | 1273.1 | MODERATE | 1.15.34.1 | 22 | 4 | 0 | 0 | 1 | PASS_CN_EVIDENCE |
| MAIN | CARRIER | 3774257277 | Remora Plus | 3974.43 | 3137.5 | EXTREME | 1.15.34.1 | 59 | 30 | 4 | 1 | 16 | PASS_CN_EVIDENCE |
| MAIN | CARRIER | 3263259861 | SAO-Dry pot 干锅号 Submarine | 3060.61 | 2663.7 | EXTREME | 1.15.34.1 | 43 | 21 | 4 | 0 | 18 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 2947218169 | The Patchwork Minelayer [FPS+] | 1890.22 | 1716.58 | HIGH | 1.15.33.2 | 19 | 10 | 1 | 3 | 11 | PASS_CN_EVIDENCE |
| MAIN | SUPPORT | 3113876886 | Typhoon-Is-C -100th- | 1661.25 | 1501.0 | HIGH | 1.15.34.1 | 13 | 7 | 1 | 0 | 6 | PASS_CN_EVIDENCE |

## EK isolated route

EK candidates are separate from the default Enhanced Armaments fleet. Old saved game-version metadata remains HOLD until a client/runtime acceptance pass.

| Bucket | Role | Workshop | Submarine | Score | Game | Dependencies |
|---|---|---:|---|---:|---|---|
| HOLD_VERSION | CARRIER | 3492526661 | AAFS-V2 Emberfall | 4131.62 | 1.12.7.0 |  |
| HOLD_VERSION | BATTLESHIP | 3837754889 | Blank Shipyard - Count Dracula | 2912.0 | 1.13.5.0 |  |
| HOLD_VERSION | CARRIER | 3349537749 | EK WPR-06 WHISPER - VERTICAL | 2810.2 | 1.9.7.0 |  |
| HOLD_VERSION | BATTLESHIP | 3530171870 | ADAS-117 Dragoon CN | 2367.0 | 1.9.8.0 |  |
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

## Gates

- MAIN is restricted to BATTLESHIP / CARRIER / ATTACK / SUPPORT. GENERAL remains optional evidence, and tiny assembly-like .sub payloads are held out of the super-fleet ranking.
- MAIN/OPTIONAL requires exact 1.15.34.1 or current 1.15.x-line static metadata and no detected EK/EA military-route conflict.
- Only explicit player-visible English evidence can trigger HOLD_LOCALIZATION_REVIEW. Legacy rows without visible-text evidence remain OPTIONAL/REVIEW rather than being rejected, but cannot take a MAIN slot until reviewed; internal identifiers do not count as player-visible English.
- HOLD_VERSION is a compatibility hold, not proof that a ship fails on 1.15.34.1.
- External Workshop dependency and recent runtime-bug evidence can force a stricter HOLD than the embedded filelist alone. Steam PublishedFileDetails required-item evidence is merged when available; detected EK vs Enhanced Armaments disagreement becomes MILITARY_CONFLICT.
- LinkedSubmarine is split into craft vs obvious payload (ICBM/missile/torpedo/container/signal/decoy/mine). Automatic CARRIER classification requires an explicit carrier/mothership name or at least 3 linked craft; 1-2 auxiliary craft do not turn a battleship/attack ship into a carrier. Performance load still counts every linked entity.
- PerformanceLoadProxy is a static complexity proxy, not measured FPS. It only applies a moderate MAIN-selection penalty; strong ships are retained as OPTIONAL/HOLD rather than discarded.
- Runtime gameplay, pathfinding and performance acceptance still require an actual Barotrauma client pass.

## Counts

- parsed player candidates: **666**
- default MAIN (including baseline): **9**
- OPTIONAL: **129**
- HOLD: **528**
- EK-route candidates: **52**
