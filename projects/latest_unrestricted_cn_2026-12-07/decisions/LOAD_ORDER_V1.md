# Load order V1 — provisional integrated smoke configuration

Direction below is top -> bottom in the Barotrauma mod list.

This is a test order, not yet a release order. It uses explicit author rules where known and otherwise groups low-level/client/QOL content before gameplay overrides.

| Order | ID | Mod | Enabled in smoke | Reason / rule |
|---:|---:|---|---|---|
| 0 | — | Vanilla | yes | Base |
| 1 | — | Home & Harbor Expansion | yes if owned | Target latest DLC baseline |
| 2 | 2965506707 | 中文优化-[Optimized for Simplified Chinese] | test | Base Chinese cleanup |
| 3 | 3073925793 | Barotraumatic汉化 | yes | Patch author says put it above Barotraumatic |
| 4 | 3736991687 | Enhanced Armaments完全汉化 | provisional | Best current standalone EA CN candidate found; text-delta check still required |
| 5 | 2559634234 | LuaCsForBarotrauma | yes | Plugin/framework foundation |
| 6 | 3848036735 | Rebound Guard | test | Conservative current performance/anti-rubberband candidate |
| 7 | 3621263586 | Shadow Culling | yes | Client rendering optimization |
| 8 | 3623124595 | Enhanced Loading | test | Client loading optimization |
| 9 | 2811300302 | BetterFabricatorUI | yes | QOL |
| 10 | 3783463427 | 显示物品属性-可显示详细信息 | test | Chinese-first item information QOL |
| 11 | 3702794488 | Improved Quick Interactions | test | Current interaction QOL |
| 12 | 2518816103 | Barotraumatic | yes | Author says generally safe near top; later spawn/EventManager overrides must go below it |
| 13 | 3218219821 | Artifacts and Ruins Enhanced | yes | Explicit ruin load-order constraints satisfied in base stack |
| 14 | 2772926011 | Movable and Sellable Wrecks | yes | Wreck gameplay |
| 15 | 2389600483 | Beacons Extended | test | Additive beacon pack |
| 16 | 2544952900 | ADV Beacon Stations | test | Additive beacon pack; test coexistence |
| 17 | 2764968387 | Enhanced Armaments | yes | Default weapon route A |
| 18 | 2852411866 | T.S.M MISSIONS - 问君此去几时还 | yes | T.S.M says place below other map-modifying mods; keep late in base world stack |

## Deliberately disabled in this first smoke

- BetterHealthUI (Rework) + CN patch
- Baroverhaul + CN
- Neurotrauma CS + extensions/CN
- Advanced AI
- Real Sonar Community Update / Tactical Sonar
- Barotrauma 3D
- Soundproof Walls 2.0
- EK / Combat Overhaul alternate weapon routes
- DynamicEuropa
- theme/crossover packs
- custom submarine packs
- aggressive/behavior-changing performance options

## Known uncertainty

- 3736991687 is selected provisionally as the EA standalone Chinese binding because it is substantially newer than the broken 2024 patch and advertises complete translation / intent to track upstream. EA has updated after it, so newly added strings must be checked in-game.
- Both beacon packs are intentionally enabled for the first test; this is a test of complementarity, not an assumption of perfect coexistence.
- T.S.M and Barotraumatic are both large event/content mods. Their authors provide broad compatibility guidance, but the exact 1.15.34.1 + DLC integrated stack still needs runtime validation.
