# QYZ I / II / III 三舰统一设计验收包 R1

状态：**DESIGN_IN_PROGRESS / NO_NEW_RUNTIME_TESTS**

本文件用于最终 owner 验收前汇总三舰当前设计。历史 QYZ-I runtime PASS 属于旧版，不代表当前设计已测试。

## 家族总原则

三艘都必须同时满足：
- 强囤货；
- 强生存；
- 单人 + AI 友好；
- 明显强于官方同 Tier；
- 0 Workshop 硬依赖；
- 不使用无限电、无敌墙、无限弹药等作弊机制；
- 性能优先于花哨自动化。

## 一览

| 项目 | 乾元 I | 乾元 II | 乾元 III |
|---|---:|---:|---:|
| Tier | 1 | 2 | 3 |
| Crew | 2–5 | 4–8 | 6–12 |
| Cargo | **120 crates** | **192 crates** | **288 crates** |
| Fixed storage | **>=650** | **>=1050** | **>=1600** |
| Cargo zones | 2 | 3 | 4 |
| Ballast/flood zones | 3 | 4–5 | 6+ |
| Oxygen sources | 2 | 2 independent | 3 |
| Batteries | 4 | 6 | 8 |
| Damage-control stations | 2 | 3 | 4 |
| Backup navigation | yes | yes | Secondary CIC |
| EVA exits | 2 | >=2 | >=2 |
| Suits | >=8 | >=12 | >=16 |
| Weapon stations | 6 | 7–10 | 10–12 |
| Auxiliary craft | no | reserved only | max 1 |
| Logic budget | <=140 | <=260 | <=350 |

## 乾元 I

角色：**小编制高生存囤货攻击远征舰**

核心：
- 120 crates split 60 + 60
- 双氧、双 LIFE、4 battery
- 3 ballast
- 主/备 nav
- 舰艏 sacrificial buffer
- central Citadel
- 所有主要干舱局部 sump
- 2 damage-control stations

设计目标：T1 就足够舒服地长期用，不靠“早期船故意难用”制造升级动力。

## 乾元 II

角色：**大型远征巡洋舰**

核心：
- 72 + 60 + 60 cargo zones
- 192 crates
- >=1050 fixed storage
- 三层主体
- 双独立氧源
- 6 batteries / 3 physical zones
- LIFE-A / LIFE-B / emergency bus
- 主舰桥 + emergency control
- 3 damage-control stations
- 两条独立垂直交通路径
- 7–10 weapon stations

设计目标：可以连续跑多站，遇到前半舰失守、主舰桥损坏或一台氧气机失效时仍能维持基本控制。

## 乾元 III

角色：**最终通关移动基地 / 深海旗舰**

核心：
- 4 × 72 crates = 288
- >=1600 fixed storage
- 4 cargo zones
- 3 oxygen sources
- 8 batteries / >=4 physical compartments
- >=4 power domains
- main bridge + main CIC + secondary CIC
- >=6 ballast/flood zones
- 4 damage-control stations
- 10–12 weapon stations
- max 1 auxiliary craft
- <=1900 items / <=350 logic

设计目标：多个故障同时发生仍有返航能力，而不是只对单点故障做备份。

## 关键成长逻辑

升级不是：
- 更多炮；
- 更厚墙；
- 更长船。

升级是：
1. Cargo zone 数量增加；
2. 固定库存增加；
3. 电网从双 LIFE 发展到多区配电；
4. 氧气从主+备发展到三源；
5. Damage-control 从 2 -> 3 -> 4；
6. 人员路径和控制点增加冗余；
7. 情报/状态感知逐级增强；
8. 仍保持同一套操作习惯。

## 当前还在设计的部分

在 owner 最终验收前，仍需补齐：
- 三舰更精确的逻辑舱室坐标/尺寸；
- Cargo ULD 的具体排列与通道宽度；
- DLC 武器与推进器的精确位置；
- 每个 Battery/Oxygen/Junction 的物理舱位；
- T2/T3 炮位弧区；
- T3 附属艇接口是否保留；
- 三舰统一中文标识/报警规范。

这些完成后才进入“设计完成、请 owner 验收”状态。
