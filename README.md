# QYZ Barotrauma 中文战役合集

面向简体中文玩家的 Barotrauma 1.15.34.1 一键开箱配置与持续兼容研究。

> **先看 STATUS.md。** 这里是唯一项目总入口；不要从旧报告、旧 PR 或历史分支猜当前状态。

## 一分钟入口

| 你想找…… | 从这里开始 |
|---|---|
| 整个 Steam 合集现在能订阅开玩吗？ | [168 个实际成员的处置、同一整组的开局/重载与未过项目](docs/preplay/collection/README.md) |
| 首个通过双平台专服验收的版本，是否能装？ | [中文探索版：证据及玩家电脑试装状态](docs/preplay/world-first/README.md) |
| 历史大型一键包、如何选择旧舰队 | [中文安装说明](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/README_CN.md) · [下载一键 ZIP](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/QYZ_Barotrauma_OneClick_1.15.34.1.zip?raw=1) |
| 哪些已验证、哪些还没过 | [项目状态与阻塞](STATUS.md) · [35 项主配置与 36 项八舰配置的精确审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/one_click_exact_audit_2026-12-08/README_CN.md) |
| 新合集怎么筛、旧内容去哪了 | [游玩前准入与路线吸收](docs/preplay/PREPLAY_INTAKE.md)（两套待验配置，不是发布） · [按 Mod 查历史验收](docs/preplay/HISTORICAL_ACCEPTANCE.md) |
| 哪条路线在做什么 | [路线索引](docs/ROUTE_INDEX.md) · [机器可读状态](STATUS.json) |
| 如何用这套仓库协作 | [事实源指南](docs/REPOSITORY_GUIDE.md) · [协作流程](docs/WORKFLOW_STANDARD.md) · [Agent 指令](AGENTS.md) · [路线状态模板](docs/templates/ROUTE_STATE_TEMPLATE.md) |
| 要找历史分支和旧工作流 | [全仓资料、分支和旧 CI 怎么找](docs/governance/README.md) · [冻结的全分支索引](docs/governance/INDEX.md) · [工作流收敛清单](docs/BRANCH_RECONCILIATION.md) |

[私人 Steam 合集](https://steamcommunity.com/sharedfiles/filedetails/?id=3852311895)是可订阅目录，不等于游戏同时启用全部条目。**现有 168 个订阅目录成员，已测世界基线只需其中 11 个并仅启用 9 个；这不等于 168 个的整体已通过。中文探索版已过双平台专服与最终文件的本机只读预检，私发安装包不是 Steam 合集。四份自有汉化的工坊实物已核实；原生九项启用顺序与运行证据仍单列。旧 35/36 大型包未取得同级验收。**

## 分支说明

- main：默认入口、历史研究基线和治理规范；目前不是最新发布内容的唯一事实源。
- integration/cloud-continuation-2026-12-08：跨路线集成和全局兼容门禁。
- release/one-click-2026-12-08：当前一键包、配置、中文支持和 Steam 清单。

main 与 integration 已分叉。完成历史文件映射前，不得强制重置、整分支合并或批量删除工作流。

## 仓库原则

- 当前状态只认 STATUS.md / STATUS.json。
- 每条路线只维护一个当前 STATE.md。
- 静态、编译、服务器启动、round-start、客户端、可视化和性能是独立门禁。
- 所有晋级结论必须匹配当前游戏版本、Mod 版本和 profile hash。
- 历史证据归档而不是删除；私人合集与用户实时配置不得擅自改变。
