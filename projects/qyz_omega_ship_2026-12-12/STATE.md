# QYZ-OMEGA 自制旗舰路线状态

## Scope

- 目标：把自制 Tier 3 攻击型旗舰 **乾元·极 / QYZ-OMEGA** 收敛到可用于战役的稳定版本。
- 目标游戏版本：Barotrauma **1.15.38.1**。
- 当前路线分支：`agent/qyz-omega-2026-12-12`。
- 基线：`main@f39f0df`。
- 当前精确船体：`QYZ-OMEGA_RUNTIME_R33.sub`，SHA-256 `89a0a6eea98477851ce1299d388d71ce2ee9693757cd3636847d7410537741f3`。
- 本路线不修改 Steam 合集、可见性或玩家实时配置。

## Current decision

**EXPERIMENTAL / PENDING runtime closure.**

R33 是当前唯一继续验证的自制船候选，但尚未达到 READY。GitHub 上的精确静态 Gate 与深层图/电路 Gate 均已 PASS；真实专服的 R33 冷却长期稳定和跨甲板 AI 完成维修仍需带 Home & Harbor 许可的环境证据。

## Completed this round

- R29：三条 D1-D5 主竖井改为官方几何风格的连续梯子。
- R30：12 个主竖井舱口加入运动探测 + 4 秒保持自动开舱逻辑。
- R31：针对奇点稳定器冷却水被压载体积稀释的问题做隔离实验。
- R32：12 个竖井传感器居中，近场检测框固定为 200×320。
- R33：恢复 DAV 冷却连接和 37632 初始冷却水；专用补水泵从 120 提升到 240 flow，三个稳定器仍各 50 flow。
- 已把 R33 精确船体、云端探针、静态 Gate 和本机既有证据迁入本路线。
- GitHub Actions run #48995615236：Exact static PASS + Deep path/circuit PASS + Critical systems/power PASS，三层云端 Gate 全绿。
- Deep Gate 证明 299 个 Path waypoint 为单一连通分量；三条主梯井各绑定 9 个 waypoint；12 套 MotionSensor→4s OR→自动舱口 set_state 电路全部完整。
- Deep Gate 同时确认冷却静态流量为 150 demand / 240 makeup（+90 裕量），以及 4 制氧机、28 泵、3 引擎、12 电池、9 超级电容、2 导航终端、17 Turret 组件的关键系统冗余。
- Systems Gate 确认 228 条 power wire 全为双端有效连接；所有关键设备都位于供电图内，并形成两套独立供电域：174 节点常规反应堆域 + 41 节点奇点反应堆域。推进 / 制氧 / 排水 / Turret 负载均跨两域分布。
- 唯一静态 warning：超级电容 ID 705 有 power_in 但没有 power_out；当前只视为未使用/冗余储能候选，不据此改船。
- GitHub 匿名 Steam 环境可安装 Dedicated Server 1026340 与 LuaCs，但 Home & Harbor App 3714450 返回 No subscription；因此公共 runner 的精确 DLC 动态 Gate 标记为 BLOCKED_BY_CLOUD_LICENSE，而不是 R33 FAIL。
- 本机 R30 sandbox 证明：AI 能规划跨甲板路径、梯子可交互并真实攀爬、舱门可被 AI 打开；但 90 秒内仍未完成目标 D1 破口维修，故该轮为 FAIL。
- 同一 R30 轮次发现冷却水持续下降，60 秒时三个奇点稳定器已损坏到 0 condition，因此 R31-R33 的冷却修复是必要后续，不把 R30 AI 行为扩写为 R33 PASS。

## Evidence

### R33 static exact gate

- 对象：R33 SHA-256 `89a0a6eea98477851ce1299d388d71ce2ee9693757cd3636847d7410537741f3`
- 环境：Python gzip/XML exact artifact check。
- 结果：**STATIC PASS**。
- 已验证：
  - gameversion 1.15.38.1；
  - Required content = Vanilla + Home & Harbor Expansion；
  - 3 个 singularity stabilizer，各 50 MaxFlow；
  - 冷却 Hull 初始 water=37632；
  - 专用 makeup pump MaxFlow=240；
  - 12 个竖井近场传感器均 200×320、0.05s 更新、居中；
  - 3 条连续主梯井存在；
  - DAV coolant gap 1141 已恢复。
- 机器证据：`evidence/cloud/latest/STATIC_RESULT.json`。

### GitHub R33 deep cloud gate

- Workflow run：`48995290806`。
- 状态：**PASS**。
- 299 个 Path waypoint：单一连通分量 `[299]`，无坏 waypoint/gap/ladder 引用。
- 三条主 D1-D5 梯井：每条 9 个绑定 waypoint、4 个楼层 gap waypoint。
- 12 套竖井电路：MotionSensor → 4 秒 OR → `descendanthatchwbuttons.set_state` 全部完整，引用 wire 均为双端连接。
- 冷却静态裕量：三个 stabilizer 共 150 flow，makeup pump 240 flow，余量 90；37632 初始冷却水与 DAV gap 1141 均存在。
- 关键冗余：4 制氧机 / 28 泵 / 3 引擎 / 12 电池 / 9 超级电容 / 2 导航终端 / 17 炮塔。
- 稳定证据：`evidence/cloud/R33_CLOUD_GATE_SUMMARY.json`、`evidence/cloud/latest/STATIC_RESULT.json`、`DEEP_STATIC_RESULT.json`、`SYSTEMS_STATIC_RESULT.json`。

### GitHub public-runner dynamic limitation

- Dedicated Server 1026340：PASS。
- LuaCs Workshop 2559634234：PASS。
- Home & Harbor App 3714450：SteamCMD 返回 `No subscription`。
- 因此公共 GitHub-hosted runner 不能合法取得付费 DLC；精确 R33 runtime 冷却/AI 动态验证不能在该环境宣称 PASS 或 FAIL。
- 证据：`evidence/cloud/HOME_HARBOR_ANON_LIMITATION.json`。

### Local R26 weapon/power stress baseline

- 证据：`evidence/local/R26_WEAPON_STRESS_SUMMARY.json`。
- 状态：**PASS（版本限定）**。检测 16 个武器 Turret；7 个区域同时注水并持续触发武器，至少 6 个 Turret 实例记录到实际 shots；最低氧气由 99.982% 到 t25 的 99.894%。
- 不能扩写为“16 门全部成功开火”，也不能替 R33 背书；它只是未改武器主线的旧版动态基线。

### Local R30 AI sandbox

- 证据：`evidence/local/R30_AI_SANDBOX_RESULT_SANITIZED.txt`。
- 状态：**FAIL**，但确认梯子/舱口交互子问题已部分闭合；维修目标仍未完成。
- 该证据只适用于 R30，不可替 R33 背书。

### Local R33 probe attempt

- 证据：`evidence/local/R33_V3_SANDBOX_REPORT.json`。
- 专服与 round-start 成功，但 V3 探针未产出结果；因此标记 **PENDING / probe-invalid**，不是船体 FAIL。

## Blockers

1. R33 冷却回路仍需在拥有 Home & Harbor 许可的真实运行环境中做至少 90 秒持续验证，三个 stabilizer 不得再次掉 condition。
2. AI 跨甲板维修仍需新的 R33 精确动态测试；R30 的 90 秒 FAIL 不能忽略。
3. 公共 GitHub-hosted runner 因 Home & Harbor `No subscription` 无法承担上述两个 DLC 精确动态 Gate。
4. 图形客户端/视觉与实际驾驶仍是独立 Gate，GitHub Actions 不能替代。

## Next actions

1. GitHub push 持续运行 exact static + deep path/circuit Gate，作为 R33 及后续 R34+ 的云端回归基线。
2. 下一次获得带 Home & Harbor 许可的运行环境时，优先跑 90 秒冷却 probe，再跑 R33 跨甲板维修 probe。
3. 只在动态证据定位到精确船体缺陷时产生 R34；不为测试脚本或云授权问题递增船体版本。
4. 冷却与跨甲板 AI 均 PASS 后，再进入图形客户端、实际驾驶、武器压力、全舱排水和存档航程的最终回归。

## Changed files

- `runtime/QYZ_OMEGA_R33_RUNTIME/`：R33 精确 runtime 包。
- `scripts/validate_r33.py`：R33 静态精确 Gate。
- `scripts/prepare_cloud_runtime.py`：GitHub runner 专服配置准备。
- `scripts/run_cloud_round.py`：真实 Windows Dedicated Server sandbox runner。
- `probes/QYZ_OMEGA_AI_CLOUD_PROBE/`：最小冷却长期探针。
- `evidence/local/`：已清理本机路径后的原始/机器证据。
- `.github/workflows/qyz_omega_ship_cloud.yml`：云端持续验证入口。
