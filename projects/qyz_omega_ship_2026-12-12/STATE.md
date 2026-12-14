# QYZ-OMEGA 自制旗舰路线状态

## 当前结论

**SERVER / LOGIC READY — GRAPHICAL OWNER ACCEPTANCE PENDING**

当前精确候选为 **乾元·极 [R38 RUNTIME]**，目标 Barotrauma **1.15.38.1**。

- 精确文件：`runtime/QYZ_OMEGA_R38_RUNTIME/QYZ-OMEGA_RUNTIME_R38.sub`
- SHA-256：`b606ad7c9c0eed70e36faefe9e407c3a6e40f1da672869e981f664a15141c28d`
- Required content：Vanilla + Home & Harbor Expansion
- 当前没有已证明的 R38 船体逻辑缺陷，因此**不生成 R39**。
- 本路线不修改 Steam 合集、可见性或玩家主游戏实时配置。

## R38 已闭合的核心 Gate

### 1. Release/static integrity — PASS

机器证据：`evidence/cloud/latest/R38_RELEASE_STATIC_RESULT.json`

- 精确 SHA / 船名一致。
- entity ID 唯一，引用 wire 完整。
- R34 冷启动供电修复、R36 跨甲板/舱口几何修复、R37 推进供电修复全部保留。
- R38 九套新增应急排水泵/水位传感器拓扑完整。

### 2. 奇点冷却 90 秒 — PASS

机器证据：`evidence/private_runtime/R38_COOLING_90S_PASS.json`

- t5 / t30 / t60 / t90 冷却水均稳定约 93.55%。
- 三个 singularity stabilizer 全程 condition=100。
- 未再出现 R33 的冷启动 0V 冷却失效。

### 3. 全舱高水位排水 — PASS

机器证据：`evidence/private_runtime/R38_DRAINAGE_90S_PASS.json`

- D1–D4 共 20 个主舱注水回归。
- t30 / t60 / t90 平均水位约 4.20%，最大约 4.83%。
- 0 个舱室高于 10%。
- 相比注水初态总水量下降约 85.36%。

### 4. 推进 / 正反车 — PASS

机器证据：`evidence/private_runtime/R38_MOBILITY_PASS.json`

- 三台水平推进器均有真实 Force/Voltage。
- 前进 +100 与倒车 -100 均得到真实速度响应。
- R37 修复的 legacy main engine 供电在 R38 保持有效。

### 5. 武器压力 — 16 / 16 PASS

机器证据：`evidence/private_runtime/R38_WEAPON_16OF16_PASS.json`

- 16 个武器 Turret 组件全部供电。
- 16 / 16 均记录到实际开火。
- 氧气保持正常。
- plasma propulsion 不混入武器计数。

### 6. 原生 AI 跨甲板维修 — PASS

机器证据：`evidence/private_runtime/R38_AI_CROSSDECK_PASS.json`

环境：Windows DedicatedServer 1.15.38.1 + LuaCs + 本机正版 Home & Harbor。

- D1 Command / Medical Z3 外壳 section 4 制造真实破口。
- 初始 damage=28，leak=true，gap=0.0583333。
- 使用服务器原生生成的 3 名 bot，不人工构造角色状态机。
- 3 个 FixLeaks 命令成功下发。
- 机械师 Chuck Ashley 跨甲板到达 D1。
- **12 秒内 damage 28 -> 0，gap 0.0583333 -> 0，leak -> false**。
- 服务端真实日志：
  - `Created gap (ID 8664, section: 4) on wall 1320`
  - `Chuck Ashley equipped 焊接工具`
  - `Outer wall repaired by Chuck Ashley`
  - `Removing gap (ID 8664, section: 4) from wall 1320`

### 7. Campaign 创建 / 保存 / 干净重载 — PASS

机器证据：`evidence/private_runtime/R38_CAMPAIGN_SAVE_RELOAD_PASS.json`

- multiplayer campaign 创建并保存。
- 专服进程退出后重新启动。
- `Campaign loaded!` 成功。
- save 中潜艇 identity 仍为精确 R38。
- 当前地点与地图状态成功恢复。

### 8. Production campaign A -> B -> restart -> B -> C — PASS

机器证据：`evidence/private_runtime/R38_G6_CAMPAIGN_TRANSITION_PASS.json`

固定 seed：`QYZG6V1-01`。使用真实 Lidgren 网络客户端以及游戏生产 `ManageCampaign / ManageRound` 路径。

Phase 1：
- A current index = 17。
- 选择 B index = 20。
- 网络 witness = `NATURAL_SERVER_CHARACTER`。
- 真实 `LeaveLocation` 转场成功，leaving sub 为精确 R38。
- 旅行 round 成功。
- 真实 `ProgressToNextLocation` 到达 B。
- B outpost round 成功。
- 持久化 save 的 current index = 20。
- `location_progressed=true`，`selected_destination_reached=true`。
- hard errors = 0。

Phase 2：
- DedicatedServer **干净重启**。
- `Campaign loaded!`。
- 从 B index=20 正确恢复。
- 选择下一站 C index=24。
- 网络 witness 再次为 `NATURAL_SERVER_CHARACTER`。
- 真实 B -> C `LeaveLocation` 成功，leaving sub 为精确 R38。
- B -> C travel round 成功。
- hard errors = 0。

最终 G6 `pass=true`，wrapper exit code=0。

## 历史缺陷闭合

- R33：真实运行证明冷启动时 coolant makeup pump 与 stabilizers 0V；R34 通过预充超级电容供电闭合。
- R30：旧两人工 spawn bot harness 会在梯子状态卡住；R36/R37/R38 均已用服务器原生 bot 真实维修方法闭合。
- R37：全舱排水发现 9 个 D2–D4 舱室缺直接排水；R38 新增 9 套应急排水系统后 20 舱 90 秒回归通过。
- R36：legacy main engine 0V；R37 重接主引擎电源总线后恢复，R38 继承并通过机动回归。

## 云端与 DLC

GitHub-hosted public runner 对 Home & Harbor App 3714450 的匿名 SteamCMD 仍返回 `No subscription`。这只是公共云许可限制，**已不再是产品 blocker**：

- 精确 DLC 动态验证已在私有/本机正版 Home & Harbor 环境完成。
- 付费 DLC 字节未提交到公开仓库。
- GitHub 继续承担 exact static / topology / release regression。

## 剩余项

服务器端和逻辑端核心验收已经闭合。剩余的是独立的**图形客户端 / 视觉 / 实际驾驶主观验收**；按项目约定由 owner 自行查看。

在没有新的可复现产品缺陷前：
- 保持 R38。
- 不递增 R39。
- 不把旧 harness 问题误判为船体缺陷。

## Extreme hardening after R38 READY

R38 remains the last **fully runtime-validated SERVER / LOGIC READY** baseline.

Compound-disaster testing beyond the original single-axis gates exposed a real recovery-envelope limit under simultaneous flooding + breach + AI damage control + sustained weapon/propulsion load. This does not invalidate the existing R38 gates, but it does justify a separate hardening track.

### R39 — emergency suit stocking (experimental)

- Adds 16 combat diving suits + oxygen tanks to existing diving-suit lockers.
- Deterministic static gate PASS; no power/path entities changed.
- Runtime audits proved the suits exist and are accessible, but did **not** prove automatic native-AI retrieval/equip during the extreme event.
- Therefore R39 is not promoted over R38.

### R40 — mid-deck suit redistribution (experimental)

- Keeps the same 16 suits; moves six stocked lockers from D1/D5 into D2/D3/D4 AI-path-adjacent positions.
- Static gate PASS; moved lockers are about 26–136 units from nearby path waypoints.
- The official AI diving-gear flow does not recursively acquire diving gear merely to reach diving gear, so path-adjacent placement is a plausible way to break the emergency-access deadlock.
- Exact R40 runtime validation is still required before promotion.

Promotion rule: **R38 stays the product baseline until R40 proves native AI gear acquisition + improved compound-disaster recovery + no regression of cooling, drainage, mobility, weapons, AI repair, save/reload, and G6 campaign transition.**
### R41 — measured severe-breach drain redundancy (experimental)

R41 is built from exact R40 and is not promoted yet.

- Exact candidate SHA-256: `135519312fc1873c89262280fe0ffb37d39ee3d1fe171d713c3889b3ba2593d1`.
- A sustained 95% D1 Z1 outside-wall breach overwhelms one original small pump by ~30 s.
- Two independently powered original pumps slow flooding but still rise to ~81.4% water at t60.
- Three independently powered original pumps keep the same sustained 95% breach bounded: t30 ~7.58%, t45 ~9.85%, t60 ~6.77%, final ~6.32%.
- All pumps remain original `descendantsmallpump` units with MaxFlow=120 and PowerConsumption=100; no prefab performance values are increased.
- R41 therefore adds two extra original pumps to each D1 Z1-Z5 main compartment, raising each critical compartment from one to three pumps.
- Two new drain distributors use previously free FAST DISTRIBUTOR outputs 5 and 6; output 7 remains spare.
- Static release gate PASS. Exact R41 severe-breach native-AI runtime gate is now **PASS**: a 95% D1 Z1 outside-wall breach peaked at only 7.26% water, all three pumps delivered ~374 total flow at t5, and a server-native mechanic repaired damage 133 -> 0 in 12.5 s with all six bots alive. Evidence: `evidence/private_runtime/R41_SEVERE_BREACH_AI_PASS.json`. Core R41 regressions are still required before promotion.

The earlier catastrophic all-weapons compound runs are not used as product evidence: the unaimed continuous-fire harness created dozens of unintended hull gaps and repeatedly self-damaged the submarine. Clean compound flooding without that harness recovered successfully through t90.