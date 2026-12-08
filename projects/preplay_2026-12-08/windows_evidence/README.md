# Windows 预玩原始证据

这是逐配置的可核验运行证据，不是默认合集声明。实际安装对象请另查项目最新发布状态。本目录原始 ZIP 保持 GitHub CI 工件字节不变；可直接阅读同名 JSON。日志来自独立 GitHub 虚拟机，不含用户存档或第三方 Workshop 包内容。

## 第一轮：真实新战役开局

- 源代码：`4c84d4651f18d80652296a1a04b33230ab3098c9` · [GitHub Actions #48058096750](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48058096750)。
- Rich 31 条（23 个 Workshop + 7 个本地包 + Vanilla）：[原工件 ZIP](rich-initial.zip) · [原结果 JSON](rich-initial.json)。
- Safe 27 条（21 个 Workshop + 5 个本地包 + Vanilla）：[原工件 ZIP](safe-initial.zip) · [原结果 JSON](safe-initial.json)。
- [工件 SHA-256、精确 XML SHA-256 和存档 SHA-256 对照](INITIAL_RUN_48058096750.json)。

两组均在 Windows Dedicated Server 1.15.34.1 载入当前实际下载的配置文件，实际开了新战役并持有 Azimuth 已开始回合 20 秒，生成实际存档，未记录硬错误。普通退出在该轮只有 3 秒观察且最终由隔离 runner 清理；**不是正常退出、存档重载、客户端、逐舰或某个专门事件路径的证据。** 
