# B0 原生 T.S.M 敌对内容：受控正例与自然出航边界

Barotrauma 1.15.34.1。B0 原始 XML SHA-256 `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`，15 个公开 Workshop 包、6 个自有支持包，未追加 AA、BT 或其他内容。只附脱敏结构化证据，不分发第三方工坊文件或原始存档。未改作者代码、玩家游戏配置、订阅或合集。

## 已证：原包敌体与击杀目标状态

[受控 Windows 专服证据](B0_CONTROLLED_TSM_EVIDENCE.json) · [原始日志](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48081996639/job/147532279928) · [原始产物](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48081996639/artifacts/16175339988)。

1. 从 B0 的实际初始战役选择原生 T.S.M `tsmmission_origin4`。用原航段的 LevelData 调用原生 GameSession.StartRound，回读 `LocationConnection` 类型、所选航段与实际运行。这是受控连接航段，不是冒充真人正常出港。
2. 真正运行中存在 `Monster` 任务，初始状态 0；确认了一个原任务生成的活 Cyborgworm（本轮 ID 5127、生命 10,000），并非探针调用生成命令。之后只受控清除此目标，活目标由一变为零、同一任务状态由 0 到 1。没有观察到敌人与测试船员之间的实际伤害事件，因此只证明敌体和击杀目标状态，不称玩家打赢了战斗。
3. 原生结束后专服正常退出 0；独立进程匹配并重载同一 121,266 字节存档（SHA-256 `dfc7fc29bb5082adabb9eed1c67a00c806bb762567dc4cd20bacb02636f4198b`），然后退出 0。两次材料错误均为空。重载后该任务未处于活动状态，所以**没有证明战斗状态存续**。

## 未证：自然航程、任务结算与奖励

[B0 和 B0+AA 的自然出航对照](NATIVE_NO_CLIENT_COUNTEREXAMPLE.json) · [原始双臂 Actions](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48080133852)。

- 纯无客户端专服上，B0 的 `tsmmission_origin4` 和只加 AA 的 `scp_killpsimosses` 均在真实初始战役解锁、选中，返回 `LeaveLocation`。两臂随后在无存活连接玩家的回装旧档路径出现 `Level transition already running`，均未开始下一场，不能归咎于某一个模组。AA 不是首版条件。
- 受控正例清除后仍观测到 `Completed=false`；正常出局日志只有回合结束，未证付款、奖励、声望变化或完成存档。`State=1` 是目标门槛，不是奖励到账。
- [MonsterMission 的目标门槛](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaShared/SharedSource/Events/Missions/MonsterMission.cs#L395-L455) 与 [Mission.End 的结算逻辑](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaShared/SharedSource/Events/Missions/Mission.cs#L830-L863) 是不同门槛。 [管理员 EndGame](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaServer/ServerSource/Networking/GameServer.cs#L3436-L3500) 的缺省行动不是推进位置并保存。 [实际多人战役转场](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaServer/ServerSource/GameSession/GameModes/MultiPlayerCampaign.cs#L387-L482) 需要一个已入局且存活的连接客户端才走保存成功路径。下一次应在独立合法客户端正常接受任务、出港、交战、撤离，记录奖励及重载后状态；不伪造玩家，不写奖励值或完成标志。

**决定：**B0 已实证包含真实敌对目标，不必先加 AA 或 BT。不能把此次结果当成所有 T.S.M 任务、客户端实玩或长期战役结算通过；本页不改变当前发布。

## 复验入口

受控脚本提交 `5bbeed50681fb5f6d05921000837f8c968e1975c`；自然对照提交 `44e57d97b33902a99223a8f53c71d73f31aa3354`。两份结构化收据记录配置、任务、代码和原始产物 SHA。先核对输入与原始运行身份，再逐项比较敌体、任务状态与存档，而非只看工作流颜色。

