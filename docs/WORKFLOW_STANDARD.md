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
