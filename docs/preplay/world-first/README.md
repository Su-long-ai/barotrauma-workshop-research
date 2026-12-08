# 首发世界配置：精确交付与验收

目标是先让一个可复现组合可玩；不等所有研究分支结束。只维护既有私人 Steam 合集，工坊订阅与启用列表分离。本页只承认已经实际核实的验收，不把历史单项、同名字包或另一个种子的结果算作本版本承诺。

## 当前判定

**游戏配方通过 Windows/Linux 专服验收，玩家电脑安装门禁仍为 BLOCKED。** 正式 ZIP（101,867 字节，SHA256 `b333330c857c49abac6744238362756f38c1bb92994a28b89ace08898a2a3728`）在两个独立目录重复构建一致。ZIP 内只含自有安装器、4 个本地中文支持和启用清单，不含第三方工坊包；不在公共仓库分发本机用的汉化。这个哈希不能证明对有既存本地修改的游戏可安全安装。

正式包对玩家电脑只读检查返回退出码 2，并未修改配置、`LocalMods`、`ModLists` 或存档。ADV、T.S.M、仅订阅的 M&S 在 Steam 原始下载和游戏提取缓存间各仅 `filelist.xml` 不同；LuaCs 还有实际设置文件改动与备份。已经安装的同名文件不能只看同版本号就忽略，也不要删除缓存或覆盖用户设置。解锁条件是合法游戏提取差异可核实、真实配置与插件行为经定向验证，并在同一台电脑用最终 ZIP 无写入复查成功。

## 冻结内容

- 游戏及实物：Windows 客户端/专服 1.15.34.1；客户端 Steam build 27058199。
- 配置：`QYZ_ONE_CLICK_PREPLAY_WORLD_NO_BT_V1.xml`，原字节 SHA256 `929123b9e46d14f11a54551086a0736ec0b63572875e2ddf665955ca6d9d4a7a`，[逐项顺序与原始清单](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/62084159215cd52cfbcd865fd97715b045c9aac4/projects/preplay_2026-12-08/CANDIDATE_WORLD_NO_BT.json)。
- 5 个工坊项：Astrobiology、New Wrecks、ADV Beacon Stations、LuaCsForBarotrauma、T.S.M。4 个项目自有本地支持包：LuaCs 设置、New Wrecks、ADV、T.S.M 中文。测试船为原版 Azimuth。
- 这是首发的世界内容组合，不包含 EA（医疗商人引用缺失物品）、Barotraumatic（若干生物生成引用缺失）、Kubek 或额外 5 艘可选舰；后续可在各自问题解决后另测，不是将其从候选池删除。

## 证据层次

| 项目 | 本版本的验证范围 | 固定来源 |
|---|---|---|
| Windows 实际安装环境 | 官方游戏、工坊原始文件、已存在本地内容和同名冲突做只读检查；不改原配置或关闭游戏 | [安装器 Windows 3.11/Linux 双平台夹具](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48060201626)；真实本机回执只在私域保留 |
| Windows 专服首轮 | 第一次开战役、默认船真开局、存档；独立进程按唯一存档/原 SHA 重载，第二次确实开局并正常退出。最早一次 Windows 不含第二次退出凭证，后续测试补齐 | [首次观察](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48059656979)；[完整存读与正常退出](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48060667865) |
| Windows 代表玩法 | 固定船、可观察的商人、T.S.M 任务及真实生成内容；这些是定向检查，不替代完整玩家战役 | [代表场景独立测试](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48060192215) |
| Linux 专服 | 真实 1.15.34.1，两个不同指定种子均选择并实际进入 Azimuth、各维持 30 秒；T.S.M C# 实例创建并执行了模组 Lua；两轮均未报缺件、硬错误或对接警告 | [永久原始 JSON](evidence/linux/WORLD_LINUX_TWO_SEEDS.json) · [Actions](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48060663823) |
| 客户端和玩家操作 | Dot 云端并未运行真实正版客户端；不可从专服判断 HUD、输入、渲染、用户 FPS 或长战役体验 | 先在游玩前能做的层级给准确标签；不要把“可安装”标成“用户已玩过” |

## 易混淆的其他组合

[rich/safe 的首轮专服开局及后续反例](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/dd7a083fceff9e256ca3770d64856d4e85d994ee/projects/preplay_2026-12-08/windows_evidence/README.md) 不作为首发配置通行证。[rich/safe 各五艘舰的原始结果](https://github.com/Su-long-ai/barotrauma-workshop-research/tree/af49053c99cbd38f412256278118b5564baab17e/projects/preplay_2026-12-08/evidence/fleet-exact-2026-12-08)已独立归档；[Barotraumatic 两个名字的实际游戏包溯源](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48060074001)不涉及本配置，不可把此缺陷归给 Azimuth 或所有舰艇。

## 如何核验

- [最终 Windows 同一来源三项通过](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48061324867)：[保存与再进局](evidence/windows/server.json)、[真实任务/商人及生成建筑](evidence/windows/targeted-world-scenarios.json)、[安装器](evidence/windows/installer-exact-summary.json)、[工坊依赖](evidence/windows/required.json)。指定默认船 Azimuth，两次正常退出，82,367 字节存档被第二个进程按 SHA 实际读回。医疗商人由 3 变为 4、实生 T.S.M 任务 `tsmmission_origin2` / `tsmmission_origin4`，并读到汉化后残骸与信标名称；不声称任务完成或已见所有地形。
- [本机 Steam 原始下载对 Linux 整树](evidence/windows/WORLD_NO_BT_LINUX_TO_WINDOWS_PAYLOADS_2026-12-08.json)：5/5 完整下载匹配。不等于实际正在使用的提取缓存也相同。[已有私人合集只读确认](evidence/windows/STEAM_OWNER_WORLD_NO_BT_7_COVERAGE_2026-12-08.json)：需用的 5 个＋额外只订阅的 2 个均在，无重复、无更改。
- 在主线检出后运行 `python docs/preplay/world-first/verify_release.py` 只查公开回执。不公开复制自有本地包；有获授权的私发 ZIP 时，可以把 ZIP 路径作为额外参数，程序同时复验原始 ZIP、全部本地支持文件和加载顺序，并且不运行安装器。
- 用户的本地存档、实机画面、FPS、真人交互及长战役是否卡死均不能从这些证据推出。
