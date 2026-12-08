# B0 两舰船员修理

## Scope

B0 1.15.34.1 的 Bastion F 1.06 和 [LRSS] D-15歼星舰。在 GitHub 托管 Windows 专服的临时环境核对两艘实际舰船、原装可修设备及一名诊断船员的行为。主线基点：`e502e895de2c247b66a4a9f3aefc027d731d8dec`；只读参照 [B0 首发证据](../collection/B0-server-evidence.json)。无玩家设备、整合包、客户状态或工坊变动。

## Current decision

**PENDING**：历史真开局、新档、同档重载并未测 AI 修理。发布前验证和现有 B0 不变。自主修理无结果只记为 inconclusive；不会用脚本代修，也不把机器人训练出的其他行为或手动下单归入自主。

## Completed this round

- 精确 B0 Windows 树、官方 server binary 和实际加载配置 SHA 作为先决条件；从真实两舰首发报告和 Windows Bastion 新复验分别绑定 191→193 文件 Kubek 同版本更新，记录其余 20 个树不变。冻结旧口径只追溯，不拿它阻塞当前配置。
- 第一轮同一个 runner 只下载一次，按精确名字走两次真实新档。取主舰实际装配、有独立实体 ID、位于船内的原装 JunctionBox/泵。创建一名带游戏原版职业初装的同队诊断 AI，外部脚本只向下设定一次损伤；不执行修理方法、设置修复值、创建装备或改模组。有限时间读真实主体、AI-off 阴性对照、AI 启用后同一船员同一对象的 `CurrentFixer`/Repair/SelectedItem 和设备持续上升。
- D-15 从测试新生成的私有 runner 存档绑定摘要，再启动独立官方专服进程读回；不使用玩家存档。不上传任何专服存档或模组原件。

## Evidence

- [首发 Windows run 48068325889](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48068325889)；[193 Kubek Bastion Windows 复验](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48079847787/job/147524604158)；[双版本输入锁](WINDOWS_B0_INPUT_LOCK.json)。
- 新门禁的测试与结果绑定 CI 精确提交。[首轮 CI](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48083201791)在 GitHub 取旧临时 helper ref 时失败，未下载或启动游戏；改复用公开发行的冻结 helper 并只在内存加入诊断读回。真实行为待复跑；本地门禁样例覆盖错船实体/错船员、假修复、修理角色证据中断、订单与自主分离。

## Blockers

当前待真实专服动作证据。探针会在设备室内放置诊断角色，仅检验邻近真实设备维修；不能替代长线路导航、其他设备、单人客户端、GUI 或 Kubek 相对增益。如仅发现修理企图或阴性，需要区分出发港、职业工具、命令和设备组件，不能按整个舰艇故障处理。

## Next actions

回读两艘 CI 的原始可验日志、设备记录、D-15 重载身份及精确指纹。有实证后更新此唯一状态，并附可长期读的精确结果；自主场景未闭合再考虑独立有单/路径场景。

## Changed files

`scripts/b0_crew_repair.py`、`scripts/tests/test_b0_crew_repair.py`、独立 `preplay-b0-crew-repair.yml` 及此目录的输入锁/状态。
