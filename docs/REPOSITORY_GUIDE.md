# 仓库结构与事实源指南

## 目标

让任何人能快速回答五个问题：现在可用什么、哪些内容已验证、哪些还不能用、证据在哪里、下一步做什么。

## 60 秒获取项目状态

1. 打开 [STATUS.md](../STATUS.md)，看一句话结论、权威入口和未验收项；程序读 [STATUS.json](../STATUS.json)。
2. 装机看[发布说明](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/README_CN.md)；核对两个实际启用的配置看[精确审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/one_click_exact_audit_2026-12-08/README_CN.md)。
3. 判断某个跨路线组合能否晋级，看[集成状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/integration/cloud-continuation-2026-12-08/projects/cloud_integration_2026-12-08/STATUS.md)及其门禁证据，不去发布分支猜集成进度。
4. 找路线当前结论，按[路线索引](ROUTE_INDEX.md)打开唯一的 STATE.md。要找旧证据时再去[历史差异盘点](BRANCH_RECONCILIATION.md)。

## 分支现状与边界

| 分支 | 作用 | 规则 |
|---|---|---|
| main | 默认入口、早期研究基线、历史工作流 | 当前不是最新发布内容的唯一事实源 |
| integration/cloud-continuation-2026-12-08 | 当前跨路线集成 | 负责组合、冲突、门禁和晋级 |
| release/one-click-2026-12-08 | 当前一键发布快照 | 负责交付 ZIP、配置、支持包、清单 |

main 与 integration 分叉，禁止直接重置 main、强制合并发布分支或批量删除工作流。各分支的相对关系、证据与旧工作流处置见[分支差异与收敛清单](BRANCH_RECONCILIATION.md)。

## 目录职责

| 目录 | 唯一职责 |
|---|---|
| 根目录 STATUS.md / STATUS.json | 全局当前状态，唯一总入口 |
| docs/ | 仓库规则、路线索引、协作流程和可复用模板 |
| data/ | 候选池、原始元数据、依赖和决策数据 |
| docs/templates/ | 路线状态模板等可复用文档模板 |
| projects/ | 按路线组织的研究工作区；每条路线维护自己的 STATE.md |
| global_compat/ | 跨路线组合、生成配置、冲突与门禁证据 |
| release/ | 可交付 ZIP、配置、安装工具、清单和本地支持包 |
| scripts/ | 可复现分析、构建、安装、验证脚本 |
| .github/workflows/ | 自动化验证入口 |
| archive/ | 已退役但有追溯价值的材料；只归档，不随意删除 |

第三方 Workshop Mod 包不进入仓库；保留元数据、文件清单、哈希、补丁和我们自行制作的支持内容。

## 候选数量的口径

以下数字属于不同层级：

- 1,488：早期双榜 Top 1000 合并的受限候选池。
- 7,033：后续 unrestricted 研究状态中记录的广泛发现快照。
- 154：旧研究目录中的公开 Workshop ID，不等于本次首发。
- 166 → 168：同一私人合集整理前的两次历史快照；后一次包含 154 个公开项、14 个自有项。真实首发的订阅数、启用数与独立回读应从[当前发布页](preplay/collection/README.md)读取。

不得把候选发现数、清单数和 Steam 实际成员数统称为“当前 Mod 数”。一键发布的实际启用内容以发布配置为准。

**候选池不再是产品边界。** 可以继续从全 Workshop/社区发现更好的候选，但 canonical B1 采用 replacement-first / low-churn：发现更好的 Mod 时优先替换现有低收益或高维护项，而不是继续把默认组合做大。当前产品规模由 `PRODUCT_EXECUTION_PLAN.json` 和 Product Progress gate 作为软预算监控；真正高价值的大型 Mod 可以通过 `HIGH_VALUE_LARGE_MOD` 例外突破预算，规则见 `docs/governance/LARGE_MOD_CURATION.md`。

## 证据等级

所有结论都必须注明对象、版本和环境：

1. METADATA：简介、作者声明、Workshop 页面信息。
2. STATIC：XML、文件清单、依赖、ID/Override、文本键、脚本源码审计。
3. BUILD：编译、补丁构建、安装包构建。
4. SERVER_START：Dedicated Server 成功加载。
5. ROUND_START：实际进入 round，不能用进程启动代替。
6. CLIENT：Windows 客户端实际启动和加载。
7. GAMEPLAY：新战役、可玩场景、交互、存档和重载。
8. VISUAL：UI、中文、船体/武器/事件等可见效果。
9. PERFORMANCE：明确机器、场景、时长和对照组的测量。

每条 PASS 必须关联当前精确 profile hash。profile 变化后，旧运行时证据自动变为 STALE，不能继续用于晋级。

## 状态词

- READY：当前层级可用。
- PASS：某一项明确测试通过。
- BLOCKED：被具体条件阻塞。
- PENDING：还没测或缺少证据。
- OPTIONAL：保留但不默认启用。
- EXPERIMENTAL：隔离实验。
- HOLD：暂缓，保留原因。
- FAIL：已证实失败。

不要把 READY、PASS、OPTIONAL 混为一谈。

## 三个容易混淆的层级

- 私人 Steam 合集是可订阅目录，可能同时列出默认、可选、隔离、暂缓项和支持包。
- 实际默认启用内容看发布分支的精确配置 XML；开启八舰配置是另一套独立的 profile。
- 路线内部 MAIN 与全局组合 READY 各自只覆盖指定对象，都不能替代精确发布配置的验收。实际数字、测试状态和证据集中在[项目总状态](../STATUS.md)。

## 冲突处理

当两个文件给出不同结论时，按以下顺序检查：

- 文件所在分支和提交 SHA；
- 更新时间；
- 对应游戏 / Mod / Workshop 版本；
- profile SHA256；
- 测试类型；
- 是否在后续内容变化后重新运行。

若无法证明哪个更新且适用，状态应降为 PENDING 或 BLOCKED，并创建明确的复核任务，不要静默覆盖。
