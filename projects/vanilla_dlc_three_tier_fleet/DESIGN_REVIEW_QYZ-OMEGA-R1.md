# 乾元·极 / QYZ-OMEGA · 终局超旗舰设计 R1

状态：**PHYSICAL_LAYOUT_R2_LOCKED / DLC_FOOTPRINT_PENDING / NO_RUNTIME_TESTS**

游戏登记：
- Tier: 3（Barotrauma 无原生 Tier 4）
- Class: Attack
- 内部定位：Ultimate Flagship / Mobile Fortress / Expedition Base
- Crew: 推荐 8–16；核心目标 5–6 人 + bots 仍能维持
- Content: Vanilla + official Home & Harbor DLC
- Workshop dependency: 0
- Custom code: 0

设计目标：
**在不作弊的前提下，把正常游戏机制允许的实用能力全部推到高位，同时把“性能”和“AI 可维护性”也视为需要拉满的属性。**

不做：
- infinite power
- infinite ammo
- indestructible hull
- hidden invulnerable structures
- zero-cost machinery
- automatic god-kill network
- fake cargo capacity
- inaccessible decorative systems
- 需要脚本 Mod 才能运行的核心功能

---

# 1. 总体能力目标

| 能力 | QYZ-OMEGA 目标 |
|---|---:|
| Cargo | **480 crates** |
| Fixed storage | **>= 2,500 slots** |
| Cargo zones | **5 × 96 crates** |
| Oxygen sources | **4** |
| Batteries | **12**，至少 6 个物理舱 |
| Power domains | **6** |
| Ballast/flood zones | **8** |
| Damage-control stations | **6** |
| Navigation/control points | **3** |
| EVA/docking routes | **4** |
| Diving suits | **>=24** |
| Oxygen shelves | **>=12** |
| Extinguisher points | **>=24** |
| Weapon stations | **16** |
| Heavy/special weapon stations | **6 of 16** |
| Auxiliary craft | **2 max**：1 rescue/repair shuttle + 1 compact utility/combat drone |
| Fabrication | **双完整制造链 + 医疗制造** |
| Medical | **主医疗 + 前后急救站 + 隔离/备用区** |
| Logic target | **<=450** soft |
| Item target | **<=2400** soft |
| SP1 | mandatory |

这里的“480 crates”不是伪造 root cargocapacity，而是计划由真实官方 cargo-container prefab 产生；最终值由游戏实际 GetCargoContainers 计算。

---

# 2. 为什么不是无限继续堆

“全部拉满”定义为 **practical maximum**，不是 editor 里无限复制。

继续加到 700、1000 个货箱位当然理论上可以，但会开始：
- 拉长装卸距离；
- 增加实体与网络同步；
- 增加 AI 绕路；
- 让战斗损管变慢；
- 占掉真正需要的工程/医疗/通路空间。

因此 QYZ-OMEGA 的设计思想是：
**每一项都达到“正常战役几乎不会嫌少”的上限，再把多余预算给冗余和性能。**

---

# 3. 舰体结构

采用 **4 个主要人员甲板 + 1 个底部系统/压载甲板**。

不做 6–8 层高楼船，避免 AI 和玩家上下班。

## Deck 1 · Command / Medical / Survival Citadel

1. Fore Sensor Control
2. Main Bridge
3. Main CIC
4. Tactical / Gunnery Command
5. Main Medbay
6. Emergency LIFE-A
7. Emergency LIFE-B
8. Secondary CIC / Backup Nav
9. Upper Forward Dock
10. Upper Aft Dock
11. Upper EVA
12. Aft Defense Control

特点：
- 主舰桥、CIC、医疗、两个应急 LIFE 构成多舱 Citadel；
- 不共一个大房间；
- 外侧局部双层/间隙防护；
- Secondary CIC 与 Main Bridge 不共享同一末端配电。

## Deck 2 · Logistics / Fabrication / Secure Storage

13. Forward Cargo A — 96 crates
14. Fabrication A
15. Forward Armory
16. Central Logistics Hub
17. Fabrication B
18. Deconstructor / Recycling
19. Engineering Stores
20. Secure Cargo B — 96 crates
21. Medical Reserve
22. Aft Cargo C — 96 crates
23. Aft Armory

特点：
- 双 Fabricator / 双材料区不是为了同时挂机，而是前后都能生产；
- 任一制造区失效仍有一条完整生产链；
- Secure Cargo 用于任务物资/稀有物资。

## Deck 3 · Engineering / Power / Crew / Utility

24. Forward Engineering Control
25. Battery Compartment 1
26. Battery Compartment 2
27. Main Reactor Room
28. Singularity Reactor Room
29. Core Power Distribution
30. Crew / Supplies
31. Auxiliary Medbay / Isolation
32. Battery Compartment 3
33. Battery Compartment 4
34. Aft Engineering Control
35. Propulsion Control
36. Lower EVA / Dock
37. Rescue Shuttle Dock

重点：
- **普通主反应堆 + 奇点反应堆不是无脑并联常开。**
- 正常巡航优先使用稳定能源方案；
- Singularity Reactor 作为高负载/后期高科技能源，可独立隔离；
- 任一反应堆事故不应同时摧毁全部配电和 Battery。

## Deck 4 · Heavy Weapons / Cargo / Propulsion

38. Forward Cargo D — 96 crates
39. Heavy Magazine A
40. Lower Gunnery
41. Utility Drone Bay
42. Central Cargo E — 96 crates
43. Heavy Magazine B
44. Engine Room A
45. Engine Room B
46. Plasma Thruster Control
47. Aft Propulsion / Emergency Thrust
48. Aft Damage Control

## Deck 5 · Ballast / Bilge / Sacrificial Systems

49–56. 8 个独立 ballast/flood zones
57. Fore sacrificial impact void
58. Aft sacrificial buffer
59. Bilge control A
60. Bilge control B
61. Emergency battery compartment A
62. Emergency battery compartment B

底层不是人员日常通勤主线。

---

# 4. 囤货能力拉满

## 4.1 Cargo

5 个独立货区：
- Cargo A: 96
- Cargo B Secure: 96
- Cargo C Aft: 96
- Cargo D Lower Forward: 96
- Cargo E Central Lower: 96

总计：**480 crates**

计划：
- 每区 8 × 12-crate ULD
- 共 40 个 ULD

故障余量：
- 失去 1 区：384 remain
- 失去 2 区：288 remain
- 失去 3 区：192 remain

即使连续打烂三个货区，剩余容量仍等于我们 QYZ-II 全舰目标。

## 4.2 Fixed Storage >=2500

最低分配：

- Fabrication / raw materials: 700
- Engineering / fuel / electrical: 420
- Medical: 420
- Weapons / ammo support: 420
- Crew / general / food / utility: 210
- Damage-control quick caches: 210
- Secure / rare / mission loose-item storage: 120

总计：**2500 slots**

ULD、弹药架、潜水服柜、氧气架、附属艇自身储物不计入 2500。

## 4.3 物流

大型舰最大敌人是“东西离你太远”。

因此：
- 两条制造链各自靠一个材料仓；
- 前后各一个 Engineering Store；
- Medbay + 前/后两个急救缓存；
- 六个 DC station 各自有焊接/机械/电气工具；
- 四个军械/重弹药区，不存在唯一 ammo room；
- Cargo 不成为主交通必经之路；
- 货物装卸有前/后两条不同 docking 路线。

不采用复杂内部列车作为唯一物流工具。

---

# 5. 生存能力拉满

## 5.1 氧气：4 源

1. Main Oxygen A — Forward/Core
2. Main Oxygen B — Aft
3. Emergency Oxygen A — Citadel
4. Emergency Oxygen B — Engineering/Lower safe zone

要求：
- 4 台不同舱；
- 至少两条 LIFE bus；
- 任意 1 台失效无明显影响；
- 任意 2 台失效仍能覆盖核心工作区；
- 只剩 1 台应急氧时仍能维持 CIC、医疗、工程、至少一个 EVA 和一条主通道。

## 5.2 电池：12 组 / 6 舱

每舱 2 组：
- Forward LIFE
- Main Citadel
- Core Engineering
- Aft Engineering
- Propulsion
- Emergency Lower

故障：
- 任一电池舱全毁 → 仍剩 10 组
- 两个电池舱全毁 → 仍剩 8 组

## 5.3 六个配电域

1. Command / LIFE-A
2. Medical / LIFE-B
3. Forward Utility
4. Core Engineering
5. Aft / Propulsion
6. Weapon / Special Systems

人工 emergency tie 允许有限互供。

原则：
- Weapon/Special 高负载不能拉黑 Command/Medical；
- Plasma Thruster 与重武器的峰值负载有独立缓冲；
- Pumps/Oxygen 分散跨域。

## 5.4 双能源核心

### Conventional Reactor
- 稳定巡航
- 易维护
- 出问题时 bot 经验成熟

### Singularity Reactor
官方 Home & Harbor 提供的高功率能源，官方说明其功率显著更高但操作更复杂且有奇点逃逸风险。

设计方式：
- 物理独立 Reactor Room
- 独立隔离门
- 独立配电接入
- 不要求正常巡航必须依赖它
- 作为高负载/终局设备供能来源

这样利用 DLC 顶级能源，但不会变成“一台神反应堆坏了全船死”。

## 5.5 排水

- 8 ballast/flood zones
- 所有核心干舱 local sump
- 5 cargo zones 各自 sump
- Reactor A/B 各自独立 sump
- Medbay/CIC 独立
- EVA 独立
- 前后两套 bilge control

中央面板只监控，不成为泵的唯一控制器。

---

# 6. 操舰 / 态势感知拉满

三个独立控制点：

### Main Bridge
正常驾驶、声呐、docking。

### Main CIC
- flood overview
- fire overview
- LIFE / power
- propulsion
- weapon readiness
- cargo-zone status
- threat direction

### Secondary CIC
- Backup Nav
- emergency steering
- emergency LIFE
- emergency power tie
- docking fallback

任何一个控制点失效不应完全瘫痪另外两个。

不做全自动驾驶/自动战斗替代玩家。

---

# 7. 推进拉满

基础：
- Engine A
- Engine B
- 两者物理分离、末端供电分离

DLC：
- Rotatable plasma thrusters 作为 **短时高机动/脱险推进**
- 官方 changelog 明确其非常耗电且噪音大，因此不作为持续巡航唯一推进。

目标：
- 正常双引擎高巡航
- 单引擎仍可返航
- Plasma thrust 用于：
  - 急停/脱离
  - 大型敌人规避
  - 受损后的短时姿态/位移补偿

不是免费无限 boost。

---

# 8. 火力全部拉满但不挂机

总计 **16 个 weapon stations**。

## 8.1 常规持续火力：10

- Top Fore ×2
- Top Mid ×2
- Top Aft ×1
- Bottom Fore ×2
- Bottom Mid ×2
- Bottom Aft ×1

用途：
- 普通生物
- swarm
- 常规敌艇
- 日常省资源战斗

以常见弹药为主。

## 8.2 重武器 / DLC：6

计划候选：
1. Thales Arc Cannon
2. Sarissa/Cutting Laser
3. Swarm Torpedo
4. Large Torpedo Launcher
5. Heavy conventional / rail-style slot
6. 第二个方向互补的特殊位

最终组合必须基于真实 DLC prefab、电力/弹药与 ClientGate 几何决定。

原则：
- 不把 6 个特殊位全部做成同一种神武器；
- 至少三种不同弹药/能源逻辑；
- 失去 Heavy Magazine A 后还有 Heavy Magazine B；
- 失去特殊武器后，10 个常规炮位仍有完整基础防御。

## 8.3 Leviathan Torpedo

官方 Home & Harbor changelog 把 Leviathan Torpedo 描述为最强武器，并限制制造数量。

因此：
- 可以支持它；
- 不能预装无限；
- 不能绕过制造/资源限制；
- 是真正的“终局弹药”，不是日常主炮。

---

# 9. 医疗拉满

主 Medbay：
- Medical Fabricator
- 大型药品存储
- 多治疗/床位
- 氧气
- 近距离 EVA suit

前后：
- 两个 quick triage cache

辅助：
- Isolation / Reserve Medical
- 独立电力/氧气覆盖

即使 Main Medbay 失守，仍有至少两处急救能力。

---

# 10. 制造拉满

- Fabricator A
- Fabricator B
- Deconstructor
- Medical Fabricator
- 两套大材料仓
- 回收物独立缓存

双 Fabricator 的意义：
- 船大，减少来回跑；
- 一处进水/火灾后另一处仍可工作；
- 多人时提高并发便利。

不是修改 fabrication speed 或免费制造。

---

# 11. 损管拉满

6 个 Damage-Control Station：
1. Fore Upper
2. Fore Lower
3. Core
4. Engineering
5. Aft Upper
6. Aft Lower

总目标：
- >=24 diving suits
- >=12 oxygen shelves
- >=24 extinguisher points
- 每个 DC：
  - welding
  - mechanical
  - electrical
  - oxygen
  - extinguisher
  - 常用维修材料

事故时原则上最近 1–2 个舱就能拿到抢修设备。

---

# 12. 两个附属艇位

## A. Rescue / Repair Shuttle
用途：
- 救人
- 外壳维修
- 主舰局部无法 EVA 时替代出口
- 短距离人员/物资转运

配置：
- 2–4 人
- battery
- oxygen
- pump
- nav
- docking
- medical/DC cache
- 最多 1 个轻武器位

## B. Compact Utility / Combat Drone
用途：
- 侦察
- 近距离补盲
- 危险区域外部观察
- 必要时轻火力支援

原则：
- 不自动战斗
- 不成为主舰火力必要条件
- 不承载关键库存
- 若 AI/docking/performance 不值收益，优先砍 Drone，保 Rescue Shuttle

---

# 13. AI 友好也拉满

旗舰不能靠“玩家会处理”掩盖 bot 问题。

硬要求：
- 两条完整纵向主通路
- 每两层至少两条独立垂直路径
- 关键设备前保留 bot 工作站位
- Cargo ULD 不侵占 path
- 所有 DC station bot 可达
- 上下 EVA waypoint 不误判为普通通路
- Rescue Shuttle docking 不破坏主舰 waypoint
- 货物/柜子不遮门/梯
- 不使用需要玩家精细操作才能过的奇怪门

---

# 14. 性能也拉满

这艘船允许比 QYZ-III 更大，但性能是一级能力。

软预算：
- **<=2400 items**
- **<=450 logic**
- **16 weapon stations**
- **2 auxiliary craft max**
- SP1 mandatory

超过预算时削减顺序：
1. decorative items
2. duplicated displays
3. redundant noncritical lights
4. gimmick automation
5. second auxiliary drone
6. convenience-only logic

最后才考虑削：
- cargo
- LIFE
- DC
- AI pathing
- propulsion redundancy
- core power redundancy

目标不是“最大文件”，而是**最强实战产品**。

---

# 15. QYZ-OMEGA 多故障生存目标

必须设计成能面对组合故障：

### Scenario A
Main Bridge lost + Cargo A lost + Engine A lost
- Secondary CIC available
- 384 cargo remains
- Engine B return capability
- LIFE remains

### Scenario B
Conventional Reactor offline + one battery compartment lost + Weapon domain short
- Singularity / alternate power path available if safe
- >=10 batteries remain
- Command/Medical LIFE independent
- weapons degrade without killing LIFE

### Scenario C
Singularity Reactor accident + adjacent engineering flooded
- conventional reactor remains physically isolated
- emergency batteries remain
- crew can seal singularity section
- propulsion/command not automatically lost

### Scenario D
Two Oxygen sources lost + one main corridor flooded
- two oxygen sources remain
- alternate main route remains
- CIC/Medbay/Engineering/EVA remain supportable

### Scenario E
Three cargo zones destroyed
- 192 crates remain
- no critical system lives inside cargo zones
- fabrication/engineering continue

### Scenario F
Main Medbay lost + Forward DC lost
- Reserve/triage medical remains
- 5 DC stations remain

### Scenario G
Two power domains lost
- emergency LIFE must retain:
  - Secondary CIC
  - oxygen
  - core pumps
  - minimal steering
  - docking/EVA path

---

# 16. 与乾元 III 的区别

QYZ-III 是“最强的正常旗舰”。

QYZ-OMEGA 是：
**“我已经不在乎性价比，只要所有正常机制都给我做到最好，但仍然要是真游戏船。”**

区别：
- 288 -> 480 cargo
- 1600 -> 2500 fixed storage
- 3 -> 4 oxygen sources
- 8 -> 12 batteries
- 4 -> 6 power domains
- 6 -> 8 ballast/flood zones
- 4 -> 6 damage-control stations
- 12 -> 16 weapons
- 1 -> 2 auxiliary craft max
- conventional + singularity dual-energy architecture
- plasma emergency maneuvering
- full DLC heavy weapon suite support

仍然坚持：
- 会坏
- 会进水
- 会缺弹药
- 会缺电
- 会沉
- 需要维修
- DLC 顶级设备有真实代价

这就是“不作弊的全部拉满”。

---

# 17. Owner Acceptance Gate

本设计不触发任何新 runtime test。

只有 owner 明确接受 QYZ-OMEGA R1 后，才允许：
1. 加入 active product target；
2. 从 QYZ-III 已验证模块派生；
3. 读取真实 Home & Harbor 安装锁定 DLC prefab；
4. 生成实际 .sub；
5. static gate；
6. Dedicated Server；
7. G5/G6/G7；
8. SP1；
9. Windows ClientGate；
10. owner visual acceptance。


# 18. 物理设计状态

当前 R1 只完成：
- 系统架构；
- 功能分区；
- 容量/冗余指标；
- 故障生存目标；
- DLC 能力边界。

尚未完成：
- 最终 hull silhouette；
- 最终米制/游戏坐标尺寸；
- 各 deck 实际高度；
- 62 个功能区的实际 world-space rect；
- 40 个 ULD 的实际占位验证；
- 16 个炮位的几何射界；
- 双 reactor / 双 engine / plasma thruster 的实际尺寸与维修空间；
- 两个附属艇接口的实际 docking 几何；
- AI waypoint 真实路径长度与转折；
- 压载面积与重心/姿态验证。

因此当前不得宣称“乾元·极已经完成最终设计”。正确状态是：
**SYSTEM_DESIGN_COMPLETE / PHYSICAL_DESIGN_PENDING**。


# 19. Physical R2

当前物理设计候选已经锁定：

- Overall dimensions: **112.64 m × 25.60 m**
- Coordinate grid: **44 × 10**, cell = 256 units = 2.56 m
- Physical layout: `blueprints/review/QYZ-OMEGA-PHYSICAL-R2.json`
- Rooms/corridors/service zones: **81**
- Independent vertical routes: **3**
- Longitudinal main routes: **2**
- Longitudinal secondary routes: **2**
- Weapon hardpoints: **16**
- Dock/EVA/aux interfaces: **4**
- Cargo: **5 × 96 = 480 crates**
- Fixed storage using real Vanilla container capacities: **2556 slots**

## 19.1 Hull silhouette

采用长低型超旗舰，而不是 110×30 m 的“高楼船”。

Bounding box:
- width: 11264 units = 112.64 m
- height: 2560 units = 25.60 m

外形采用前后渐缩：
- 中部 Deck 2/3 为最大宽度；
- Deck 1/4 前后缩入；
- Deck 5 再缩入，形成低重心 keel / ballast 区；
- 舰艏和舰艉都有牺牲缓冲区。

这种设计故意让长度突破 80 m warning，但高度保持低于 32 m warning threshold。

## 19.2 Deck structure

- D1: Command / Medical / Citadel
- D2: Logistics / Fabrication
- D3: Engineering / Crew
- D4: Weapons / Cargo / Propulsion
- D5: Service / 8-zone Ballast

D1 和 D3 提供两条完整纵向主路线；D2/D4 提供分段次级路线。三个独立竖向 shaft 位于前、中、后，不允许单一梯井成为上下交通单点。

## 19.3 Cargo geometry

五区：
- Cargo A
- Secure Cargo B
- Cargo C
- Cargo D
- Cargo E

每区 96 crates / 8 ULD。

当前物理蓝图已经为每区留出独立水密 Hull 和维修/排水空间。ULD 精确 sprite/interaction footprint 尚需持有 DLC 的真实安装来锁定；这是**设备 footprint 输入**，不是重新决定船体大小。

## 19.4 Storage geometry

不再使用未锁定的“Large Steel Cabinet”假设。

当前固定储物按官方/当前 Vanilla 容器容量设计：
- 18 × steelcabinet = 720
- 11 × steelcabinet = 440 engineering
- 10 × medcabinet = 400
- 10 × steelcabinet = 400 weapons support
- 6 × steelcabinet = 240 crew/general
- 12 × mediumsteelcabinet = 276 damage-control caches
- 2 × steelcabinet = 80 secure/rare

合计 **2556 fixed slots**，不含 ULD、ammo shelf、suit locker、oxygen shelf。

## 19.5 Weapon geometry

16 个 hardpoint 已有绝对坐标：
- dorsal: 8
- fore: 2
- ventral: 5
- aft: 1

其中 6 个标记为 heavy/special，预留给 Home & Harbor 顶级武器；其余 10 个保持常规持续火力。

具体 DLC 武器 prefab 的 muzzle/rotation footprint 仍需正版 DLC 资产锁定后做最终局部微调，但 hardpoint 位置和舰体拓扑已经确定。

## 19.6 Dock geometry

四个接口：
- Upper Forward: primary outpost dock
- Upper Aft: redundant outpost dock
- Lower Rescue: rescue/repair shuttle
- Lower Drone: optional utility drone

附属艇接口不承担主舰唯一 docking，因此任何一个附属艇系统删除都不会破坏主舰完整性。

# 20. Remaining physical input before owner final review

当前还差的不是系统设计，而是精确 DLC device footprint：
- `unitloaddevice`
- Singularity Reactor
- Plasma Thruster
- Thales / Cutting Laser / Swarm / Large Torpedo hardpoint interaction dimensions
- DLC docking/auxiliary devices if used

这些值可以从持有 Home & Harbor 的真实安装提取。提取后只允许在已预留 equipment envelope 内局部移动，不再随意改变 112.64×25.60 m 舰体与主要舱室拓扑。
