# 已发 B0 的 Linux 两种子长回合

Scope: Linux 官方 1.15.34.1 DedicatedServer；源 B0 提交 60890d66644d370dc6e7962201cbc01f460b893e，配置 SHA-256 3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad。源目录 15 个真实公开 Workshop 和 6 份相同自制支持；不使用任何真实私人 ID 或玩家账号，不触碰本机、合集或存档。

Decision: 在确切完整的 B0（不是旧9包世界组）进行跨平台回归，不新增任何 Mod。每个独立临时服务器在指定种子实际开局，保持100秒，周期性读取刚才选中并实际开局的同一主艇游戏对象（原版无人会话 120 秒会结束），共九次，记录每次响应耗时。原版 Azimuth 和 Bastion F 各一个地图。严查缺件、Lua/C#、早退、对接警告和原始完整21包是否与 Windows 测试字节一致。来源：B0/Bastion 原始 artifact 16170878011，ZIP SHA-256 005541e8919410b7cf2aedc70f62ca8ed3d64e273c5a023d19128aee6222528e；windows content lock按 Windows Path 逐组件折叠大小写排序以避免伪哈希漂移。

原脚手架沿用 WORLD Linux 的隔离通信与输出判定，独立 CI 仅用公开包，不部署任何服务。结果按实填写。即使通过也不能推断长战役不掉帧/不卡死；此处不是原生私人 ID、图形客户端或同一进程过关/存读测试；B0 的 Windows 同档验证见主线。

第一轮 [48080358838](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48080358838)（ZIP SHA f514fb289dbe13529bf6f946bcd40dfd850f7bd12978a6e2313c1759c4f4436f）：两种子/两艘船均已真正开局，0 所查脚本/内容/缺件或对接警告。心跳未通过：LuaCs 禁止直接访问 Submarine.Name，非游戏死锁；同一次下载 20/21 个包全树匹配 Windows，Kubek 为 193 文件而旧 Windows 为 191，filelist/hash 相同不足以忽略。修正已启动回合后绑定真实主艇，每次检测同一个非空游戏对象而不是读不存在的直达名字，保留原始全树差异和首次负例。原始文件相同与 Linux 开局/响应独立判定，两项必须都通过才能报综合 PASS。

同期独立 Windows [48079847787，baseline/Bastion job 147524604158](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48079847787/job/147524604158) artifact 16176432155，ZIP SHA 90c52ccc… 确认当前 Windows Kubek 同为193文件，完整 SHA 2400a0ba33bcbd60e8d2d072e63d0218301d14135566402480ec286f80a71239，与本轮 Linux 完全相同；该 Windows 的精确 B0 另进程同档重开已通过。Linux 首轮 21/21 对应当前 Windows，20/21 对应最初 13:18 UTC 首发。193树也以用户原始公共 Steam 包只读复核。不能归因操作系统；191老文件与193新文件不只是新增两个名称（穷举删两条仍不能还原旧整树）。测试同时保留并分别报告两套 Windows 锁，不静默更新金标。
