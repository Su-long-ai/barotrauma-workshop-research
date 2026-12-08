# Fleet successor gain analysis V1

Scope: compare current accepted 8-ship incumbents against the current exact-version successor candidates before any promotion. Runtime compatibility is a separate gate.

## Battleship: Red Morning T versus current pair

| Metric | CRUX 欧若拉 MK-X | D-15 歼星舰 | 红晨 T | Red Morning implication |
|---|---:|---:|---:|---|
| MainSelectionScore | 2988.02 | 2960.82 | 5008.29 | +2020 to +2047 static gain |
| PerformanceRisk | HIGH | HIGH | MODERATE | lower estimated runtime load |
| PerformanceLoadProxy | 5528.25 | 4676.55 | 2952.15 | substantially lighter proxy |
| Items | 3009 | 2562 | 1468 | much smaller entity load |
| Structures | 1185 | 1059 | 307 | much smaller structural load |
| Logic items | 534 | 384 | 270 | simpler logic surface |
| Turrets | 48 | 42 | 67 | strongest raw turret count |
| Large turrets | 29 | 32 | 64 | roughly doubles heavy-gun count |
| Crew | 5–10 | 5–12 | 10–20 | meaningful crew-cost regression |
| MobilityIndex | 140.197 | **1774.664** | 54.939 | D-15 has a unique mobility advantage |
| Support items | 103 | **175** | 44 | D-15 has a unique support advantage |
| Storage items | 110 | **214** | 54 | D-15 has a unique logistics advantage |

Decision implication: Red Morning T is not merely a higher-score duplicate; it is a lower-load, extremely gun-heavy battleship with weaker mobility/logistics and higher crew demand. If full-V4 compatibility passes, the globally diverse pair is more likely **Red Morning T + D-15** than Red Morning T + CRUX. Therefore the current D-15-replacement matrix is a compatibility proof, not the final replacement choice; a CRUX-replacement exact 8-ship gate remains required before promotion.

## Attack: Taurus / Leo versus 潜龙

| Metric | 潜龙级-镇海 | 狮子座 Leo | 金牛座 Taurus |
|---|---:|---:|---:|
| MainSelectionScore | 1317.69 | 1594.72 | **1679.36** |
| PerformanceRisk | MODERATE | LOW | LOW |
| PerformanceLoadProxy | 3888.10 | 1452.00 | **1010.60** |
| Items | 2091 | 953 | **613** |
| Structures | 398 | 140 | **108** |
| Logic items | 394 | 92 | **63** |
| Turrets | 17 | 20 | 20 |
| Large turrets | 10 | 13 | **19** |
| Crew | 6–15 | 10–12 | **4–6** |
| MobilityIndex | **136.325** | 27.197 | 19.645 |
| Visible-English deployment fix | none | none | one deterministic phrase replacement |

Decision implication: both successors trade mobility for far lower entity/logic load and higher weapon density. Taurus has the stronger static score, lower load, heavier gun mix and smaller crew requirement; its only extra complexity is one deterministic visible-text replacement already proven to zero literal-English in isolated runtime. If both full-V4 substitutions pass, Taurus is the default attack successor; Leo remains the simpler no-translation fallback.

## Selected combined-target net delta

Final combined target if runtime passes: replace `潜龙级-镇海` with `金牛座~Taurus`, and replace `CRUX 欧若拉 MK-X` with `红晨 T`; keep Bastion and D-15.

Static deltas across the two replaced slots:
- MainSelectionScore: **+2381.94** total.
- PerformanceLoadProxy: **-5453.60** total.
- ItemCount: **-3019**.
- StructureCount: **-1168**.
- LogicItemCount: **-595**.
- TurretCount: **+22**.
- LargeTurretCount: **+44**.
- The main regression is mobility in the two replaced slots and Red Morning's higher crew demand. This is why D-15 is deliberately retained: its extreme MobilityIndex and stronger logistics/support surface preserve fleet-level capability diversity.

This is a global-fleet optimization, not a scalar-score optimization: lower runtime load and much higher heavy firepower are accepted only if the combined full-V4 eight-vessel runtime gate passes, while the retained D-15 covers the largest mobility/logistics regression.

## Promotion discipline

1. Individual isolated runtime PASS does not promote.
2. Individual full-V4 8/8 substitution PASS establishes coexistence with the active composition.
3. If multiple role successors pass individually, they must pass one combined full-V4 8/8 gate.
4. Battleship promotion also requires the CRUX-replacement variant so the final choice preserves global capability diversity rather than simply replacing the lowest static score.
5. Existing accepted ships remain recoverable alternatives; passing successors are not grounds to delete prior accepted evidence.
