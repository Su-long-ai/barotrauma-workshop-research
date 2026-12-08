# 协作、留痕与交接规范

## 每个 Agent 的标准启动流程

1. 读取根目录 STATUS.md 和 STATUS.json。
2. 确认自己当前所在分支及 HEAD SHA。
3. 阅读 docs/ROUTE_INDEX.md，确认路线边界。
4. 阅读本路线唯一的 STATE.md。
5. 检查 STATE.md 引用的证据文件是否与当前版本和 profile hash 匹配。
6. 只执行本路线的工作；需要跨路线改动时先提交接口或兼容发现，不擅自替其他路线改变决策。

不要重复扫描已关闭的发现阶段，不要把旧历史报告当作最新事实。

## 路线状态文件模板

每条路线只维护一个当前 STATE.md，创建时复制 docs/templates/ROUTE_STATE_TEMPLATE.md，结构固定为：

### Scope
目标、游戏版本、路线边界、当前分支和基线 SHA。

### Current decision
MAIN / OPTIONAL / EXPERIMENTAL / HOLD，以及原因。

### Completed this round
本轮完成的具体分析、修复、构建或测试。

### Evidence
测试类别、目标版本、profile hash、环境、结果、证据路径。

### Blockers
阻塞项、影响范围、解除条件、责任路线。

### Next actions
可直接执行的下一步，按价值和依赖排序。

### Changed files
文件路径、用途、提交 SHA。

## 命名规范

- 当前路线状态：STATE.md 或 STATUS.md，只保留一个当前文件。
- 不可变轮次报告：ROUND_XX_YYYY-MM-DD.md。
- 机器结果：RESULT.json；同目录 README 或 STATE 说明生成方式。
- 配置：PROFILE_<NAME>_V<MAJOR>.xml；配置 hash 写入验证结果。
- 原始数据保留原始来源和采集时间；派生数据注明输入与脚本版本。
- 不使用 FINAL、FINAL2、LATEST_NEW 等含糊命名；“当前”由索引指向，不靠文件名猜测。

## 分支和 PR

- 一条独立路线一个 agent 分支，命名建议：agent/<route>-YYYY-MM-DD。
- 跨路线集成只进入 integration 分支；发布只从明确通过门禁的集成快照产生。
- PR 标题建议：[FLEET]、[MILITARY]、[WORLD]、[HOSTILE]、[QOL]、[LOCALIZATION]、[PERFORMANCE]、[GLOBAL]、[GOVERNANCE]。
- PR 必须写明基线分支 / SHA、变更文件、状态变化、测试类型、精确 profile hash、阻塞和回滚方式。
- 不允许用一个巨型 PR 混合多个路线的无关变更。
- 仅文档整理可以单独提交；涉及内容晋级的 PR 必须附实际证据。

## 状态晋级规则

- 静态审计通过只能标记 STATIC PASS。
- 编译成功只能标记 BUILD PASS。
- 服务端启动成功不能写成 ROUND_START PASS。
- round-start 成功不能写成 Windows CLIENT PASS。
- 客户端进入游戏不能自动证明中文 UI、存档重载和性能通过。
- profile XML、依赖、顺序或包版本变化后，关联 runtime evidence 必须重新比对 hash；不匹配就标 STALE。
- 只有全部必需门禁与当前 hash 匹配，才允许把组合标记 READY。


## 全局 Mod 登记与统一专服 Gate

所有路线的新候选、状态变化和发布晋级必须同步维护 [全局 Mod 登记表](governance/GLOBAL_MOD_REGISTRY.csv)。旧的候选表、路线 CSV、PREPLAY_CANDIDATE_STATUS.csv 和分支内决策表继续作为来源证据，但不再单独承担“当前全局状态”职责。

登记表规则：

- 新候选在开始昂贵测试前先登记；已有历史候选由各路线逐步导入，`EvidenceImportState=IMPORT_PENDING` 表示“证据尚未映射”，不等于“从未测试”。
- Workshop 包、私人 support、订阅依赖都使用稳定 `RegistryId`；私人 support 不公开私人 Workshop ID。
- `ReleaseRole` 只描述当前唯一私人合集成员关系；`ResearchState` 描述路线研究结论；`PromotionState` 描述是否正在晋级。三者不能互相代替。
- 所有专服验收统一使用 [G0-G8 Dedicated-server acceptance gates](governance/SERVER_ACCEPTANCE_GATES.md)。
- **G6 进站/出站** 对世界、任务、敌对、战役、玩家潜艇的新默认晋级是强制项：至少完成“出站 -> 航行回合 -> 下一站进站 -> 保存/重载 -> 再次出站并进入下一航行回合”；发布候选优先完成 A->B、B->C 两次连续转换。
- `PromotionState=PROMOTE` 时，`RequiredServerGates` 中的每个 Gate 都必须是 PASS_EXACT / PASS_PROFILE / NOT_REQUIRED；NOT_REQUIRED 必须有适用性理由。需要图形客户端的候选还必须通过 ClientGate。
- 任何 Workshop payload/profile/order 变化先标记受影响的 Gate 为 STALE，再按最小充分范围复测；禁止因为一个文件变化就把整个路线从零重做。

机器校验：`python scripts/validate_global_mod_registry.py`。CI 工作流：`.github/workflows/global-mod-registry-gate.yml`。

## 每轮结束时的最小交接

更新路线 STATE.md，并在 PR 描述中给出：

- 当前状态；
- 本轮产出；
- 证据链接；
- 尚未通过的门禁；
- 下一位接手者可以直接执行的第一步。

不要只写“已完成审计”“继续研究”这类不可执行摘要。

## 仓库总状态更新责任

- 路线 Agent：只更新自己的路线 STATE.md 和证据。
- Integration owner：汇总路线状态、更新 global_compat、根 STATUS.md / STATUS.json。
- Release owner：更新发布 README、RELEASE_SUMMARY、清单、包校验和发布状态。
- 不同角色不得同时覆盖同一份全局状态文件；通过 PR 合并。


## 快速更新和回读

1. 路线新成果先更新同一份 STATE.md，写清对象、状态、证据、阻塞与下一步；历史文件不当作当前入口。
2. 只要路线迁移、证据路径改变或发布 profile 变化，就在对应 PR 检查 [STATUS.md](../STATUS.md)、[STATUS.json](../STATUS.json) 的导航和 [路线索引](ROUTE_INDEX.md)；不改状态时只链接现有事实源，不重复汇报快照。
3. 发布 profile 真变更时同时更新发布侧精确报告/摘要与默认分支的 exact_profiles 索引；报告必须对应新 XML 和 SHA-256。尚未重跑的门禁如实写未运行、PENDING 或 STALE。
4. PR 通过 Repository Governance 时，表示导航可访问、索引与所引用精确报告一致。它不会执行游戏/安装器、访问 Steam 或代替人工判断。
5. 本地预检（在能读取远端跟踪引用的完整 clone 中）：先运行 `git fetch origin`，再运行 `python scripts/validate_repo_status.py` 与 `python -m unittest discover -s scripts/tests -p test_validate_repo_status.py`。检查失败先修引用或更新证据，不能改标签来绕过校验。
