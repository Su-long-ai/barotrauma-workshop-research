# Vanilla + DLC 三档舰系 · STATE

- 状态：IN_PROGRESS
- 目标游戏版本：跟随当前 public build；Gate 运行时读取并锁定实际版本/hash，不手写固定版本
- 目标内容边界：Vanilla + 官方 Home & Harbor DLC；0 Workshop Mod 依赖
- 产品定位：面向单人 + AI、明显偏强、低挫败、能较轻松完成战役
- 当前分支：`feature/vanilla-dlc-three-tier-fleet`
- 与 B1_FINAL 关系：独立开发线；未通过舰船门禁前不进入当前私人合集或 B1_FINAL

## 产品目标

开发同一设计语言下的三艘可购买战役潜艇，而不是同船简单缩放：

| 舰型 | Tier | Class | 战役角色 | 强度目标 |
|---|---:|---|---|---|
| QYZ-I 乾元 I | 1 | Attack | 前期全能攻击/远征舰 | 比同档官方船明显舒适；单人+AI低维护 |
| QYZ-II 乾元 II | 2 | Attack | 中期远征巡洋舰 | 大部分中期遭遇占明显优势 |
| QYZ-III 乾元 III | 3 | Attack | 后期深海旗舰 | 作为最终通关舰，强势但不做无限资源/无敌 |

选择 Attack 是为了使用攻击舰升级路线，并与“明显偏强、轻松通关”的产品目标一致。运输、制造、医疗、探索能力仍作为舰上功能提供。

## 已锁定设计原则

1. 纯官方依赖：船文件只引用 Vanilla 与 Home & Harbor DLC 的官方 prefab/content package。
2. 不做作弊机制：不使用无限电、无敌墙、无限弹药、不可破坏关键实体。
3. 强度来自正常系统的优秀配置：低火力死角、快速损管、供电/排水冗余、便利动线、充足储备、AI 可维护性。
4. 三舰共享操作语言：舰桥、报警、门控、配电、灯光、标识、炮位控制尽量保持一致。
5. 单人 + AI 优先：关键维修点可达；避免大量细碎死角、复杂梯子井和 AI 路径陷阱。
6. 性能预算从第一天进入设计，不等做完再优化。
7. T1/T2/T3 都必须是“完整船”，而不是 T1/T2 故意缺关键功能迫使换船。
8. 成长感来自规模、冗余、火力、制造/医疗和附属系统逐档增强。

## 强度梯度

### QYZ-I / Tier 1
- 小到中型舰体，建议船员 2–5。
- 目标：一个人带 AI 就能稳定开。
- 基础制造/解构、医疗、军械与货运都可用。
- 尽量消除明显炮塔盲区，但保留驾驶和装填操作。
- 至少一套主要供电 + 电池应急能力。
- 排水、氧气、关键门控布局优先于装饰。

### QYZ-II / Tier 2
- 中大型舰体，建议船员 4–8。
- 完整制造链、独立医疗区、工程区、军械区。
- 主供电 + 有意义的备用/分区供电。
- 比 T1 更高的火力持续性、更强防洪分区和更快损管。
- 中期常规遭遇应明显轻松，但大型敌人与严重破舱仍需处理。

### QYZ-III / Tier 3
- 大型深海旗舰，建议船员 6–12。
- 最终通关舰：完整制造、医疗、货运、军械、工程与长期远征能力。
- 强冗余供电、排水、氧气和关键控制；关键功能不因单点故障全瘫。
- 充分使用 Home & Harbor DLC 官方武器/设备，但不强制每个 DLC prefab 都上船。
- 可设计 1 个官方系统兼容的无人机/附属艇位；只有在性能和 AI/停靠稳定性通过后才保留。
- 对后期威胁有明显强势体验，同时仍允许严重失误造成损伤或沉没。

## Gate

每艘至少要求：
- G0：精确船文件、官方依赖闭包、版本/hash。
- G1：Dedicated Server / 游戏加载无材料错误。
- G2：真实 Round started。
- G3：实际选船并实例化。
- G5：战役保存 -> 退出 -> 第二进程重载。
- G6：A站出站 -> B站进站/保存重载 -> 再出站；优先 A->B->C。
- G7：重复 StartRound/EndRound 与稳定性。
- G8：进入最终目标组合时重新做精确组合门禁。
- ClientGate：Windows 图形客户端实际驾驶、炮塔、门控、UI、AI 可达性。
- SP1：若达到 heavy vessel 阈值或旗舰判定则必须通过。

视觉美术由用户最终验收；机器不能把功能测试冒充视觉验收。

## 当前进度

- [x] 用户确认三档各造一艘。
- [x] 用户确认 Vanilla + Home & Harbor DLC，0 Workshop 依赖。
- [x] 用户确认整体偏强，以较轻松通关为目标。
- [x] 独立工作分支建立。
- [x] 产品边界、舰级梯度与 Gate 固化。
- [~] 当前 public Vanilla prefab/官方艇数据已云端提取并固化；Home & Harbor DLC 专属艇/部件仍需从持有 DLC 的真实安装补齐。
- [x] QYZ-I 实体布局/船体/系统原型已形成并冻结基础系统版本。
- [x] QYZ-I 真实加载与 round-start（engineering v0，run 48367481146）。
- [ ] 在 QYZ-I 完成 G6/G7/ClientGate 后，从冻结公共模块派生 QYZ-II。
- [ ] 在 T1/T2 已证模块上构建 QYZ-III。
- [ ] 三舰战役门禁与最终客户端验收。

## 当前阻塞

当前不再受 Vanilla 数据或真实 .sub 运行验证阻塞：云端已完成 current-public Dedicated Server 提取、真实加载和 G5。仍缺的是 Home & Harbor DLC 专属资产的持有 DLC 安装证据，以及后续 G6/G7/Windows ClientGate。

## 下一步

Local MCP 恢复后，第一动作不是打开编辑器盲画，而是：
1. 读取当前 public / 本机安装的 Vanilla / Home & Harbor content package 和官方潜艇文件；
2. 提取可复用的官方部件标识、DLC RequiredContentPackages 形式、AI waypoint/供电/对接的实际结构；
3. 生成 QYZ-I 最小可加载原型；
4. 先跑加载/round-start，再继续扩舰体与武器，避免大船完成后才发现底层格式错误。

## 2026-12-10 云端推进

- 当前 public Dedicated Server 内容已可由 DepotDownloader 匿名提取并解析；23 个官方/测试 Player .sub 均成功读取。
- 当前分发内容中的 Mule 与 Orca .sub 的保存版本标记为 1.15.35.0；因此本路线已取消手写 1.15.34.1，改为 public-build/hash 驱动。
- 官方真实 .sub GZip/XML 序列化探针 PASS；下一层正在提取组件->prefab 与接线序列化映射。
- 私人合集 3852311895、B1_FINAL 和本机实时配置均未修改。


## QYZ-I Engineering Prototype Runtime Receipt

Latest clean runtime gate:
- GitHub Actions run: `48367481146`
- Dedicated Server: `1.15.38.1` / `release/dlc-hotfix-1` / revision `3e91b3ac4d`
- QYZ-I compressed SHA256: `571cbb5d10b18599a85388bc697a80a112cd1e381e45a64f58127eccd744dfca`
- Dependencies: `Vanilla` only
- Static Gate: **PASS**
- Server startup: **PASS**
- Submarine selection: **PASS** (ConPTY console renders Chinese as `?? I`; selection changed from Azimuth and round reports the selected submarine)
- Round start: **PASS**
- Round end: **PASS**
- Runtime suspicious submarine-load lines: **none**
- Cargo spawnpoint: present; previous bought-item fallback warnings eliminated

Prototype counts:
- 133 entities
- 54 items
- 4 outer structures
- 19 Hulls
- 35 Gaps
- 21 WayPoints = 19 Path + 1 Human + 1 Cargo
- 30 Wire items

Interpretation:
- QYZ-I has passed the first real G1/G2/G3 engineering milestone: current public Dedicated Server can discover, select, instantiate, start and end a round with the generated submarine.
- This is **not** ClientGate/G5/G6/G7 and is not yet a finished playable ship. Internal physical partitions, doors/hatches, weapon systems, outfitting, AI traversal, campaign save/reload and Windows graphical-client validation remain.


## QYZ-I G5 战役保存/二进程重载闭合

Latest G5 runtime:
- Actions run: `48372718046`
- Commit: `c3e3586059c2a357682ba5af930fe516a82df092`
- Runtime: Barotrauma Dedicated Server `1.15.38.1` / product `1.15.38.1+3e91b3ac4d758e9da3ee394c1cf5c1b063b3cd8f`
- Phase A campaign create/save: **PASS**
- Persisted selected submarine: **乾元 I**
- Persisted content package set: **Vanilla**
- Saved campaign contains `gamesession.xml` + `乾元 I.sub`
- Phase B fresh second-process campaign reload: **PASS**
- Reloaded campaign round start: **PASS**
- Campaign status after reload: **PASS**
- Current location preserved: **Borvo Mensa Habitation Outpost**
- Hard errors: **0**
- Post-reload submarine identity: **乾元 I**
- G5 artifact: `QYZ-I-G5`, artifact ID `16318298869`, zip SHA256 `1f9e5d199addbbe3e565cd87461297d7d0c237efc51f570ce70edd03849cecfd`

Interpretation:
- QYZ-I now has G1/G2/G3 + **G5** real runtime evidence on the current public Windows Dedicated Server.
- The next product gates are G6 station transition, G7 repeated lifecycle/stability, then Windows graphical ClientGate.
- This still does not mean final visuals or Home & Harbor DLC integration are complete.

## QYZ-I 基础系统冻结点（current public build）

Frozen-base runtime:
- Actions run: `48372137196`
- Commit: `8c661c6bf2338bd4714254dd45ebadfaa19df0b3`
- Runtime: Barotrauma Dedicated Server `1.15.38.1`, branch `release/dlc-hotfix-1`, revision `3e91b3ac4d`
- Runtime result: discover/select/start/end **PASS**
- Suspicious submarine-load lines: none
- Previous hidden-container auto-conversion warning: eliminated by explicit `tags="hidden"` on the deliberate loose vent
- Artifact: `QYZ-I-dedicated-smoke`, ID `16317973803`, zip SHA256 `be707999a1b53705344f131db2517336ce356f09e785479f091eb40093e2a69c`

Frozen systems at this point:
- physical 19-room pressure layout with generated internal partitions
- 15 same-deck doors, 7 internal/service hatches plus one plain docking seal hatch
- 8 ladder shafts / connected AI waypoint graph
- Human + Cargo spawn points
- reactor, LIFE/PROP/UTILITY/WEAPON distribution, two batteries, three weapon supercapacitors
- two engines, three ballast pumps, six local detector+sump loops including both external airlocks
- distributed oxygen: 12 vents + one deliberate hidden loose vent
- fabricator, deconstructor, medical fabricator
- EVA/storage layer: 4 suit lockers, 2 oxygen shelves, medical/supply/material/ammo storage
- six independently controlled coilguns, six loaders, six real ammo boxes
- official-style top docking chain and independent bottom repair/EVA exit

This is the reusable QYZ family systems baseline. It does **not** mean ClientGate, G5, G6, G7 or final visual acceptance are complete.


## Owner Design Acceptance Gate

For the current QYZ-I design revision, runtime validation is intentionally paused.

Required sequence:
1. Finish storage-capacity and survivability design changes.
2. Produce a review package for the owner: layout, storage plan, redundancy/flood-control plan, power survival plan, weapon/ammo logistics, and exact expected tradeoffs.
3. Owner explicitly accepts the design.
4. Only after that acceptance may new Dedicated Server / G5 / G6 / G7 / Windows ClientGate runs begin.

Current state: **PHYSICAL_LAYOUT_LOCKED_DLC_FOOTPRINT_PENDING**
Owner acceptance: **NOT YET GIVEN**

Do not treat historical runtime evidence for the previous QYZ-I revision as approval to test the new storage/survivability revision.


## QYZ-I R2 Owner Review Ready

- Review artifact: projects/vanilla_dlc_three_tier_fleet/DESIGN_REVIEW_QYZ-I-R2.md
- Scope: 96-crate dual cargo holds + >=500 fixed storage slots + dual LIFE + 4 batteries + distributed sump + backup navigation + 8-suit EVA/damage-control coverage.
- New QYZ-I build/smoke/G5/schema workflows are manual-only while approval is pending.
- No new Dedicated Server / G5 / G6 / G7 / ClientGate run may start until owner explicitly accepts this design revision.


## Three-Vessel Design Closure

- QYZ-I review blueprint: `blueprints/review/QYZ-I-R2.2.json`
- QYZ-II review blueprint: `blueprints/review/QYZ-II-R1.json`
- QYZ-III review blueprint: `blueprints/review/QYZ-III-R1.json`
- Family logistics/survivability: `LOGISTICS_SURVIVABILITY_FAMILY_SPEC_R1.md`
- Placement matrix: `LOGISTICS_PLACEMENT_MATRIX_R1.md`
- Failure matrix: `FAILURE_SURVIVAL_MATRIX_R1.md`
- Weapons/auxiliary: `WEAPON_AUXILIARY_PLAN_R1.md`
- Chinese signage/alarm standard: `SIGNAGE_ALARM_STANDARD_R1.md`
- Unified owner review: `DESIGN_REVIEW_FAMILY_R1.md`

Current design targets:
- QYZ-I: 120 crates / >=650 storage / 2 cargo zones / dual oxygen / 4 batteries / 2 DC stations.
- QYZ-II: 192 crates / >=1050 storage / 3 cargo zones / dual independent oxygen / 6 batteries / 3 DC stations.
- QYZ-III: 288 crates / >=1600 storage / 4 cargo zones / 3 oxygen sources / 8 batteries / 4 DC stations / one small rescue-repair craft max.

No new runtime validation is authorized before owner acceptance.


## QYZ-OMEGA Ultimate Flagship

Owner requested a fourth vessel that maxes normal-game capability without cheats.

Status: **SYSTEM_DESIGN_COMPLETE_PHYSICAL_DESIGN_PENDING / NO_RUNTIME_TESTS**

- Design review: `DESIGN_REVIEW_QYZ-OMEGA-R1.md`
- Machine-readable review blueprint: `blueprints/review/QYZ-OMEGA-R1.json`
- Game tier/class: Tier 3 / Attack
- Internal role: ultimate non-cheat mobile fortress
- Cargo: 480 crates across 5 independent cargo zones
- Fixed storage: >=2500 slots
- Oxygen sources: 4
- Batteries: 12 in >=6 physical compartments
- Power domains: 6
- Ballast/flood zones: 8
- Damage-control stations: 6
- Control points: 3
- Weapon stations: 16, including 6 heavy/special positions
- Auxiliary craft: max 2 (rescue/repair shuttle + optional compact utility/combat drone)
- Power architecture: conventional reactor + isolated Home & Harbor singularity reactor
- Propulsion: dual main engines + Home & Harbor plasma emergency maneuvering
- Performance soft budget: <=2400 items / <=450 logic; SP1 mandatory
- Non-cheat hard constraints: no infinite power/ammo, indestructible hull, hidden invulnerability, fake cargo, zero-cost systems, or automatic god-kill network.

QYZ-OMEGA is staged only under `pending_owner_review_vessels`; it is not active for implementation or runtime testing until explicit owner acceptance.


## Four-Vessel Physical Layout Closure

Current state: **DESIGN_COMPLETE_OWNER_REVIEW_READY / OWNER_NOT_ACCEPTED**

Physical dimensions:
- QYZ-I: 46.08 × 15.36 m
- QYZ-II: 58.88 × 20.48 m
- QYZ-III: 69.12 × 25.60 m
- QYZ-OMEGA: 112.64 × 25.60 m

Physical blueprints:
- `blueprints/review/QYZ-I-PHYSICAL-R1.json`
- `blueprints/review/QYZ-II-PHYSICAL-R1.json`
- `blueprints/review/QYZ-III-PHYSICAL-R1.json`
- `blueprints/review/QYZ-OMEGA-PHYSICAL-R2.json`

Unified physical review:
- `PHYSICAL_REVIEW_FAMILY_R1.md`

Geometry review:
- QYZ-I room/shaft geometry: PASS
- QYZ-II room/shaft geometry: PASS
- QYZ-III room/shaft geometry: PASS
- QYZ-OMEGA room bounds/overlap check: PASS

QYZ-OMEGA:
- 112.64 × 25.60 m
- 81 physical rooms/corridors/service zones
- 3 vertical routes
- 16 hardpoints
- 4 dock/EVA/aux interfaces
- 480 real-crate target
- 2556 fixed-slot plan using real Vanilla container capacities

No new runtime validation is authorized before explicit owner design acceptance.


## Electrical / Signal Wiring Closure

Current state: **WIRING_COMPLETE_CURRENT_1_15_38_1 / NO_RUNTIME_TESTS**

Design files:
- `ELECTRICAL_WIRING_ARCHITECTURE_R1.md`
- `WIRING_GRAPH_R1.json`
- `DEVICE_ANCHORS_R1.json`

Shared verified wiring patterns retained from the previously runtime-proven QYZ-I engineering prototype:
- reactor `power_out` -> separated junction buses
- battery `power_in/power_out`
- nav `velocity_x_out` -> engine `set_force`
- nav `velocity_y_out` -> ballast pump `set_targetlevel`
- water detector `signal_out` -> local sump `set_active`
- nav `toggle_docking` -> dock `toggle`
- dock `state_out` -> seal hatch `set_state`
- weapon bus -> supercapacitor -> turret
- periscope position/trigger -> turret position/trigger

New family topology:
- QYZ-I: LIFE-A / LIFE-B / PROP / WEAPON
- QYZ-II: LIFE-A / LIFE-B / EMERGENCY / PROP-A / PROP-B / WEAPON
- QYZ-III: COMMAND-LIFE-A / MEDICAL-LIFE-B / UTILITY / PROP-A / PROP-B-EMERGENCY / WEAPON
- QYZ-OMEGA: COMMAND-LIFE-A / MEDICAL-LIFE-B / FORWARD-UTILITY / CORE-ENGINEERING / AFT-PROP / WEAPON-SPECIAL plus low-load EMERGENCY-LIFE spine

QYZ-OMEGA uses:
- conventional reactor as normal source
- isolated singularity source with normally-off source-selection ties
- 12 batteries in six physical groups
- manual normally-off emergency cross-ties
- four independent oxygen feeds
- local autonomous sump loops
- 4 weapon supercapacitor groups
- selectable main/backup nav signal trunks
- no weapon/fabricator/plasma-thruster load on emergency LIFE

Owner supplied the Home & Harbor Items subtree as `Items.zip` (SHA256 `a27ba858fd8df7bef2f2e0ade2b617aa9b1561d5b061b0e7704f2107fe237f47`).

Derived evidence:
- `DLC_ITEM_CONTRACT_HOME_HARBOR_R1.json`

Resolved exact item metadata:
- Singularity Reactor: 10000 max output, exact control/status ports
- 3 stabilizers planned for QYZ-OMEGA; 300 power each, 2 healthy sufficient for full containment
- Plasma Thruster: 1000 power / 1000 max force / rotatable via `position_in`
- Thales Cannon: 25000 power
- Swarm Launcher: 5000 power
- Cutting Laser: 600 power
- Large Torpedo Launcher: 1000 power

Remaining DLC/content inputs are now narrow:
- base Vanilla `unitloaddevice` inherited definition
- Home & Harbor content-package identity / exact RequiredContentPackages serialization.

No new runtime validation is authorized before explicit owner design acceptance.


## Owner-provided DLC Items closure

Source:
- owner upload `Items.zip`
- SHA256: `a27ba858fd8df7bef2f2e0ade2b617aa9b1561d5b061b0e7704f2107fe237f47`

Primary DLC item-data gap is mostly closed.

New derived contract:
- `DLC_ITEM_CONTRACT_HOME_HARBOR_R1.json`

Design corrections applied:
- QYZ-OMEGA Singularity room now explicitly anchors **3 stabilizers**
- Thales receives a dedicated supercapacitor group because its defined load is **25000**
- Plasma thruster vector control explicitly wires `position_in`
- primary DLC device placement envelopes now use measured sprite dimensions

Still no runtime test was triggered.


## Home & Harbor package identity

Official current `DLC/Home & Harbor/SharedSource/filelist.xml` pins:
- package name: **Home & Harbor Expansion**
- Steam AppID: **3714450**
- gameversion: **1.15.38.1**
- ownership check: true
- requires fresh save: true

Remaining primary-data gaps:
1. Vanilla base `unitloaddevice` item definition inherited by the DLC descendant variant.
2. A real official DLC `.sub` root to pin the exact `requiredcontentpackages` serialization string.

These are now narrow metadata inputs, not design blockers.


## Full Home & Harbor archive closure

Owner supplied:
- `Home & Harbor.zip`
- SHA256 `8c671ee55290af0766a0bd6f9c2f5ad086523cc11298ecbbf40bab3e44cb5c6b`

Archive identity:
- Home & Harbor Expansion
- gameversion 1.15.34.1
- modversion 1.28.1.0
- Steam AppID 3714450

Current public reference remains:
- gameversion 1.15.38.1
- modversion 1.29.3.1

Closed from official saved DLC submarines:
- ULD exact Scale/Rect/12-slot serialization
- 12 crates per ULD (DTV: 4 ULD / cargocapacity 48)
- Singularity reactor/stabilizer link topology
- stabilizer relay-powered topology
- plasma thruster dual-supercapacitor topology
- plasma `position_in` vector control
- official heavy-weapon supercapacitor grouping
- external QYZ submarine dependency serialization:
  `Vanilla, Home & Harbor Expansion`

New evidence:
- `DLC_PACKAGE_EVIDENCE_HOME_HARBOR_R1.json`

There is no remaining DLC **geometry/port/package-format** blocker for design.

Only known release-version scalar drift remains:
- current 1.29.3.1 changelog says Sarissa Cutting Laser uses less power than the owner archive release-era definition.
- current public hotfix also changes Singularity automatic-control behavior.

Policy:
- keep geometry/topology locked;
- read current installed prefab scalar values at implementation/release gate;
- do not silently copy stale 1.15.34.1 scalar values into the final .sub.

Runtime testing remains locked until explicit owner design acceptance.


## Final owner design review ready

State: **OWNER_REVIEW_PREVIEW_READY / OMEGA_R3_CARGO_FIT_CORRECTED / NO_RUNTIME_TESTS**

Final review:
- `FINAL_DESIGN_OWNER_REVIEW_R1.md`

Current local DLC receipt:
- `LOCAL_CURRENT_DLC_RECEIPT_1_15_38_1.json`

All known design-time inputs are now closed:
- four physical envelopes/layouts
- cargo/ULD exact serialization
- current 1.15.38.1 DLC scalar values
- current official Knuckleduster wiring reference
- power/signal graph
- device anchors
- dependency serialization
- failure-survival targets

Remaining gate is owner acceptance, not missing design data.
No new runtime tests have been authorized or triggered.


## Final design static gate

Receipt:
- `DESIGN_STATIC_GATE_R1.json`

Result: **PASS**

Validated:
- QYZ-I/II/III/OMEGA dimensions match product target
- all cargo totals match 120 / 192 / 288 / 480
- OMEGA has 16 hardpoints and 2556 planned fixed storage slots
- current local Home & Harbor = 1.15.38.1 / 1.29.3.1
- current Cutting Laser = 400 power
- current Singularity Reactor prefab = 10000 max output
- ULD = 12 crates
- required content packages = `Vanilla, Home & Harbor Expansion`
- OMEGA has 3 singularity stabilizers
- no unresolved `DLC_PENDING`, `CURRENT_VALUE_PENDING`, `READ_AT_RELEASE_GATE`, `PHYSICAL_DESIGN_PENDING`, or `TBD` markers remain in the checked machine design set

This is static design validation only.
Owner acceptance is still required before implementation/runtime validation.


## QYZ-OMEGA in-game owner-review preview

A real Barotrauma `.sub` owner-review file has been generated locally:

- `D:\Steam\steamapps\common\Barotrauma\Submarines\QYZ-OMEGA_OWNER_REVIEW_R3.sub`
- root display name: `乾元·极 [OWNER REVIEW R3]`
- gameversion: 1.15.38.1
- required content: `Vanilla, Home & Harbor Expansion`
- dimensions: 11264 × 2560 = 112.64 × 25.60 m
- cargo: 40 real `descendantunitloaddevice` instances = 480 crates
- hardpoints: 16
- preview entities: 432
- this is an editor/design review artifact, **not runtime accepted**

### R2 -> R3 correction discovered by physical instantiation

The current official ULD is 288 × 224 units.

R2 allocated each 96-crate cargo room only 1536 × 256 units, which cannot physically fit 8 ULDs.

R3 corrects every QYZ-OMEGA cargo room to **2560 × 256 units**:
- 8 × 288 = 2304 occupied width
- 256 units total spare width
- cargo capacity remains 5 × 96 = 480
- hull overall dimensions remain 112.64 × 25.60 m
- main longitudinal corridors remain separate

Authoritative review blueprint is now:
- `blueprints/review/QYZ-OMEGA-PHYSICAL-R3.json`

The previous `DESIGN_STATIC_GATE_R1.json PASS` is superseded for physical-layout acceptance because it predated this real-item cargo-fit correction. No runtime tests were triggered.


## QYZ-OMEGA FULL DESIGN R1

State: **VISUAL_ITERATION_ACTIVE / R1-R4_REJECTED / R5_PENDING_EDITOR_REVIEW / NO_RUNTIME_TESTS**

Local outputs:
- `C:\Users\33086\Desktop\QYZ-OMEGA_FULL_DESIGN_R1.sub`
- `D:\Steam\steamapps\common\Barotrauma\Submarines\QYZ-OMEGA_FULL_DESIGN_R1.sub`

SHA256:
- `a3b25fc5f0627143e373c9ef1c26a0d420eb40a485093226fd5df6fd6b022f2f`

Static receipt:
- `FULL_DESIGN_R1_STATIC_RECEIPT.json`

Full-design counts:
- 79 Hull
- 96 Gap
- 211 WayPoint
- 519 Structure
- 1098 Item
- 379 Wire
- 40 real Home & Harbor ULD = 480 cargo
- 16 actual mounted weapons
- 3 Singularity stabilizers
- 12 batteries
- 8 ballast pumps
- 24 diving-suit lockers
- 12 oxygen shelves
- 24 extinguishers

The former `OWNER_REVIEW_R3` blockout is superseded. The full design uses a stepped/tapered pressure hull, three physical vertical shafts, multiple longitudinal corridor layers, real doors/hatches/ladders, distributed life-support/power/flood-control systems, actual weapons/loaders/control wiring, storage, lighting, signage and DLC/Vanilla decoration.

No Barotrauma runtime, Dedicated Server, campaign, Endgame, or ClientGate was executed. Owner visual review remains the next gate.


## Visual owner-review correction 2026-12-10

Static schema/ID/gate PASS is **not** sufficient to call a submarine design complete.

Direct Barotrauma Submarine Editor screenshots were reviewed for QYZ-OMEGA:

- **FULL DESIGN R1 — REJECTED**
  - looked like an elongated rectangular rack
  - stretched structures produced vertical "chimneys"
  - ULD/cabinet repetition dominated the whole vessel
  - no coherent bow/stern or command/reactor/propulsion hierarchy

- **FULL DESIGN R2 — REJECTED**
  - removed R1 stretching defects
  - 4 main decks were clearer
  - still read as industrial shelving rather than a coherent submarine
  - ballast blocks and ULD blocks remained visually dominant

- **FULL DESIGN R3 — REJECTED**
  - 112.64 m × 30.72 m
  - first version with a real dorsal citadel and continuous keel concept
  - direct screenshot still showed warehouse-like cargo dominance
  - exterior curves remained attached pieces instead of a unified armor envelope

- **FULL DESIGN R4 — REJECTED**
  - official current Knuckleduster exterior shell/decor grammar was reused only for bow/stern structure modules
  - orthogonal deck/shaft wire routing replaced diagonal wire spaghetti
  - bow/stern coherence improved
  - still looked like an armored train/warehouse because cargo was spread through several decks and roof/belly armor repeated too mechanically

- **FULL DESIGN R5 — VISUAL REVIEW PENDING**
  - all 40 ULD moved to one dedicated lower logistics deck
  - upper decks are now battle/command/medical/fabrication/engineering focused
  - smooth continuous top/bottom armor bands replace repeated scalloped armor
  - static integrity PASS only; not owner-approved until direct editor screenshot review

New mandatory gate:
1. generate candidate
2. static integrity PASS
3. **direct full-ship editor screenshot review by assistant**
4. reject/revise until visually coherent
5. owner visual review
6. only after explicit owner acceptance may runtime/campaign testing begin

No R1–R4 artifact is an accepted final design.


## External visual acceptance tooling

State: **QYZ_RENDERER_V0_3_WORKING / VIEWER_WORKING**

Repository:
- `tools/qyz_renderer/qyz_render.py`
- `tools/qyz_renderer/qyz_viewer.py`
- `tools/qyz_renderer/README.md`

The renderer now reads real Vanilla + Home & Harbor sprite atlases and has been calibrated against current official `DAVKnuckleduster.sub`.

New gate:
- static XML consistency alone can never mark a ship design complete.
- generated `.sub` must first pass external real-sprite render review.
- only a visually accepted candidate proceeds to in-game editor/client/runtime acceptance.

### QYZ-OMEGA visual iterations

R1 through R8 were generated and visually reviewed externally.
- R1: rejected — long rectangular warehouse / repeated floor bands.
- R2: rejected — floating-room / disconnected-shell appearance.
- R3: rejected — physically coherent but still rectangular.
- R4: rejected — improved taper, still box-first silhouette.
- R5: rejected — decoration layered on a rectangular pressure body.
- R6: rejected — tapered pressure body improved, still insufficient outer-hull dominance.
- R7: **best current WIP**, but still rejected as final — armor envelope reads better, repetition remains too regular.
- R8: rejected — official bow/stern shell-module transplant did not integrate cleanly at 112 m scale.

Desktop now contains only:
- `QYZ-OMEGA_WIP_VISUAL_R7.sub`
- `QYZ Viewer.bat`

Rejected generated versions are archived under local development storage instead of being presented as finished ships.

No runtime test was performed during these visual iterations.


## QYZ-OMEGA R18 OWNER REVIEW

State: **OWNER_REVIEW_READY / STATIC_MASTER_PASS / NO_RUNTIME_TESTS**

Current owner-review artifact:
- `QYZ-OMEGA_OWNER_REVIEW_R18.sub`
- local desktop and game-submarine-directory copies are identical
- SHA256 `82314f301a8479587f9768d70993b751ebb9c58458c48750e1667abe76cbee9d`
- physical envelope **103.69 m × 16.80 m**
- Tier 3 Attack, 8–16 crew
- Vanilla + Home & Harbor Expansion

Static evidence:
- `evidence/QYZ_OMEGA_R18_MASTER_RECEIPT.json`
- scope-aware ID/reference integrity PASS
- all main-sub and linked-turret wires exactly two endpoints
- 40 ULD / 480 cargo
- >=2556 known fixed storage
- 16 actual weapons
- conventional + Singularity reactor architecture
- 12 batteries / 4 O2 / 2 large engines + plasma
- 24 suits / 12 O2 shelves / 24 extinguishers
- 4 docking interfaces
- manual mutually exclusive main/backup helm failover
- central AI graph connected to both mother-hull ends
- no custom-core invulnerability

Owner-review note:
- `OWNER_REVIEW_QYZ-OMEGA-R18.md`

**Runtime remains blocked until explicit owner acceptance.**
The official >80 m Endgame warning is expected for this 103.69 m flagship; Endgame Fit is not yet tested and is not claimed.
