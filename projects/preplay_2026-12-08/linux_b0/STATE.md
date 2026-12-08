# 已发 B0 的 Linux 两种子长回合

Scope: Linux 官方 1.15.34.1 DedicatedServer；源 B0 提交 60890d66644d370dc6e7962201cbc01f460b893e，配置 SHA-256 3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad。源目录 15 个真实公开 Workshop 和 6 份相同自制支持；不使用任何真实私人 ID 或玩家账号，不触碰本机、合集或存档。

Decision: 在确切完整的 B0（不是旧9包世界组）进行跨平台回归，不新增任何 Mod。每个独立临时服务器在指定种子实际开局，保持180秒，周期性读取实际主艇名，共九次，记录每次响应耗时。原版 Azimuth 和 Bastion F 各一个地图。严查缺件、Lua/C#、早退、对接警告和原始完整21包是否与 Windows 测试字节一致。来源：B0/Bastion 原始 artifact 16170878011，ZIP SHA-256 005541e8919410b7cf2aedc70f62ca8ed3d64e273c5a023d19128aee6222528e；windows content lock按 Windows Path 逐组件折叠大小写排序以避免伪哈希漂移。

原脚手架沿用 WORLD Linux 的隔离通信与输出判定，独立 CI 仅用公开包，不部署任何服务。结果按实填写。即使通过也不能推断长战役不掉帧/不卡死；此处不是原生私人 ID、图形客户端或同一进程过关/存读测试；B0 的 Windows 同档验证见主线。
