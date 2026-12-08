# Fleet entity audit V1

- Workshop roots requested: **1**
- Roots downloaded with directories: **1**
- .sub files parsed: **18**
- player-candidate .sub files: **12**
- failures / missing evidence records: **0**
- target game version: **1.15.34.1**

## Guanwai baseline

- **Not resolved in this batch.** T.S.M download/parse evidence must be inspected before using any substitute baseline.

## Highest-scoring player candidates

| Rec | Role | Workshop | Submarine | Score | vs 关外 | Turrets | Large | Docks | Logic | Game | Version | Env | 中文 |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---|---|---|---|
| MAIN | BATTLESHIP | 3724580862 | 金牛座~Taurus | 1410.8 |  | 20 | 19 | 1 | 63 | 1.15.34.1 | EXACT | GENERIC | VISIBLE_ENGLISH_REVIEW |
| MAIN | BATTLESHIP | 3724580862 | 狮子座~Leo | 1343.47 |  | 20 | 13 | 1 | 92 | 1.15.34.1 | EXACT | GENERIC | CHINESE_VISIBLE_OR_PACKAGE |
| MAIN | CARRIER | 3724580862 | 双鱼座~Pisces | 1091.26 |  | 15 | 10 | 3 | 154 | 1.15.34.1 | EXACT | GENERIC | VISIBLE_ENGLISH_REVIEW |
| MAIN | CARRIER | 3724580862 | 天蝎座~Scorpio | 1089.36 |  | 15 | 9 | 7 | 128 | 1.15.34.1 | EXACT | GENERIC | CHINESE_VISIBLE_OR_PACKAGE |
| OPTIONAL | CARRIER | 3724580862 | 双子座~Gemini | 866.33 |  | 11 | 6 | 5 | 277 | 1.15.34.1 | EXACT | GENERIC | VISIBLE_ENGLISH_REVIEW |
| OPTIONAL | CARRIER | 3724580862 | 摩羯座~Capricornus | 773.49 |  | 9 | 7 | 2 | 86 | 1.15.34.1 | EXACT | GENERIC | CHINESE_VISIBLE_OR_PACKAGE |
| OPTIONAL | CARRIER | 3724580862 | 水瓶座~Aquarius | 662.44 |  | 7 | 5 | 2 | 125 | 1.15.34.1 | EXACT | GENERIC | CHINESE_VISIBLE_OR_PACKAGE |
| OPTIONAL | BATTLESHIP | 3724580862 | 天秤座~Libra | 634.7 |  | 7 | 4 | 1 | 59 | 1.15.34.1 | EXACT | GENERIC | CHINESE_VISIBLE_OR_PACKAGE |
| OPTIONAL | BATTLESHIP | 3724580862 | 射手座~Sagittarius | 598.05 |  | 7 | 4 | 1 | 53 | 1.15.34.1 | EXACT | GENERIC | CHINESE_VISIBLE_OR_PACKAGE |
| MAIN | ATTACK | 3724580862 | 处女座~virgo | 433.04 |  | 5 | 0 | 1 | 46 | 1.15.34.1 | EXACT | GENERIC | VISIBLE_ENGLISH_REVIEW |
| OPTIONAL | CARRIER | 3724580862 | 白羊座~Aries | 417.14 |  | 4 | 0 | 2 | 130 | 1.15.34.1 | EXACT | GENERIC | CHINESE_VISIBLE_OR_PACKAGE |
| MAIN | ATTACK | 3724580862 | 巨蟹座~Cancer | 413.51 |  | 4 | 1 | 1 | 39 | 1.15.34.1 | EXACT | GENERIC | CHINESE_VISIBLE_OR_PACKAGE |

## Interpretation rules

- MAIN is a first-pass entity-backed fleet slot, not a final gameplay acceptance.
- OPTIONAL is entity-valid but currently redundant or lower-scoring within its role.
- HOLD_VERSION / HOLD_DEPENDENCY_REVIEW / HOLD_MILITARY_CONFLICT require explicit compatibility work before activation.
- GameVersion 1.15.33.x is treated as the current 1.15 line for static audit; exact 1.15.34.1 remains separately marked.
- Speed is represented by engine-force and a size-normalized mobility index; no fake km/h is inferred without runtime physics.
- Military compatibility is conservative: external ModDir references are held for dependency review; sub-only packages are low override risk.

Successor work: expand the download batch from the full roster, inspect top role winners, and build a stable battleship/carrier/attack/support fleet profile.
