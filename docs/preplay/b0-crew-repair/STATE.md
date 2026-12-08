# B0 两舰船员修理

## Scope

Barotrauma 1.15.34.1，已发 B0 的 Bastion F 1.06 与 [LRSS] D-15歼星舰；只在 GitHub 托管 Windows 专服，以当前 15 公开 + 6 自制支持源进行独立验证。主线基点 `e502e895de2c247b66a4a9f3aefc027d731d8dec`。[B0 首发证据](../collection/B0-server-evidence.json) 与本实验互为补充，不改已发 B0、合集、Steam 或玩家设备。

## Current decision

- **两艘当前组合真开局 PASS。** Kubek 公开内容是已复验的 193 文件树；其余 20 个包及固定的 Windows 模拟加载配置、官方二进制，均和首次验收一致。
- **D-15 按原档独立重载 PASS。** 两次实际无损确认为 D-15 本舰并正常退出。同轮 Bastion 只做新档，旧首发与其他复验的重载证据单列。
- **船员维修 NOT_RUN。** 观察器在首个设备查询时把 Lua 表当成了函数；两船都没生成诊断机器人，没注入损伤，没有实际维修样本。AI-off 本身确实正常；这不是舰或游戏 AI 故障，不把测试器的红色计入舰船兼容。

## Completed this round

- 下载一次，真选两船，两次创建隔离战役，D-15 又在独立官方专服进程重新读取本轮精确原存档。判断所使用的是活跃船只对象并做 UTF-16 无损绑定，而非输入命令回显。
- 首轮校验远端 helper 引用不可用未启动；公开冻结 helper 改为与原始首发一致的 `60890d66…`。第二轮工件均可读；末尾终端打印 D-15 名时 x86 Windows runner 默认 cp1252 编码错误，发生在存档、行为摘要与工件落盘之后，不影响这一轮可核的舰船身份与存读。
- 只修写错的 Lua 表索引、摘要的 Windows Unicode 打印和事件取样连续性；本地 8/8。为避免重复深跑，证据提交不触发游戏 job；修正后的维修观察 **仍未实际重跑**。

## Evidence

- [当前真实 CI run 48083614562](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48083614562) / job 147538001153 / artifact 16179245341，测试 SHA `db90c03441c3c81c8ec46b14a113b644e1a05531`。 [永久核验摘要及完整21树/raw工件哈希](B0_CREW_DEVICE_REPAIR_RECEIPT.json)。
- 精确 B0 profile SHA `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`，已验的新 Kubek 193 文件整树 `2400a0ba33bcbd60e8d2d072e63d0218301d14135566402480ec286f80a71239`，D-15 原档大小 289593 B，SHA-256 `1dc3526e4dbcfd797acafdaac892bc38444528db45c3825eafb4a816df8b2abd`，独立重入的路径、SHA、真实回合、战役状态、实际船名、退出 0 均由原始记录确认。
- [原首发 Windows run 48068325889](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48068325889)；[193 文件树的 Bastion 独立复验](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48079847787/job/147524604158)；[两版输入首证锁](WINDOWS_B0_INPUT_LOCK.json)。未上传第三方素材和存档。

## Blockers / Next actions

经修正的近身装置维修观察确有实际样本后才能升为 PASS；没有必要因此推迟其他主线任务。端到端单机 AI、长距离寻路、多项设备、玩家图形客户端及全战役未验证；本路线不以定向诊断替代开箱验收。

## Changed files

独立 `preplay-b0-crew-repair.yml`、`scripts/b0_crew_repair.py`、`scripts/tests/test_b0_crew_repair.py`、本目录的输入锁与精确回执。
