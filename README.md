# QYZ Barotrauma 中文战役合集

面向简体中文玩家、对齐当前支持版本 Barotrauma 1.15.34.1 的大型全面一键合集与持续兼容研究。候选发现不限池；正式组合坚持少而精、replacement-first、低维护，不以 Mod 数量增长作为目标，但高价值大型 Mod 不会因为当前包数预算被机械淘汰。

> **先看 STATUS.md。** 这里是唯一项目总入口；不要从旧报告、旧 PR 或历史分支猜当前状态。

## 一分钟入口

| 你想找…… | 从这里开始 |
|---|---|
| 整个 Steam 合集现在能订阅开玩吗？ | [首发与实际订阅目录回读、整组开局/重载与未过项目](docs/preplay/collection/README.md) |
| 首个通过双平台专服验收的版本，是否能装？ | [中文探索版：证据及玩家电脑试装状态](docs/preplay/world-first/README.md) |
| 历史大型一键包、如何选择旧舰队 | [中文安装说明](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/README_CN.md) · [下载一键 ZIP](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/QYZ_Barotrauma_OneClick_1.15.34.1.zip?raw=1) |
| 哪些已验证、哪些还没过 | [项目状态与阻塞](STATUS.md) · [35 项主配置与 36 项八舰配置的精确审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/one_click_exact_audit_2026-12-08/README_CN.md) |
| 新合集怎么筛、旧内容去哪了 | [游玩前准入与路线吸收](docs/preplay/PREPLAY_INTAKE.md)（两套待验配置，不是发布） · [按 Mod 查历史验收](docs/preplay/HISTORICAL_ACCEPTANCE.md) |
| 哪条路线在做什么 | [路线索引](docs/ROUTE_INDEX.md) · [机器可读状态](STATUS.json) |
| 如何用这套仓库协作 | [事实源指南](docs/REPOSITORY_GUIDE.md) · [协作流程](docs/WORKFLOW_STANDARD.md) · [Agent 指令](AGENTS.md) · [路线状态模板](docs/templates/ROUTE_STATE_TEMPLATE.md) |
| 要找历史分支和旧工作流 | [全仓资料、分支和旧 CI 怎么找](docs/governance/README.md) · [冻结的全分支索引](docs/governance/INDEX.md) · [工作流收敛清单](docs/BRANCH_RECONCILIATION.md) |

[私人 Steam 合集](https://steamcommunity.com/sharedfiles/filedetails/?id=3852311895)是可订阅目录，不等于游戏同时启用全部条目。**现在可以订阅全部：同一私人合集的 B0 已实际回读为 23 项（17 公开、6 私有），其中启用 21 项、2 项仅作依赖。等游戏装齐，再加载同版原生预设并应用，不要“启用全部”。Bastion F、D-15 和原版 Azimuth 的专服开局/同档重载已有分层证据，玩家 GUI 未实测。**

## 分支说明

- main：默认入口、当前 B1 产品目标/机器门禁和已合并证据的治理事实源；历史 integration/release 分支保留旧证据与发布快照。
- integration/cloud-continuation-2026-12-08：跨路线集成和全局兼容门禁。
- release/one-click-2026-12-08：历史 35/36 项一键 ZIP、支持包与当时清单；不要用来重建当前 23 项工坊合集。

main 与 integration 已分叉。完成历史文件映射前，不得强制重置、整分支合并或批量删除工作流。

## 仓库原则

- 当前状态只认 STATUS.md / STATUS.json。
- 每条路线只维护一个当前 STATE.md。
- 静态、编译、服务器启动、round-start、客户端、可视化和性能是独立门禁。
- 所有晋级结论必须匹配当前游戏版本、Mod 版本和 profile hash。
- 历史证据归档而不是删除；私人合集与用户实时配置不得擅自改变。
