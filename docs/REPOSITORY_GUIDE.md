# 仓库结构与事实源指南

## 目标

让任何人能快速回答五个问题：现在可用什么、哪些内容已验证、哪些还不能用、证据在哪里、下一步做什么。

## 60 秒获取项目状态

1. 打开根目录 STATUS.md，看一句话结论、权威分支和全局阻塞。
2. 需要程序读取时打开 STATUS.json。
3. 需要知道实际安装内容时，切到 release/one-click-2026-12-08，阅读 release/steam-ready-v1/README_CN.md 和 RELEASE_SUMMARY_V1.json。
4. 需要知道组合能否晋级时，阅读 integration/cloud-continuation-2026-12-08 的项目 STATUS，以及 global_compat/results/GLOBAL_STATIC_AUDIT_V1.md。
5. 需要路线细节时，按 docs/ROUTE_INDEX.md 跳转到对应路线 STATE.md。

## 分支现状与边界

| 分支 | 作用 | 规则 |
|---|---|---|
| main | 默认入口、早期研究基线、历史工作流 | 当前不是最新发布内容的唯一事实源 |
| integration/cloud-continuation-2026-12-08 | 当前跨路线集成 | 负责组合、冲突、门禁和晋级 |
| release/one-click-2026-12-08 | 当前一键发布快照 | 负责交付 ZIP、配置、支持包、清单 |

main 与 integration 分叉：main 相对 integration 有 106 个独有提交，integration 相对 main 有 535 个独有提交。main 有 77 个独有文件，release 有 809 个独有文件；发布分支比 integration 多 2 个提交且没有落后提交。

因此当前采取“先立入口、后做历史映射”的策略。禁止直接重置 main、强制合并整条 release 或批量删除工作流。旧分支的独有工作流必须逐项判定：仍使用、已被替代、仅历史留痕、待迁移。

## 目录职责

| 目录 | 唯一职责 |
|---|---|
| 根目录 STATUS.md / STATUS.json | 全局当前状态，唯一总入口 |
| docs/ | 仓库规则、路线索引、协作流程 |
| data/ | 候选池、原始元数据、依赖和决策数据 |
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
- 154：当前发布清单中的公开 Workshop ID。
- 166：Steam 私人合集实际成员，其中额外 12 项为所有者自制私人支持包。

不得把候选发现数、清单数和 Steam 实际成员数统称为“当前 Mod 数”。一键发布的实际启用内容以发布配置为准。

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

## 激活层级与状态词

除 PASS / BLOCKED 等验证状态外，所有路线必须区分三种激活层级：

- ROUTE_MAIN：本路线优先组合，不代表进入发布默认配置。
- RELEASE_DEFAULT：实际存在于当前发布 profile XML。
- GLOBAL_READY：指定全局组合的全部必需门禁均通过，且证据 hash 匹配当前 profile。

不得把路线 MAIN 自动复制成 RELEASE_DEFAULT，也不得把发布包中出现自动解释为 GLOBAL_READY。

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

## 当前发布的快速理解

当前一键包目标为 Barotrauma 1.15.34.1，默认配置摘要记录 35 个条目（Vanilla 1 + 26 个 Workshop 项目 + 8 个本地支持包），默认舰队 7 艘；DTV-N 在 Workshop 下载后生成第 8 艘本地中文包。私人 Steam 合集 3852311895 保持 Private，实际 166 项，154 项公开清单全部存在。

发布 README 对默认世界、军工、AI、QOL、性能与可选内容有详细说明。请以发布分支文件为准，不要从旧的 17/18 项发布说明推断当前内容。

## 冲突处理

当两个文件给出不同结论时，按以下顺序检查：

- 文件所在分支和提交 SHA；
- 更新时间；
- 对应游戏 / Mod / Workshop 版本；
- profile SHA256；
- 测试类型；
- 是否在后续内容变化后重新运行。

若无法证明哪个更新且适用，状态应降为 PENDING 或 BLOCKED，并创建明确的复核任务，不要静默覆盖。
