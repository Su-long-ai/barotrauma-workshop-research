# Load order V3 — file-level validated neutral Chinese smoke

Target: Barotrauma 1.15.34.1 + Home & Harbor DLC.

This order is written **top -> bottom as shown in the Barotrauma enabled-mod list**.

Current Barotrauma source confirms:
- regular packages load from the bottom upward;
- items visually higher in the list load later and have higher priority;
- Dependency order="Below" means the dependency belongs lower in the list and loads first.

## V3 order

| # | Type | ID / local name | Package | State |
|---:|---|---|---|---|
| 1 | Local | QYZ Barotraumatic CN Delta 1.0.282 | current missing-text delta | ENABLE |
| 2 | Workshop | 3073925793 | Barotraumatic汉化 | ENABLE |
| 3 | Local | QYZ EA CN Delta 1.45 | current missing-text delta | ENABLE |
| 4 | Workshop | 3736991687 | Enhanced Armaments完全汉化 | ENABLE |
| 5 | Workshop | 3848036735 | Rebound Guard / Performance & Anti-Rubberband | TEST |
| 6 | Workshop | 3621263586 | Shadow Culling | ENABLE |
| 7 | Workshop | 3623124595 | Enhanced Loading | TEST |
| 8 | Workshop | 2811300302 | BetterFabricatorUI | ENABLE |
| 9 | Workshop | 3783463427 | 显示物品属性-可显示详细信息 | TEST |
| 10 | Workshop | 3702794488 | Improved Quick Interactions | TEST |
| 11 | Workshop | 2518816103 | Barotraumatic | ENABLE |
| 12 | Workshop | 3218219821 | Artifacts and Ruins Enhanced | ENABLE |
| 13 | Workshop | 2772926011 | Movable and Sellable Wrecks | ENABLE |
| 14 | Workshop | 2389600483 | Beacons Extended | TEST_TOGETHER |
| 15 | Workshop | 2544952900 | ADV Beacon Stations | TEST_TOGETHER |
| 16 | Workshop | 2764968387 | Enhanced Armaments | ENABLE |
| 17 | Workshop | 2852411866 | T.S.M MISSIONS - 问君此去几时还 | ENABLE |
| 18 | Workshop | 2559634234 | LuaCsForBarotrauma | ENABLE_DEPENDENCY |

## Why V3 differs from V2

### Dependency direction fixed from game source
Actual filelists:
- Rebound Guard -> LuaCs, order=Below.
- T.S.M -> LuaCs, order=Below.

Barotrauma source defines Below as lower priority/lower visual position, loaded before the dependent package. LuaCs is therefore placed below T.S.M/Rebound in V3.

### Chinese coverage is now file-level, not description-level
Enhanced Armaments 1.45:
- English root keys: 1369.
- selected upstream CN patch covers 1344.
- QYZ delta adds the exact 25 missing current keys.
- combined all-key coverage: **100%**.

Barotraumatic 1.0.282:
- English root keys: 425.
- 422 have non-empty visible text.
- selected upstream CN patch covers 382 current root keys.
- QYZ delta adds the exact 40 missing non-empty keys.
- combined visible-text coverage: **100%**.
- the remaining 3 uncovered root keys contain empty English strings and are intentionally omitted.

### Static conflict audit
All 16 Workshop items were anonymously downloaded from Steam and inspected at file level.
After filtering references by actual filelist content type, the only active cross-package definition collision is:
- BTdistressbeacon — Barotraumatic root vs Barotraumatic Chinese patch.
This is the expected patch/root Override, not an unrelated-mod conflict.

The earlier EA/TSM outpostnpcs1 suspicion was a false positive:
- T.S.M actively registers npc/OutpostNpcsOver.xml as NPCSets.
- the similarly named EA XML is not registered as active NPCSet content in the current EA filelist.

## Local support installation

Copy these repository directories into the game's LocalMods directory before importing V3:
- local_support/QYZ_BT_CN_Delta_1.0.282 -> LocalMods/QYZ Barotraumatic CN Delta 1.0.282
- local_support/QYZ_EA_CN_Delta_1.45 -> LocalMods/QYZ EA CN Delta 1.45

Use the package names from each filelist.xml exactly; ModLists local entries resolve by package name.

## Boundary

V3 is statically/file-level validated, not yet runtime-certified. The next remaining gate is actual Windows launch/campaign smoke testing.
