# Windows 预玩原始证据

这是逐配置的可核验运行证据，不是默认合集声明。实际安装对象请另查项目最新发布状态。本目录原始 ZIP 保持 GitHub CI 工件字节不变；可直接阅读同名 JSON。日志来自独立 GitHub 虚拟机，不含用户存档或第三方 Workshop 包内容。

## 第一轮：真实新战役开局

- 源代码：`4c84d4651f18d80652296a1a04b33230ab3098c9` · [GitHub Actions #48058096750](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48058096750)。
- Rich 31 条（23 个 Workshop + 7 个本地包 + Vanilla）：[原工件 ZIP](rich-initial.zip) · [原结果 JSON](rich-initial.json)。
- Safe 27 条（21 个 Workshop + 5 个本地包 + Vanilla）：[原工件 ZIP](safe-initial.zip) · [原结果 JSON](safe-initial.json)。
- [工件 SHA-256、精确 XML SHA-256 和存档 SHA-256 对照](INITIAL_RUN_48058096750.json)。

两组均在 Windows Dedicated Server 1.15.34.1 载入当前实际下载的配置文件，实际开了新战役并持有 Azimuth 已开始回合 20 秒，生成实际存档，未记录硬错误。普通退出在该轮只有 3 秒观察且最终由隔离 runner 清理；**不是正常退出、存档重载、客户端、逐舰或某个专门事件路径的证据。** 

## 第二轮：精确 Rich 重载门禁在医疗商人路径前置阻塞

- [GitHub Actions #48059315411](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48059315411) · [原工件 ZIP](rich-reload-blocked.zip) · [原结果 JSON](rich-reload-blocked.json) · [完整性回执](RELOAD_ATTEMPT_48059315411.json)。
- 同一 Rich XML SHA-256，Windows Dedicated 实际启动、确认新战役；在同一轮记录 6 次 EA 医疗商人的物品 prefab 不存在，故门禁停止。正常退出和真实重载尚未验证。该局出现错误不抹掉第一轮另一个开局样本的 PASS，也不允许仅用该 PASS 忽略错误路径。
- 原始报告的早期静态扫描曾把 `NPCs/OutpostNpcs.xml` 中一个同名库存元素同时记为引用和定义；相同源码路径不是独立物品定义的证据。应以运行时明确缺件为准，并用实际加载的 Item 文件再复核。

## Windows 验证链阳性对照（纯 Vanilla，不是交付配置）

- [GitHub Actions #48060859812](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48060859812) · [原工件 ZIP](vanilla-lifecycle-control.zip) · [原结果 JSON](vanilla-lifecycle-control.json) · [完整性回执](VANILLA_CONTROL_48060859812.json)。
- 纯 Vanilla 在 Windows Dedicated 1.15.34.1 下真实新建战役、进入回合、退出 code 0；同机第二进程使用同实际启用配置顺序，按服务器列出的唯一绝对路径校验实际存档 SHA 后载入，确认真重开局和 CAMPAIGN STATUS，再正常退出 code 0，两进程零硬错。
- 这证明测试链能区分真实存档重载与日志假阴性，不把观察到的 Vanilla 结果外推到任何 Mod 组合。
