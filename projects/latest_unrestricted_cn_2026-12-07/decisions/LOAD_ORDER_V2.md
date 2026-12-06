# Load order V2 — neutral latest-version Chinese smoke

Target game: Barotrauma 1.15.34.1. Home & Harbor is a separate DLC/content package requirement and is **not** represented as a fake Local mod entry in this ModLists file.

Top -> bottom:

| # | ID | Mod | State |
|---:|---:|---|---|
| 1 | 3073925793 | Barotraumatic汉化 | ENABLE |
| 2 | 3736991687 | Enhanced Armaments完全汉化 | PROVISIONAL |
| 3 | 2559634234 | LuaCsForBarotrauma | ENABLE |
| 4 | 3848036735 | Rebound Guard / Performance & Anti-Rubberband | TEST |
| 5 | 3621263586 | Shadow Culling | ENABLE |
| 6 | 3623124595 | Enhanced Loading | TEST |
| 7 | 2811300302 | BetterFabricatorUI | ENABLE |
| 8 | 3783463427 | 显示物品属性-可显示详细信息 | TEST |
| 9 | 3702794488 | Improved Quick Interactions | TEST |
| 10 | 2518816103 | Barotraumatic | ENABLE |
| 11 | 3218219821 | Artifacts and Ruins Enhanced | ENABLE |
| 12 | 2772926011 | Movable and Sellable Wrecks | ENABLE |
| 13 | 2389600483 | Beacons Extended | TEST_TOGETHER |
| 14 | 2544952900 | ADV Beacon Stations | TEST_TOGETHER |
| 15 | 2764968387 | Enhanced Armaments | ENABLE |
| 16 | 2852411866 | T.S.M MISSIONS - 问君此去几时还 | ENABLE |

Changes from V1:
- removed 2965506707 from default because its whole-game Chinese override has not been updated since 2025-06-05;
- Home & Harbor removed from XML as a fake Local entry; ownership/activation is a separate DLC prerequisite;
- otherwise preserve the deliberately small integrated spine for smoke testing.

Important: Barotrauma 1.15 can now let mods declare dependencies and relative load order in filelist, so the final release order should accept automatic reordering where current mods provide it instead of fighting the game's dependency system.
