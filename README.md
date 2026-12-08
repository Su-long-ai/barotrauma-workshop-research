# QYZ Barotrauma 中文战役合集

面向简体中文玩家的 Barotrauma 1.15.34.1 一键开箱配置与持续兼容研究。

> **先看 STATUS.md。** 这里是唯一项目总入口；不要从旧报告、旧 PR 或历史分支猜当前状态。

## 一分钟入口

- [当前项目状态](STATUS.md) — 当前发布、Steam 私人合集、全局门禁、阻塞和下一步。
- [机器可读状态](STATUS.json) — 供脚本、agent 和自动化快速读取。
- [路线状态索引](docs/ROUTE_INDEX.md) — 舰队、军工、敌对生态、世界、QOL、中文、性能。
- [仓库结构与事实源规则](docs/REPOSITORY_GUIDE.md) — 哪个分支/文件才是当前事实。
- [协作与留痕规范](docs/WORKFLOW_STANDARD.md) — 新 agent 的统一工作方式。
- [分支与工作流收敛清单](docs/BRANCH_RECONCILIATION.md) — main 与 release 的差异、77 个旧工作流的逐项处置规则。
- [Agent 指令](AGENTS.md) — 所有 agent 开始工作前必须遵循。\n- [路线状态模板](docs/templates/ROUTE_STATE_TEMPLATE.md) — 新路线或接手路线的统一状态格式。

## 当前交付物

当前一键发布快照位于 [release/one-click-2026-12-08](https://github.com/Su-long-ai/barotrauma-workshop-research/tree/release/one-click-2026-12-08)，中文安装说明见 [README_CN.md](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/README_CN.md)。

私人 Steam 合集：[QYZ Barotrauma 中文战役合集 V1.1](https://steamcommunity.com/sharedfiles/filedetails/?id=3852311895)。合集必须保持 Private，除非用户明确授权改变。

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
