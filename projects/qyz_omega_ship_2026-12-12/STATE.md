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

R33 是当前唯一继续验证的自制船候选，但尚未达到 READY。静态结构 Gate 已 PASS；真实专服的 R33 round-start、冷却长期稳定和跨甲板 AI 完成维修仍需精确证据。

## Completed this round

- R29：三条 D1-D5 主竖井改为官方几何风格的连续梯子。
- R30：12 个主竖井舱口加入运动探测 + 4 秒保持自动开舱逻辑。
- R31：针对奇点稳定器冷却水被压载体积稀释的问题做隔离实验。
- R32：12 个竖井传感器居中，近场检测框固定为 200×320。
- R33：恢复 DAV 冷却连接和 37632 初始冷却水；专用补水泵从 120 提升到 240 flow，三个稳定器仍各 50 flow。
- 已把 R33 精确船体、云端探针、静态 Gate 和本机既有证据迁入本路线。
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

### Local R30 AI sandbox

- 证据：`evidence/local/R30_AI_SANDBOX_RESULT_SANITIZED.txt`。
- 状态：**FAIL**，但确认梯子/舱口交互子问题已部分闭合；维修目标仍未完成。
- 该证据只适用于 R30，不可替 R33 背书。

### Local R33 probe attempt

- 证据：`evidence/local/R33_V3_SANDBOX_REPORT.json`。
- 专服与 round-start 成功，但 V3 探针未产出结果；因此标记 **PENDING / probe-invalid**，不是船体 FAIL。

## Blockers

1. R33 需要真实 Dedicated Server round-start 证据。
2. R33 冷却回路需要至少 90 秒持续验证，三个 stabilizer 不得再次掉 condition。
3. AI 跨甲板维修需要新的 R33 精确测试；R30 的 90 秒 FAIL 不能忽略。
4. 图形客户端/视觉与实际驾驶仍是独立 Gate，GitHub Actions 不能替代。

## Next actions

1. GitHub Actions 安装当前 SteamCMD Dedicated Server 1026340，验证云端是否带 Home & Harbor。
2. 若 DLC 可用，真实加载 R33 进入 sandbox round，并通过 LuaCs 最小冷却探针跑 90 秒。
3. 冷却 PASS 后，将跨甲板 AI 修复探针迁入云端，定位最后的竖井/舱口停滞点。
4. 只在发现精确船体缺陷时产生 R34；不为测试脚本问题递增船体版本。

## Changed files

- `runtime/QYZ_OMEGA_R33_RUNTIME/`：R33 精确 runtime 包。
- `scripts/validate_r33.py`：R33 静态精确 Gate。
- `scripts/prepare_cloud_runtime.py`：GitHub runner 专服配置准备。
- `scripts/run_cloud_round.py`：真实 Windows Dedicated Server sandbox runner。
- `probes/QYZ_OMEGA_AI_CLOUD_PROBE/`：最小冷却长期探针。
- `evidence/local/`：已清理本机路径后的原始/机器证据。
- `.github/workflows/qyz_omega_ship_cloud.yml`：云端持续验证入口。
