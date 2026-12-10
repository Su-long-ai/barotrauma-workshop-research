# QYZ 四舰最终设计验收包 R1

状态：**DESIGN_COMPLETE / OWNER_REVIEW_READY / NO_RUNTIME_TESTS**

本验收包是“设计完成 → 测试前 owner 验收”的正式边界。
在 owner 明确接受前，不允许生成/替换 active .sub 后运行 Dedicated/G5/G6/G7/ClientGate。

## 1. 产品边界

- 依赖：**Vanilla + Home & Harbor Expansion**
- Workshop 硬依赖：**0**
- 自定义代码：**0**
- 当前目标版本：Barotrauma **1.15.38.1**
- 当前 DLC：Home & Harbor **1.29.3.1**
- 外部自制潜艇依赖字段：
  `requiredcontentpackages="Vanilla, Home & Harbor Expansion"`
- 设计目标：明显偏强、单人+AI友好、囤货/生存能力强、完整战役可用，不使用无限电/无限弹药/无敌墙等作弊机制。

## 2. 四舰最终物理尺寸

| 舰型 | Tier | Class | 尺寸 | Cargo | Fixed storage |
|---|---:|---|---:|---:|---:|
| QYZ-I 乾元 I | 1 | Attack | **46.08 × 15.36 m** | **120** | >=650 |
| QYZ-II 乾元 II | 2 | Attack | **58.88 × 20.48 m** | **192** | >=1050 |
| QYZ-III 乾元 III | 3 | Attack | **69.12 × 25.60 m** | **288** | >=1600 |
| QYZ-OMEGA 乾元·极 | 3 | Attack | **112.64 × 25.60 m** | **480** | **2556 planned** |

物理蓝图：
- `blueprints/review/QYZ-I-PHYSICAL-R1.json`
- `blueprints/review/QYZ-II-PHYSICAL-R1.json`
- `blueprints/review/QYZ-III-PHYSICAL-R1.json`
- `blueprints/review/QYZ-OMEGA-PHYSICAL-R2.json`

## 3. 家族生存设计

### QYZ-I
- 2 cargo zones
- 2 oxygen sources
- 4 batteries
- 3 ballast/flood zones
- 2 DC stations
- main + backup navigation
- 6 weapons
- 2 independent EVA/docking routes

### QYZ-II
- 3 cargo zones
- 2 independent oxygen sources
- 6 batteries / 3 battery zones
- 5 ballast zones
- 3 DC stations
- main + secondary control
- 8 weapons
- separated Engine A/B

### QYZ-III
- 4 cargo zones
- 3 oxygen sources
- 8 batteries
- 6 ballast zones
- 4 DC stations
- Main Bridge + Main CIC + Secondary CIC
- 12 weapons, including 4 heavy/special-capable
- max 1 rescue/repair auxiliary craft
- dual engines and multiple vertical routes

### QYZ-OMEGA
- 5 × 96-crate cargo zones = **480**
- 4 oxygen sources
- 12 batteries in 6 physical groups
- 6 major power domains + low-load EMERGENCY-LIFE spine
- 8 ballast/flood zones
- 6 DC stations
- 3 control points
- 16 weapon hardpoints
- max 2 auxiliary craft
- dual main engines + rotatable plasma emergency maneuvering
- conventional reactor + isolated singularity reactor
- 81 physical rooms/corridors/service zones
- 3 independent vertical routes
- 2 complete longitudinal main routes

## 4. Cargo / ULD exact evidence

Current official DLC evidence:
- `descendantunitloaddevice`
- Scale = **0.5**
- Rect = **288 × 224 units**
- tag = `cargocontainer`
- serialized ItemContainer slots = **12**

Official DTV Logistical Supremacy:
- 4 ULD
- root `cargocapacity=48`

Therefore:
- I: 10 ULD = 120
- II: 16 ULD = 192
- III: 24 ULD = 288
- OMEGA: 40 ULD = 480

## 5. Current Home & Harbor 1.15.38.1 device values

Owner local Steam installation receipt:
`LOCAL_CURRENT_DLC_RECEIPT_1_15_38_1.json`

Current:
- Singularity Reactor max output: **10000**
- Stabilizer: **300 power**, max flow 50
- Cutting Laser: **400 power**
- Thales Cannon: **25000 power**
- Swarm Launcher: **5000 power**
- Large Torpedo Launcher: **1000 power**
- Plasma Thruster: **1000 power / 1000 max force**
- Descendant Supercapacitor: capacity 30 / recharge 1500 / max recharge 3000 / max output 20,000,000

## 6. QYZ-OMEGA singularity design

Current official Knuckleduster:
- 2 stabilizers
- reactor links both stabilizers
- stabilizers powered through a Relay
- reactor `power_out -> descendantjunctionbox.power`

QYZ-OMEGA:
- installs **3 stabilizers**
- 2 healthy units can maintain full containment
- third unit is failure redundancy
- stabilizers are fed through an isolatable relay bus
- singularity source is not blindly paralleled with every LIFE bus
- conventional reactor remains normal cruise source
- singularity is high-load / backup source with explicit source-selection ties

This is stronger than official, but does not bypass reactor failure mechanics.

## 7. QYZ-OMEGA plasma design

Current official Knuckleduster confirms:
- 2 × Descendant Supercapacitor `power_out -> plasmathruster.power_in`
- logic `signal_out -> set_force`
- Turret Control Panel `rotation_out -> position_in`

QYZ uses the same topology principle:
- PLASMA-CAP-A + PLASMA-CAP-B
- explicit force command
- explicit vector direction
- emergency/high-load maneuvering only
- not tied permanently to normal cruise throttle

## 8. Weapon power design

Official Knuckleduster shows:
- Thales + Swarm + Large Torpedo may share one Descendant Supercapacitor
- Cutting Laser may use another

QYZ-OMEGA improves fault isolation by sector:
- fore
- dorsal
- ventral
- heavy/special
- plasma pair

Dedicated Thales capacity is a QYZ availability choice, **not** a claim that the game requires exclusivity.

No weapon bus backfeeds LIFE.

## 9. Electrical architecture

Machine graph:
`WIRING_GRAPH_R1.json`

Rules:
- no one-room Junction wall as total ship single point
- local sump remains detector → pump autonomous
- T2+ engines terminate on separate PROP branches
- weapons always behind Supercapacitor layer
- emergency LIFE does not feed fabricators/full weapons/plasma
- ordinary interior doors remain locally/manual operable
- emergency cross-ties default OFF
- backup navigation uses selectable propulsion/ballast signal paths
- oxygen sources are distributed across separated LIFE/emergency buses

## 10. AI / logistics

- Cargo cannot occupy reserved route strips.
- T2/T3/OMEGA cargo is never the only vertical route.
- Critical repair equipment has reserved work clearance.
- ULD rows keep central personnel/AI aisle.
- QYZ-OMEGA has two complete bow-to-stern principal routes.
- Auxiliary craft failure/removal does not disable normal campaign progress.

## 11. Size tradeoff

QYZ-OMEGA is **112.64 m** long.

It intentionally exceeds the game's 80 m `TooLargeForEndGame` warning threshold.
This is not a save/load hard limit, but it means **Endgame Fit Gate is mandatory** after owner acceptance.

If the final fixed endgame geometry cannot support 112.64 m:
1. first optimize bow/stern silhouette and collision envelope;
2. preserve cargo/LIFE/power/DC/AI redundancy;
3. only then consider reducing physical length;
4. do not silently discard high-value systems just to satisfy the warning.

## 12. Non-cheat hard constraints

Forbidden:
- infinite power
- infinite ammo
- invulnerable hull / hidden indestructible critical structures
- zero-cost machinery
- fake cargo capacity
- automated god-kill network
- Workshop dependency hidden inside the vessel package

Strong normal-game equipment is allowed.

## 13. What owner acceptance unlocks

Only after explicit acceptance:
1. promote review blueprints into active generator inputs;
2. refactor shared QYZ generator modules;
3. generate QYZ-I R2 first;
4. static/G1/G2/G3;
5. G5;
6. G6 A→B→C;
7. G7 lifecycle;
8. derive II/III/OMEGA with shared proven modules;
9. OMEGA Endgame Fit + SP1;
10. Windows ClientGate;
11. owner final visual acceptance;
12. package all four ships as one installable QYZ vessel Mod.

Until then:
**NO NEW RUNTIME TESTS.**
