# B0 与 Barotraumatic 的原生事件对照

**决策：不改变 B0 首发。** 一次顺利开局、正常读档或 Actions job 为绿，不等于战役后续事件、电控释放、客户端显示或私域工坊分发已通过。

| 对照 | 关闭观察插件的 Windows 战役 | 自然采样；不是完整航行 | 定向触发官方事件 |
| --- | --- | --- | --- |
| B0 原样，船 Bastion F 1.06 | 冻结种子 `QYZ-FLEETPAIR-01` 新开，独立第二进程重载同一 121,233 字节存档；两段各观察 20 秒，无硬错，均退出0 | `QYZ-BT-ABYSS1/2` 各观察35秒，早期观察器未检出焦点目标，不代表覆盖全部 | 不人为生成物种 |
| B0 + 官方 BT 1.0.282 | 同船/种子，重载本组合自己新写的同一 121,372 字节存档；两段无硬错，均退出0。未将一套组合的存档交给另一套读取 | 两任务各观察35秒；分别看到52/59个早期观察器可见的原生事件实例，不含四个焦点ID | 两轮的 `watcher-0-0` 均绑定到 `2518816103/Events/randommissionevents.xml`，应1、实际0，游戏明确报缺 `Watcherold`。早期控制台 `swarm-1-1` 只能证明 **同名ID执行**，同名碰撞使 `Charybdisdol` 原节点未命中，不给它运行结论 |
| Linux 诊断初轮 | 未跑独立双进程战役复测 | 原生专服启动，伪终端留有36个未回答的光标位置询问，Lua 观察器未到 READY；不算已测 | 不算已测。已改用仓库已有 Linux 专服验证器的同类光标答复方法 |

[证据工作流第一轮](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48079847787)，源 `6cdf07542cb7af54a74adc8d9e734a227f4a8c44`。详见 [固定工件回执](INITIAL_RECEIPTS.json)：记录运行/任务/工件编号、ZIP digest、同档 SHA、逐轮统计、物种计数和正式原文件。用 [归档脚本](archive_native_receipts.py) 从精确 ZIP 重建，不提交运行器存档、第三方 XML 或临时恢复层。

冻结 B0 profile SHA-256 `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`。对照只在 LuaCs 前添加公开 `2518816103`，保留其它相对顺序；BT manifest `3944394b418542b6ce805ce50d9e735cec468b5b96f79cd661792be591e5d7db`，正式任务事件 XML `289ce8313d0e6f81773240f3acb15d7ea2357949a42b0089c848892b677694cf`。后续独立实验只从作者旧官方包 `2831987252` 的六个固定资产重建单个真实 `Watcherold`，不换原事件、不同名物种、不启整个历史包、不上传其资产。其它缺供目标仍是独立风险。

新探针在游戏已经注册的事件树中以文件、确切 XML 下标路径、物种三重确认原节点，再执行原控制台同一原生 `CreateInstance` 和 `ActivateEvent`；不手工创建角色。自然、定向、静态分列；同一实例的预创建、事件释放、真正运行角色分列。两任务没有接入客户端，也不判定击杀、奖励、动态难度或长期稳定性。参见官方 [EventSet](https://github.com/FakeFishGames/Barotrauma/blob/master/Barotrauma/BarotraumaShared/SharedSource/Events/EventSet.cs)、[DebugConsole](https://github.com/FakeFishGames/Barotrauma/blob/master/Barotrauma/BarotraumaShared/SharedSource/DebugConsole.cs) 和 [EventManager](https://github.com/FakeFishGames/Barotrauma/blob/master/Barotrauma/BarotraumaShared/SharedSource/Events/EventManager.cs)。
