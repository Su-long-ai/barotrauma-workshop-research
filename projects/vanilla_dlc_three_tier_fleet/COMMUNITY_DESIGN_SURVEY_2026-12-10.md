# QYZ 三档舰系社区优秀设计广搜 · 2026-12-10

状态：RESEARCH_COMPLETE / DESIGN_INPUT

目标：不是复制社区船，而是从高评价、高订阅、长期单人/战役口碑和官方艇中抽取可验证的设计模式，分别服务 QYZ-I / II / III。

## 样本选择原则

优先：
- Steam Workshop 高评价/高订阅，且有持续更新或长期口碑；
- Reddit / Steam 讨论里反复被玩家推荐用于 campaign、solo+bots；
- 有明确舰系演进逻辑的作者；
- 设计说明里能看到 AI、物流、电网、损管、货运、性能取舍。

不优先：
- 纯 meme 船；
- 必须靠复杂脚本/大量 Mod 才成立的设计；
- 只靠几十门炮、无限电、无敌墙实现“强”的船；
- 很华丽但 bot 无法使用、路径复杂或长期维护成本高的船。

---

# Tier 1 参考

## C.S.S. Palestar
- 小型、紧凑、强化指挥舱和底部结构。
- 作者明确表示 Palestar / Palestar II 是为 solo campaign 和 bots 做的。
- 价值：T1 不需要复杂系统，只要关键区够安全、动线短、AI 不迷路。

QYZ-I：
- 保留中央核心安全区；
- 舰艏牺牲缓冲舱；
- 少层级、少奇怪梯井；
- AI waypoint 与维修可达性优先于装饰。

## M-65 Marlin
- T1 战斗/护航路线，3–7 人，紧凑舰体。
- 证明 T1 也可以“功能完整而不巨大”。

QYZ-I：
- 关键功能全给，不人为阉割 Fabrication / Medical / Damage Control；
- 尺寸增长只服务货运与生存，不服务空房间。

## Krait AT-I
- 从已有 T1 演化而来，增加专用医疗、更大货运、改善驾驶视野与防御覆盖。
- 价值：升级不是无脑放大，而是修复实际使用痛点。

QYZ-I：
- 每次设计迭代优先修“跑得远/拿得到/修得动/活得下来”。

## Bunyip / 小编制 solo 设计
- 紧凑、应急电源、足够整局使用的储物、共享弹药逻辑。
- 价值：少人舰应把高频控制集中，减少船员往返。

QYZ-I：
- 高频材料、医疗、工具集中在安全中央带；
- 备用导航靠近工程控制；
- 不把所有补给放两端。

## Vanilla Camel
- T1 官方运输艇本身已有非常高的货运取向。
- 价值：早期大货运并非玩法禁区，但必须为防护和盲区补偿。

QYZ-I：
- 当前家族规范已把这一思路进一步提高到 **120-crate**，明确作为强力囤货设计；
- 用双货舱、防淹和较好火力弥补运输型大空间的弱点。

---

# Tier 2 参考

## BlackFangV / BlackFangV2
- 高评价 T2 小编制 Scout。
- V2 明确重做电力，加入完整医疗/制造、应急潜水服/工具、底部气闸，并把压载改为 A/B 两舱。
- 价值：T2 的提升重点是“冗余完整化”，而不是简单加尺寸。

QYZ-II：
- 目标 4–8 人，但 2–3 人 + bots 也能维持核心系统；
- 至少双压载区/更细分压载；
- 上下双 EVA / docking；
- emergency kits 物理分散；
- 电网从 T1 的 LIFE-A/B 进一步升级为左右/前后故障隔离。

## C.S.S. Palestar II
- T2 通过增加第三层并扩展压载，把上层空间释放给功能区。
- 价值：舰体层数增加应解决空间/损管问题，而不是让走路变长。

QYZ-II：
- 从 T1 的横向塞满转为更合理的 3 层结构；
- 压载下沉，生活/制造/指挥集中在上两层；
- 梯井数量控制，至少两条独立垂直交通路径。

## M-86 Black Shark
- T2 多用途战斗艇，强调生存、扩大生产/研究功能。
- 价值：T2 应从“有功能”升级到“完整功能分区”。

QYZ-II：
- 独立医疗、独立制造、独立工程控制、军械与货运拆分；
- 维修备件在前后各有缓存。

## Vanilla Humpback
- 玩家社区长期把它当 T2 Attack 强势基准：速度、火力和完整制造很强，但旧反应堆需要电池补峰值。
- 价值：强舰不能只看最大功率，要看瞬时负载和备用电池。

QYZ-II：
- 更大的电池/超级电容缓冲；
- 武器峰值继续隔离 LIFE；
- propulsion 与 weapon 瞬时峰值不可同时把核心系统拉黑。

## Vanilla Orca 2
- 社区常把它视为优秀 general-purpose T2；上下出入口、每层潜水服和完整制造是典型优点。
- 价值：实际舒服来自“关键设备就在需要的位置”。

QYZ-II：
- 每层都有就近 EVA / suit / damage-control；
- 上下出口不共享唯一通道。

## R-29 路线
- 社区喜欢它的货运赚钱能力，即使纯战斗 meta 不如 Humpback。
- 价值：战役强度不仅是杀怪，经济与货运本身能让 campaign 更轻松。

QYZ-II：
- 当前家族规范进一步提升到 **192 crates**；
- 保持强火力，但不牺牲赚钱/囤货能力。

---

# Tier 3 参考

## Malachite
- Workshop 超大体量标杆之一：约 1,340 ratings、7 万级 current subscribers。
- 作为 Mobile Outpost，把大量功能、生活、物流和战斗都塞入一艘舰。
- 优点：真正的“移动基地”体验。
- 风险：复杂度、实体数量、维护/性能成本都极高。

QYZ-III：
- 学“移动基地分区”和长期远征能力；
- **不学**巨量自动化、过多 gimmick、过度实体堆积；
- 目标仍是少人+AI 可维护。

## Anaconda
- 约 220 ratings、近 2 万 current subscribers。
- 两艘 shuttle、弹药/货物电梯、三种 reactor mode、故障语音、HUD、诱饵、应急加速。
- 优点：大型舰的物流和态势感知很成熟。
- 风险：两艘 shuttle + 多套模式会明显增加操作和维护复杂度。

QYZ-III：
- 学 cargo/ammo vertical logistics；
- 学 failure annunciation / 状态集中显示；
- 学 emergency boost 的“短时能力”思想；
- 初版只保留 **1 个真正实用的附属艇/无人机接口**，不一开始就上两艘；
- 反应堆模式最多保持“正常 / 应急”两种，不做三四种复杂模式。

## J.O.S.U.N 2.0
- 设计目标就是“比 Winterhalter 更好操作、更高性能，同时保持 near-vanilla”。
- 价值：旗舰不是越复杂越高级；操作效率和 performance 本身就是高级。

QYZ-III：
- 任何高级系统必须证明它减少操作或提高生存；
- 不为展示逻辑电路而增加逻辑电路；
- 控制台集中，但关键控制仍有本地人工 fallback。

## Iron Guard II AT-III
- 128 ratings、约 1 万 subscribers。
- 高等级安全取向：24 crates、5–10 人、无人机、前向鱼雷、运动探测显示、武器切换、安全锁、ballast flora cutoff。
- 价值：旗舰需要 threat awareness、远程重火力和关键区安全。

QYZ-III：
- 舰桥加入简单可靠的威胁方向/破舱/火灾报警；
- 医疗和军械可有权限/安全门，但不影响 bots 常规修理；
- 远程重武器作为“解决大型目标”的工具，而不是满船自动炮。

## Vermilion Hope AT-III
- 101 ratings、4,600+ subscribers。
- 双强度墙、bot friendly、无人机 + bathyscaphe、12 点运动探测。
- 价值：大舰同样能做到 bot-friendly；局部加强比全舰无脑加甲更合理。

QYZ-III：
- Citadel 和舰艏/反应堆区域局部双层强化；
- 附属艇必须不破坏 bot waypoint；
- 12点方向威胁概念可简化为 8方向报警，减少 logic 数量。

## NIDHOGGR Dreadnought
- 122 ratings、9,000+ subscribers。
- 76×21m，3–8 玩家，作者公开约 1000–1100 components；大规模武装但组件量仍有约束。
- 价值：即使是 dreadnought，也可以明确 component budget。
- 风险：10 门自动近防 + 多重导弹/轨道炮显著偏自动化和 OP。

QYZ-III：
- 重新下调之前“2600 item”软预算思路：
  - **目标 <= 1600–1900 items**
  - **logic <= 300–350**
  - 只有确实能提升生存/物流的实体才加；
- 不复制 10 自动炮近防网；
- 可以有少量自动报警/诱饵，不自动完成整个战斗。

## M-108 Leviathan
- 158 ratings，69×20m，4–12 人的 T3 战斗舰。
- 价值：T3 不必做成 15+ 人大船；4–12 人区间仍可实现大型战斗平台。

QYZ-III：
- 目标 crew 6–12；
- 核心操作 4–6 人可完成，其余 bots 负责维修/炮位；
- 不因为“大”就要求十几个人同时在线。

## Vanilla Berilia
- 官方 T3 Transport，96 crates，双 airlock + 双 docking，多个状态/声呐站，Junction 分成两组。
- 价值：
  - 大货舱；
  - 双上下出入口；
  - 分组配电；
  - 辅助监控站。
- 风险：大体积会增加维护负担，官方历史上也多次修 waypoint。

QYZ-III：
- 192+ crates 但拆成至少 4 个独立货区；
- 上下 docking + EVA；
- 配电按前/后或左右独立；
- waypoint 数量和梯井比 Berilia 更谨慎。

## Vanilla Winterhalter
- 分散 junction、研究站、高速 Scout。
- 价值：关键配电不集中在一个电气室，单点爆炸不会清空全部电网。
- 风险：脆弱 research module/airlock 是典型教训。

QYZ-III：
- 配电分散；
- 所有附加模块仍必须使用主舰标准防护，不做“玻璃外挂弱舱”。

## Vanilla Kastrull
- T3 Attack + gun drone，证明一个附属战斗艇确实有战术价值。
- 但开放压载/低抗淹也是著名弱点。

QYZ-III：
- 允许 1 个附属艇；
- 不采用开放式压载；
- 附属艇不是主舰火力/生存的必要单点。

---

# 高评价样本的共同规律

1. **AI 友好比复杂自动化更重要**
   - Iroh Modernized、Palestar、BlackFang、Community Curated 都反复强调 waypoint/bot。
2. **分舱和物理冗余比“墙血量拉高”更可靠**
   - 三段压载、A/B ballast、分散 pump、电池、配电。
3. **大船最容易失败在物流和通勤**
   - Anaconda 的 cargo/ammo elevator、Berilia 的分区监控，本质都在解决大船距离问题。
4. **优秀旗舰都有集中态势感知，但不等于全自动**
   - Motion detector、HUD、状态面板、语音报警很常见。
5. **附属艇有价值，但数量越多维护成本越高**
   - Kastrull 1 drone 很清晰；Anaconda 2 shuttle 功能强但复杂。
6. **真正单人友好的设计会把高频功能靠近核心区**
   - 不是靠自动化替代玩家，而是减少无意义跑腿。
7. **性能是设计的一部分**
   - J.O.S.U.N 2.0 明确把 better performance/easier operation 作为卖点；
   - NIDHOGGR 公开 component count 说明大型舰也应该有预算。
8. **舰系演进应继承操作习惯**
   - Palestar I/II、M-65/M-86/M-108 都体现“同族逐级扩展”。

---

# QYZ 三档修订后的产品设计

## QYZ-I / Tier 1
角色：**高生存囤货型攻击远征舰**

- 2–5 人
- **120 crates**（刻意强于官方 T1，满足大量扫货）
- **>=650** 固定储物 slots
- 20 左右水密舱
- 3 ballast
- 双 LIFE
- 4 batteries
- 6 常规炮位
- 主/备 nav
- 上下 EVA
- 艏牺牲缓冲区
- 核心 Citadel
- 所有关键干舱局部 sump
- 不配附属艇
- 目标：小编制、短动线、极高容错

## QYZ-II / Tier 2
角色：**大型远征巡洋舰**

- 4–8 人，2–3 人 + bots 仍可运行
- **192 crates**
- **>=1050** 固定储物 slots
- 三层主体
- 4–5 ballast zones
- 两条完全独立垂直交通路径
- 双 LIFE + 更彻底的前/后电网隔离
- 备用 nav + 备用工程控制
- 7–10 weapon stations
- 至少 2 个高价值重武器位
- 上下 docking/EVA
- 前后独立 damage-control stations
- 可预留 1 个附属艇位，但初版默认不上艇
- 目标：开始具备旗舰式系统，但仍保持少人可管理

## QYZ-III / Tier 3
角色：**最终通关移动基地/深海旗舰**

- 6–12 人
- **288 crates**，拆成 4 个独立 cargo zones
- **>=1600** 固定储物 slots
- 4 层左右，但主人员动线最多 3 层；最底层主要压载/军械/辅助系统
- 6+ flooding zones / ballast & bilge groups
- 主/应急 LIFE 完全隔离
- 前后/左右分区配电
- 主动力失效后仍有 emergency steering + oxygen + drainage
- 10–12 weapon stations，而不是 20–50
- 普通火力负责持续覆盖，DLC 重武器负责大型目标
- 简化态势中心：破舱、火灾、敌情方向、主电源状态
- 1 个真正有价值的附属艇/无人机接口
- 上下 docking + 独立 EVA
- 局部双层/间隙防护，重点保护 Citadel / Reactor / Bridge / Medbay
- **目标 <= 1600–1900 items，logic <= 300–350**
- 目标：像 Mobile Outpost，但操作和性能接近 J.O.S.U.N 的理念，而不是 Malachite 式无限堆系统

---

# 明确拒绝吸收的常见“高端船坏习惯”

- 10+ 自动炮组成几乎无死角挂机防御；
- 复杂 reactor 多模式但玩家实际只用一个；
- 需要读几十页手册才能正常开船；
- 内部列车/电梯成为唯一通道；
- bot 无法使用的特殊门、磁力水幕、怪异梯井；
- 单一巨大 ballast；
- 全部 junction / batteries / ammo 集中一个舱；
- 2–3 艘附属艇把主舰变成维护地狱；
- 通过 hidden indestructible / infinite power 实现强度；
- 装饰实体和逻辑实体无限堆叠。

QYZ 的目标是“强而省心”，不是“复杂本身就是高级”。
