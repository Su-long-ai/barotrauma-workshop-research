# QYZ 四舰电力 / 信号接线架构 R1

状态：**DESIGN_LOCKED / OFFICIAL_DLC_SUB_WIRING_INTEGRATED / NO_RUNTIME_TESTS**

本文件把四舰从“有几个电网”推进到“每类设备具体怎么接”。

已验证并沿用的 Vanilla 接口：
- Reactor: `power_out`
- Junction Box: `power`（双向电力节点）
- Battery: `power_in` / `power_out`
- Supercapacitor: `power_in` / `power_out`
- Engine: `power_in` / `set_force`
- Pump: `power_in` / `set_targetlevel` / `set_active`
- Oxygen Generator: `power_in`
- Navigation Terminal: `power_in` / `velocity_x_out` / `velocity_y_out` / `toggle_docking`
- Docking Port: `power` / `toggle` / `state_out`
- Docking seal hatch: `set_state`
- Water Detector: `signal_out`
- Turret: `power_in` / `position_in` / `trigger_in`
- Periscope: `position_out` / `trigger_out`
- RelayComponent code path supports `power_in -> power_out` and `set_state`; exact current prefab identifier will be pinned from current install before implementation.

## 1. 家族共同接线规则

### 1.1 电源不能形成单点“Junction 墙”

错误：
`Reactor -> one giant Junction room -> everything`

QYZ：
`Generation -> source junctions -> separated zone buses -> loads`

分区之间只通过：
- battery discharge;
- normally-open / normally-off emergency relay tie;
- explicit manual emergency control.

任何一个 Junction 舱失效不能同时切掉 LIFE、PROP、WEAPON。

### 1.2 Battery 是真实缓冲，不是隐藏无限电

每组 Battery：
- `zone_bus.power -> battery.power_in`
- `battery.power_out -> zone_bus.power`

正常状态充电并参与削峰。
跨区救援时通过 emergency relay 把 battery-backed bus 临时接到相邻 LIFE/PROP bus。

### 1.3 武器一定隔离

`Reactor/Power Bus -> WEAPON Junction -> Supercapacitor.power_in`
`Supercapacitor.power_out -> Turret.power_in`

绝不：
`LIFE -> turret`

这样 6/8/12/16 个炮同时开火不会把氧气和导航拉黑。

### 1.4 本地排水是自治回路

每个关键干舱/货舱：
`WaterDetector.signal_out -> LocalSump.set_active`
`Local LIFE/UTILITY bus -> LocalSump.power_in`

本地排水不依赖舰桥 PLC。
中央 CIC 只读状态，不是唯一控制器。

### 1.5 压载控制

`Nav.velocity_y_out -> ballast_pump.set_targetlevel`
`appropriate LIFE/PROP bus -> ballast_pump.power_in`

大型舰的压载泵左右/前后交错挂不同 bus。
失去一个 bus 时仍保留姿态控制能力。

### 1.6 推进控制

`Nav.velocity_x_out -> engine.set_force`
`PROP bus -> engine.power_in`

T2+ 的 Engine A / Engine B 必须挂不同末端 PROP 分区。
Backup Nav 也接同样的 force command 路径，但通过手动选择/relay 避免两个 Nav 同时争抢。

### 1.7 氧气

氧气源直接挂 LIFE bus。
T1 两台分别 LIFE-A / LIFE-B。
T2 两台前后分区。
T3 三台跨两个 LIFE + Emergency。
OMEGA 四台跨 Command LIFE / Medical LIFE / Aft Utility / Emergency Lower。

Vent 由对应 Oxygen Generator 的 `linked` 关系覆盖本区；Emergency O2 只覆盖核心舱，不需要在事故时给所有货舱满供氧。

### 1.8 Dock

沿用已经在旧 QYZ-I runtime 通过的官方式链：

`Nav.toggle_docking -> Dock.toggle`
`LIFE bus -> Dock.power`
`Dock.state_out -> SealHatch.set_state`

备用 Dock 由备用控制点独立接线，不与主 Dock 共唯一 relay/Junction。

---

# 2. QYZ-I

四条母线：
- LIFE-A
- LIFE-B / EMERGENCY
- PROP
- WEAPON

主反应堆：
- `reactor.power_out -> LIFE-A junction`
- `reactor.power_out -> LIFE-B junction`
- `reactor.power_out -> PROP junction`
- `reactor.power_out -> WEAPON junction`

4 batteries：
- B1/B2: LIFE-A
- B3: LIFE-B
- B4: PROP emergency

关键负载：
- Main Nav -> LIFE-A
- Main O2 -> LIFE-A
- Backup Nav -> LIFE-B
- Emergency O2 -> LIFE-B
- dry-room sumps alternating LIFE-A/LIFE-B
- Engine A -> PROP-A
- Engine B -> PROP-B branch
- 3 ballast pumps alternating LIFE-A/LIFE-B
- 3 supercaps -> WEAPON

应急：
- LIFE-A <-> LIFE-B：1 个 normally-off manual power relay
- LIFE-B -> PROP emergency: 1 个 normally-off relay，限应急返航
- 不允许 WEAPON 反向给 LIFE 供电

---

# 3. QYZ-II

五个逻辑电源域：
- LIFE-A / Forward
- LIFE-B / Core
- EMERGENCY
- PROP-A / PROP-B
- WEAPON

6 batteries 分 3 舱，每舱 2：
- forward pair -> LIFE-A
- core pair -> LIFE-B
- aft pair -> EMERGENCY/PROP reserve

Power source：
- Main Reactor -> LIFE-A / LIFE-B / PROP source junctions
- WEAPON 通过独立 source junction 充 4 组左右 supercaps

Emergency ties：
- LIFE-A <-> LIFE-B
- EMERGENCY -> LIFE-A
- EMERGENCY -> LIFE-B
- EMERGENCY -> PROP-B（返航）
全部 normally-off + manual。

双 O2：
- O2-A -> LIFE-A
- O2-B -> LIFE-B

5 ballast：
- fore A / mid / aft A -> LIFE-A
- fore B / aft B -> LIFE-B
失去一条 LIFE 后仍有前后压载能力。

Engine：
- A -> PROP-A
- B -> PROP-B
PROP-A/B 在正常 source 侧可同源，但末端 Junction/线路/舱室不同。

---

# 4. QYZ-III

六个域：
- COMMAND-LIFE-A
- MEDICAL-LIFE-B
- UTILITY
- PROP-A
- PROP-B / EMERGENCY
- WEAPON

8 batteries：
- pair A -> COMMAND-LIFE-A
- pair B -> MEDICAL-LIFE-B
- emergency quad 分成两对分别接 EMERGENCY 与 PROP-B reserve

3 O2：
- forward O2 -> COMMAND-LIFE-A
- aft O2 -> MEDICAL-LIFE-B
- emergency O2 -> EMERGENCY

Emergency relay matrix：
- COMMAND <-> MEDICAL
- EMERGENCY -> COMMAND
- EMERGENCY -> MEDICAL
- EMERGENCY -> PROP-B
- UTILITY -> LIFE-B only as last-resort manual tie
- WEAPON isolated, no backfeed

双引擎：
- Engine A -> PROP-A
- Engine B -> PROP-B

6 ballast：
- odd zones -> COMMAND/LIFE-A
- even zones -> MEDICAL/LIFE-B

12 weapons：
- 4 supercap banks minimum
- fore / mid / aft / heavy each separate
- one magazine or one capacitor bank loss cannot remove all arcs

---

# 5. QYZ-OMEGA

六个物理电源域：

1. COMMAND / LIFE-A
2. MEDICAL / LIFE-B
3. FORWARD UTILITY
4. CORE ENGINEERING
5. AFT / PROPULSION
6. WEAPON / SPECIAL

另有一个小型 **EMERGENCY-LIFE spine**，它不是第七个大功率域，而是由分散 Battery + relay 构成的低负载保命母线。

## 5.1 两个反应堆怎么接

### Conventional Reactor
`reactor1.power_out -> CORE-SOURCE junction`

CORE-SOURCE 再分别接：
- COMMAND source junction
- MEDICAL source junction
- FORWARD UTILITY source
- AFT PROP source
- WEAPON charge source

### Singularity Reactor
不是直接并联在所有 Junction 上。

设计：
`Singularity.power_out -> SINGULARITY-SOURCE junction -> normally-off source-selection relays -> CORE / AFT-PROP / WEAPON`

默认用途：
- 高负载补能
- Plasma thruster
- 重武器
- conventional reactor 故障后的替代源

禁止：
- 奇点反应堆事故把 COMMAND/MEDICAL 直接短在同一物理舱
- 两 reactor 的输出端直接裸并联

已由 owner 提供的 Home & Harbor `Items.zip` 锁定：
- identifier: `singularityreactor`
- `power_out` 最大输出：**10000**
- 输入：`shutdown`, `set_feedingrate`, `set_containmentrate`
- 输出：`escape_warning`, `collapse_warning`, `power_value_out`, `load_value_out`, `fuel_out`, `condition_out`, `fuel_percentage_left`
- fuel slots: **4**
- QYZ-OMEGA 安装 **3 × singularityreactorstabilizer1**
- 每个 stabilizer 需要 `power_in`，额定 **300**；两个健康 stabilizer 即可达到 100% containment，第三个用于单故障冗余。

## 5.2 12 Battery

六舱两两一组：
- Forward LIFE pair -> COMMAND
- Citadel pair -> MEDICAL
- Core pair -> CORE
- Aft Engineering pair -> AFT/PROP
- Propulsion pair -> PROP reserve
- Lower Emergency pair -> EMERGENCY-LIFE spine

每组：
`zone.power -> battery.power_in`
`battery.power_out -> same zone.power`

Emergency pair：
`battery.power_out -> emergency spine`

## 5.3 Emergency-LIFE spine

只供：
- Secondary CIC
- one emergency O2
- selected local sumps
- one docking/EVA path
- emergency lights / alarms
- minimum steering signal logic

它**不供**：
- fabricators
- deconstructor
- normal weapons
- full hotel load
- plasma thruster

因此在 reactor blackout 时它能撑更久。

## 5.4 主应急联络

全部 normally-off，人工打开：

- E1: EMERGENCY -> COMMAND
- E2: EMERGENCY -> MEDICAL
- E3: CORE -> COMMAND
- E4: CORE -> MEDICAL
- E5: CORE -> AFT-PROP
- E6: SINGULARITY-SOURCE -> CORE
- E7: SINGULARITY-SOURCE -> AFT-PROP
- E8: SINGULARITY-SOURCE -> WEAPON
- E9: AFT-PROP reserve -> emergency steering/Engine B

避免做成自动切换迷宫。玩家只需要理解：
**哪个区黑了，就把最近的健康电源手动 tie 过去。**

## 5.5 四氧源

- O2-A main -> COMMAND
- O2-B main -> MEDICAL
- O2-C emergency -> EMERGENCY-LIFE
- O2-D aft -> AFT/UTILITY

O2 linked vent coverage：
- A: Bridge/CIC/forward corridors
- B: Medbay/Citadel/central corridors
- C: Secondary CIC + Engineering + one EVA + emergency corridor
- D: Aft engineering/propulsion/aft corridor

## 5.6 8 ballast

交错分电：
- B1, B3, B5, B7 -> COMMAND/CORE-side pump buses
- B2, B4, B6, B8 -> MEDICAL/AFT-side pump buses

Nav vertical signal同时广播给 8 个 pump 的 `set_targetlevel`。
Backup Nav 通过 selector relay 接入同一 signal trunk。

## 5.7 双主推进 + Plasma

- Engine A: AFT-PROP-A
- Engine B: AFT-PROP-B
- Plasma: SINGULARITY/WEAPON-SPECIAL source，经独立 relay 启用

Main Nav:
`velocity_x_out -> propulsion signal trunk -> Engine A/B set_force`

Secondary CIC:
`backup velocity_x_out -> selector relay -> propulsion signal trunk`

Plasma 不直接跟普通 `velocity_x_out` 永久联动。
单独“应急机动”控制启用，避免正常巡航误吃巨量电。

Owner DLC 数据已锁定 `plasmathruster`：
- power consumption: **1000**
- max force: **1000**
- no backwards thrust
- 输入：`power_in`, `set_force`, **`position_in`**
- 输出：`condition_out`, `position_out`

所以它必须有独立的矢量方向控制；只接 `set_force` 是不完整的。

## 5.8 16 武器

四个 capacitor group：
- CAP-Fore
- CAP-Dorsal
- CAP-Ventral
- CAP-Heavy/Special

普通炮：
`WEAPON bus -> cap.power_in -> cap.power_out -> turret.power_in`

每个炮位：
`local periscope.position_out -> turret.position_in`
`local periscope.trigger_out -> turret.trigger_in`

DLC 重武器已由 owner DLC 数据锁定：
- `thalescannon`: **25000** power，必须独立 Supercapacitor bank
- `swarmlauncher`: **5000** power
- `cuttinglaserturret`: **600** power
- `torpedolauncher`: **1000** power

它们均使用 `power_in / position_in / trigger_in` 基础炮塔链；Thales/Swarm/Large Torpedo 还有灯光/auto-operate 输入。全部挂 WEAPON-SPECIAL / capacitor，绝不直接挂 LIFE。

## 5.9 Local flood loop

所有 5 Cargo + Reactor A/B + CIC/Medbay + EVA +关键工程舱：
`waterdetector.signal_out -> smallpump.set_active`
`local healthy bus -> smallpump.power_in`

CIC 只读取 `water_%` 做报警。

## 5.10 报警电路

报警是“读”，不是“控”。

各区 detector / power status -> zone relay/signal aggregator -> CIC lamps/text.

中央报警坏了：
- local sump 仍工作
- local doors 仍可手动
- oxygen 仍工作
- nav / propulsion 不依赖报警逻辑

---

# 6. 门和气闸

普通室内门：
- 保持本地按钮直接控制
- 不挂全舰自动门网

Airlock：
- inner/outer door interlock
- water detector + local pump
- manual emergency override
- interlock logic断电时仍允许人工处理

目标是防止 AI 同时开内外门，但不做复杂自动封舱系统。

---

# 7. 接线实现门

正式生成 .sub 前，wiring generator 必须能机器检查：

- no LIFE load directly on WEAPON bus
- no turret directly on reactor output
- no oxygen generator sharing only one upstream junction
- T2+ Engine A/B do not share the same terminal junction
- T2+ at least two independent powered ballast groups
- emergency spine excludes fabrication/weapons
- local sump detector -> pump direct signal exists
- battery has both charge and discharge path
- backup nav has a selectable propulsion/ballast signal path
- docking chain matches verified topology
- no emergency tie defaults ON
- no signal/control circuit is the only way to manually open an ordinary interior door

这些在 owner 验收后实装时成为机器 gate。


# 8. Owner-provided Home & Harbor evidence

Source archive:
- `Items.zip`
- SHA256: `a27ba858fd8df7bef2f2e0ade2b617aa9b1561d5b061b0e7704f2107fe237f47`

Derived machine contract:
- `DLC_ITEM_CONTRACT_HOME_HARBOR_R1.json`

Resolved exact primary item definitions:
- singularityreactor
- singularityreactorstabilizer1
- plasmathruster
- thalescannon / loader
- cuttinglaserturret / loader
- swarmlauncher / loader
- torpedolauncher / torpedotube / largetorpedoloader

Still pending from primary Vanilla/DLC package files:
- base `unitloaddevice` inherited scale/capacity definition
- exact Home & Harbor content-package identity / RequiredContentPackages serialization


# 9. Official DLC submarine wiring reference

Owner full archive:
- `Home & Harbor.zip`
- SHA256: `8c671ee55290af0766a0bd6f9c2f5ad086523cc11298ecbbf40bab3e44cb5c6b`
- archive filelist: gameversion 1.15.34.1 / modversion 1.28.1.0

Official `DAVKnuckleduster.sub` wiring confirms:

### Singularity
- reactor `power_out -> descendantjunctionbox.power`
- two official stabilizers are linked to the reactor
- both stabilizers receive power through one relay `power_out`
- QYZ-OMEGA keeps **3 stabilizers** intentionally for one-unit redundancy

### Plasma thruster
Official:
- **two Descendant Supercapacitors -> one plasma thruster power_in**
- `set_force` comes from logic
- `position_in` comes from turret-control rotation output

QYZ adopts the same power principle:
- PLASMA-CAP-A + PLASMA-CAP-B -> plasma `power_in`
- vector direction -> `position_in`
- force command -> `set_force`

### Heavy weapons
Official Knuckleduster:
- Thales + Swarm + Large Torpedo share one Descendant Supercapacitor
- Cutting Laser uses another Descendant Supercapacitor

Therefore a dedicated Thales bank is a QYZ availability/redundancy choice, **not a technical necessity**.

Descendant Supercapacitor release-era prefab:
- capacity 30
- recharge speed 1500
- max recharge speed 3000
- max output 20,000,000
- efficiency 0.1

# 10. ULD exact serialization

Official `DTVLogisticalSupremacy.sub`:
- 4 × `descendantunitloaddevice`
- Scale = 0.5
- rect = **288 × 224**
- Tags = `cargocontainer`
- each serialized ItemContainer exposes **12 slots**
- root `cargocapacity=48`

Therefore QYZ cargo planning is now exact at **12 crates per ULD**:
- QYZ-I 10 ULD = 120
- QYZ-II 16 ULD = 192
- QYZ-III 24 ULD = 288
- QYZ-OMEGA 40 ULD = 480

# 11. RequiredContentPackages

Current game code:
- saves with `string.Join(", ", Info.RequiredContentPackages)`
- reads by splitting commas and trimming

QYZ external package target:
`requiredcontentpackages="Vanilla, Home & Harbor Expansion"`

Official DLC-internal submarines have an empty field because the DLC package itself owns those files; QYZ must explicitly declare the DLC dependency.
