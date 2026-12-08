# 首发世界配置：精确交付与验收

> 本页为探索底座的历史验收及当时的成员快照，不是当前玩家交付。今天的同一私人合集、要激活的唯一整套和成员数，见[整套首发](../collection/README.md)。

目标是先让一个可复现组合可玩；不等所有研究分支结束。只维护既有私人 Steam 合集，工坊订阅与启用列表分离。本页只承认已经实际核实的验收，不把历史单项、同名字包或另一个种子的结果算作本版本承诺。

## 当前判定

**世界基线配方的双平台专服、当地缓存变体回归及用户电脑正式包 V2 的只读预检都已通过。全工坊订阅版本仍是另一项验收。** 私发 V2（112,407 字节，SHA256 `8000616c66e90be1e01d023b653c26741b29546aa0f1bbaf066bf069722990e6`）是当前已验证的过渡安装方式，不把 ZIP 当 Steam 合集，不把整个订阅目录等同于启用清单。

[新版安装器](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48063824665) 在 Windows/Linux Python 3.11 各 19/19。Windows 本机正式包于 12:54:09 UTC **只读检查 `PRECHECK_PASS`，退出0，已有七个所需下载均核实，未安装或改游戏**。其中 ADV、T.S.M 的提取清单仅发生可复核的官方改写；LuaCs 另有两个本地设置值和对应备份。[严格复现该变体的 Windows 专服](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48063374959) 对同一配方、新战役、重复读入与实际 T.S.M C# 编译和 Lua 运行均验明；批准仅针对确定文件 SHA，不宽免其他差异。[第一版拒绝且无改动的回执](evidence/windows/host-check-v1-summary.json)保留作为反例。原始下载、游戏提取缓存、临时专服与用户实玩仍分开记。

**Steam 原生交付：** [原有唯一私人合集](https://steamcommunity.com/sharedfiles/filedetails/?id=3852311895)由166项增到168项，原166项一项未删。新上架 LuaCs-only、ADV 两个自有私人汉化，重下后5/5有效文件与冻结包原字节相同；复用 New Wrecks 和 T.S.M，两项的5个有效文本/Lua/清单文件仅换行不同。已核两次，所有者、可见性、依赖及精准本版 11/11 均通过。[实物与独立回执（私有ID已移除）](evidence/steam/owner-readback.json)。**此世界基线在游戏仅开启9项（5个本体、4份自有支持）；另外2个是只订阅依赖。** **在该历史快照一键订阅会下载168，而不是仅下载11。这个11只是精确世界基线的依赖闭包，不能宣布整体合集已定。** 全量候选留研究数据库；随后的整组与成员收敛单列于首发入口。Steam 单按钮是下载，不自动启用或排序。官方[原生预设实现](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaClient/ClientSource/Steam/WorkshopMenu/Mutable/ModListPreset.cs#L29-L71)用真实 Workshop ID 在已安装集合中查，缺项会漏掉。进入游戏「创意工坊→已安装→加载模组列表」，核九项齐全、关闭自动排序后应用。私用预设及实际原生配方的精确验收另行记录，不把本地包/专服证据硬迁给新的工坊 ID。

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

## 加测与范围更正
- [三轮持续运行及两次真实重入的永久回执](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/308e5d4ec4bd3439bfa63c13d079604776b8b516/projects/preplay_2026-12-08/world_endurance/ROUND_01_2026-12-08.md)：同一服务器程序、启用顺序和 9 个包，三轮持续 95.281、95.281、95.266 秒。18/18 次状态查询在战役内得到响应，最慢 0.531 秒；两次从上次存档按 SHA 恢复，三次正常结束退出，零硬错误。不能据此声称同进程跨站、交易完成、实机 FPS 或图形客户端不会卡死。
- [逐轮原始日志更正](evidence/windows/WORLD_ADV_COUNT_CORRECTION.json)：`QYZ-A7` 的 `BeaconStation_ADVBS-054` 真实生成，本轮就有正数新标签；下一次 `QYZ-ADV-CN1` 虽有信标，但本轮新改标签计数为 0。不能把累计计数当作第二轮也新增，不能从内部名称推断玩家语言全部正确。

## 下一次有更新时
1. 对照工坊原始整树与游戏提取副本；更新了任一模组、中文包或引擎设置，先留候选并记录原始/启用/本地 SHA。工坊收录并不自动变更唯一默认列表。
2. 针对同一冻结输入重新运行依赖、安装器、Windows 保存重入、针对性实际内容、Linux 指定种子等相应门禁；玩法、客户端画面与性能各自留证，不能用启动顶替。
3. 正式包应重复构建；原样 ZIP 走玩家电脑只读预检，拒绝未识别差异，测试时不改玩家配置。把准入结果和精确范围同步到本页、STATUS.md 与 STATUS.json，维护同一私人合集，不另建合集。

## 如何核验

- [最终 Windows 同一来源三项通过](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48061324867)：[保存与再进局](evidence/windows/server.json)、[真实任务/商人及生成建筑](evidence/windows/targeted-world-scenarios.json)、[安装器](evidence/windows/installer-exact-summary.json)、[工坊依赖](evidence/windows/required.json)。指定默认船 Azimuth，两次正常退出，82,367 字节存档被第二个进程按 SHA 实际读回。医疗商人由 3 变为 4、实生 T.S.M 任务 `tsmmission_origin2` / `tsmmission_origin4`，服务端补丁在同一局里确实改写了生成物的残骸与信标标签（不是读取玩家屏幕）；不声称任务完成或已见所有地形。
- [本机 Steam 原始下载对 Linux 整树](evidence/windows/WORLD_NO_BT_LINUX_TO_WINDOWS_PAYLOADS_2026-12-08.json)：5/5 完整下载匹配。不等于实际正在使用的提取缓存也相同。[已有私人合集只读确认](evidence/windows/STEAM_OWNER_WORLD_NO_BT_7_COVERAGE_2026-12-08.json)：需用的 5 个＋额外只订阅的 2 个均在，无重复、无更改。
- 在主线检出后运行 `python docs/preplay/world-first/verify_release.py` 只查公开回执。不公开复制自有本地包；有获授权的私发 ZIP 时，可以把 ZIP 路径作为额外参数，程序同时复验原始 ZIP、全部本地支持文件和加载顺序，并且不运行安装器。
- 用户的本地存档、实机画面、FPS、真人交互及长战役是否卡死均不能从这些证据推出。
