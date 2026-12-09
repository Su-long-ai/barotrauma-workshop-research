# QYZ 四舰物理设计验收总览 R1

状态：**PHYSICAL_LAYOUT_LOCKED / MOST_DLC_FOOTPRINTS_RESOLVED / NO_RUNTIME_TESTS**

本文件是四舰测试前 owner review 的物理设计汇总。当前所有尺寸都是实际 Barotrauma display/world units 换算后的米制，不再是抽象逻辑格子。

## 1. 四舰尺寸

| 舰型 | Tier | 物理尺寸 | Cargo | Fixed storage | 主要定位 |
|---|---:|---:|---:|---:|---|
| QYZ-I 乾元 I | 1 | **46.08 × 15.36 m** | 120 crates | >=650 | 小编制高生存囤货攻击舰 |
| QYZ-II 乾元 II | 2 | **58.88 × 20.48 m** | 192 crates | >=1050 | 大型远征巡洋舰 |
| QYZ-III 乾元 III | 3 | **69.12 × 25.60 m** | 288 crates | >=1600 | 正常成长线终局旗舰 |
| QYZ-OMEGA 乾元·极 | 3 | **112.64 × 25.60 m** | 480 crates | 2556 planned | 非作弊能力拉满超旗舰 |

QYZ-OMEGA 长度超过 80 m，因此会命中游戏的 TooLargeForEndGame warning；这不是保存/加载硬限制。Owner 通过后必须单独跑 Endgame Fit Gate。

## 2. 物理蓝图

- QYZ-I: `blueprints/review/QYZ-I-PHYSICAL-R1.json`
- QYZ-II: `blueprints/review/QYZ-II-PHYSICAL-R1.json`
- QYZ-III: `blueprints/review/QYZ-III-PHYSICAL-R1.json`
- QYZ-OMEGA: `blueprints/review/QYZ-OMEGA-PHYSICAL-R2.json`

四份蓝图均记录：
- absolute dimensions
- world-space room rects
- vertical route strips
- hardpoint coordinates
- docking coordinates
- cargo capacity
- runtime-test lock

## 3. 舰体成长不是等比放大

### QYZ-I
- 2 个 cargo zones
- 2 条竖向路径
- 3 ballast zones
- 6 weapon hardpoints
- 上部主 dock + 下部 EVA
- 货区有下层绕行，避免 120 crates 堵住主路径

### QYZ-II
- 3 cargo zones
- 2 条竖向路径
- 5 ballast zones
- 8 weapon hardpoints
- 三层主功能 + 底部压载/双发动机
- 主/备控制点分离

### QYZ-III
- 4 cargo zones
- 3 条竖向路线，其中至少 2 条贯穿主功能层
- 6 ballast zones
- 12 weapon hardpoints
- 四层旗舰结构
- rescue/repair craft interface
- 双主纵向 corridor

### QYZ-OMEGA
- 5 cargo zones
- 3 条独立竖向路线
- 2 条完整主纵向 corridor + 2 条次级路线
- 8 ballast zones
- 16 weapon hardpoints
- 4 dock/EVA/aux interfaces
- conventional + singularity reactor split
- dual engine + emergency plasma maneuvering
- 81 physical rooms/corridors/service zones

## 4. 实际仓储

QYZ-OMEGA 已把 fixed storage 从抽象“2500 格”改成真实当前官方容器组合：

- steelcabinet: 40 slots
- medcabinet: 40 slots
- mediumsteelcabinet: 23 slots

规划：
- Fabrication/materials: 720
- Engineering/fuel: 440
- Medical: 400
- Weapon support: 400
- Crew/general: 240
- DC caches: 276
- Secure/rare: 80

合计：**2556 slots**

Cargo 继续使用 Home & Harbor `unitloaddevice` 的 12-crate 容量规划：
- I: 10 ULD = 120
- II: 16 ULD = 192
- III: 24 ULD = 288
- OMEGA: 40 ULD = 480

## 5. AI / routing

物理布局要求：
- 竖井条带不得被柜子、ULD、炮台控制台占用
- cargo hull 不得成为 T2/T3 唯一上下路线
- 至少一条主纵向路线不穿 cargo
- OMEGA 有两条完整 bow-to-stern 主路线
- T3/OMEGA 至少两条主竖向路线在单一 cargo/flood zone 失守后仍可使用
- docking / auxiliary craft 不得成为 campaign 主路径单点

## 6. DLC 精确输入状态

Owner 提供的 Home & Harbor `Items.zip` 已经锁定大多数关键设备：
- Singularity Reactor: 264×168 rendered units, max output 10000
- Stabilizer: 80×88, 300 power each
- Plasma Thruster: 247.5×187.5, 1000 power, requires `position_in`
- Thales: 220×185.5, 25000 power
- Cutting Laser: 144×136, 600 power
- Swarm Launcher: 112×120, 5000 power
- Large Torpedo Launcher root: 99×140, 1000 power; external launch-tube geometry remains inside conservative hardpoint envelope

Derived evidence:
- `DLC_ITEM_CONTRACT_HOME_HARBOR_R1.json`

仍待 primary file 闭合：
- Vanilla base `unitloaddevice` definition（DLC 包里只提供 `descendantunitloaddevice variantof=unitloaddevice`）
- Home & Harbor content package identity / RequiredContentPackages exact serialization

这两个缺口不会要求重画舰体，只影响货运 prefab 的最终继承参数和 Mod 依赖声明。

## 7. 测试锁

当前：
**NO NEW RUNTIME TESTS**

只有 owner 明确接受物理设计后才允许：
- generate active .sub
- Dedicated Server G1/G2/G3
- G5/G6/G7
- Endgame Fit Gate
- SP1
- Windows ClientGate
