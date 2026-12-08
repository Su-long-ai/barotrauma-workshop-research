# 唯一私人合集 B0：现在可以订阅全部

**已完成。同一份私人合集于北京时间 21:34:11 被独立回读为 23/23，可以点「订阅全部」。** 项目只维护[这一份私人 Steam 合集](https://steamcommunity.com/sharedfiles/filedetails/?id=3852311895)。最终目标是：点“订阅全部”即可取得本版所需的一切，在游戏中加载配套的原生预设即可按验证顺序启用。所有候选都可以继续研究，但不应该为了留存研究成果把尚未验过的条目留给玩家下载。旧 ZIP 和探索测试组不是最终合集。

### 玩家怎么用

1. 登录合集所有者账号，在上方原私人合集点「订阅全部」。此操作不会退订你以前的其他模组。
2. 将同版原生 XML 放在游戏安装目录的 `ModLists` 文件夹。它不需要安装器；游戏正常导入后再打开「创意工坊 → 已安装 → 加载模组列表」。若不足 21 项，先等安装，**不要提前应用**。
3. 选 B0 原生预设，确认 21 项、关闭自动排序后应用。2 个工坊依赖只订不启，不要点“启用全部”。[最终所有者回读](B0-final-owner.json)及下方专服实证可复查。

## 唯一首发选型：21 个启用项，23 个订阅成员

保留探索、任务和信标、Kubek 单人船员 AI、医疗/制造与库存界面、Bastion F 和 D-15 两艘强舰，以及相应中文；六份自制支持均有本合集内的私人工坊镜像。**B0 只比 B 少一个 Anti-Rubberband 运行补丁**；该补丁虽成功加载，但两条优化路径实际回退，没有证据证明对这套玩家环境有额外性能收益。去掉它不是说更快，而是在两艘船都能玩时少挂一层。高难狩猎、主敌对生态、较大型军工内容仍独立验，未算作首版的已玩内容。[高难狩猎独立双种子对照](https://github.com/Su-long-ai/barotrauma-workshop-research/tree/cb9d5ffe2d5e30d7577b5af390c1122a05e7b43e/projects/preplay_2026-12-08/evidence/hostile-hdh-2026-12-08)复现了一个对接舱警告，目标高难任务未真实载入；暂不混入已证组合。

| 已核实 | 范围 |
|---|---|
| 源清单 | [冻结 XML](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/60890d66644d370dc6e7962201cbc01f460b893e/release/steam-ready-v1/profiles/QYZ_ONE_CLICK_PREPLAY_EXPANDED_B0_V1.xml) SHA-256 `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`。原版 Vanilla 不计作模组；15 公开 + 6 自制 = 21 启用，另 2 仅订阅。此公开文件的六个支持使用 Local，不是给玩家交付的私有原生 XML。 |
| Windows 专服 | [已归档的两舰证据、存档及源文件身份](B0-server-evidence.json)；[整批 8/8（5 个双进程场景 + 3 个依赖门）](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48068325889)。B0 的 [Bastion F](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48068325889/job/147484141417) 和 [D-15](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48068325889/job/147484141308) 分别从新档运行，然后在另一进程读原存档，船名两次真实匹配、两次正常退出、零硬错。D-15 从运行中船只对象按 Unicode 确认，不依赖乱码控制台。B/B0 记录到相同目的地 `LocationName.generic.1468`，公共内容及自制支持的共同下载树一致；B0 两艘船复载原保存 SHA-256 分别为 `c966fe759e3f…` 和 `e8a157f2e959…`。 |
| [操作前核对](B0-before-steam-write.json) / [实际写后独立回读](B0-final-owner.json) | 原目录 168 个，实际只移出了 145 项的合集成员关系，新增 0；现在是 23/23，0 多、0 少、0 重复；19 条依赖闭合。145 次操作均获确认，保留项相对顺序相同。有原目录备份；没有取消个人订阅、删除工坊项目或改变隐私。 |
| [玩家机只读回执](B0-host-preflight.json) | 已生成只含 21 个真实 Workshop ID 的原生 XML（与公开的 Local 测试源不同），Steam 下载树 21/21 齐、2 个仅订依赖也齐；本次只读观察时游戏缓存只识别 8/21，另 13 项需自然导入后再加载，不能提前点应用。没有启动游戏或改玩家配置。 |
| [全工坊结构补验及永久记录](B0-Azimuth-public-shape.json) | [B0 的原版 Azimuth 专服](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48069344604/job/147487708795)真实新局、另一进程重载相同 83,309 B 存档，两次正常退出；游戏按 21 个 Workshop 槽加载（15 个公开 ID，6 个私包用合成 ID 和相同有效文件代替），10 项依赖，全部 7 个适用插件的双进程运行标记均满足。此为结构等价运行，不是用玩家真实私人 ID 启动过。 |
| [同队医护行为探针](B0-medic-inconclusive.json) | 冻结 B0 服务端已加载 Kubek，测试伤员恢复，但未捕获指定医护的施药事件，不能证明是它主动救治，更不是已验单人 GUI。 |
| 未宣称 | 公开专服没有获得真实私人 ID；结果不代表客户端 HUD/键位或渲染、长期卡死、自然任务全流程、每艘船与所有候选都通过。 |

## 168 项逐项对账（原始盘点快照）

收敛前已按原顺序冻结完整成员、元数据和依赖；这份 168 项对账是操作前的快照，不是现在的目录。公开的[脱敏账本摘要](census.json)汇总每一项的**唯一处置**：

| 目前能说到哪 | 数量 |
|---|---:|
| 探索测试组启用 / 仅需订阅 | 9 / 2 |
| 已进 A/B 大组实验、且不在前两类 | 11 |
| 其余值得大组候测 / 应定向隔离 | 3 / 9 |
| 替代件、只随宿主保留 | 27 |
| 有明确阻塞或需重验 | 6 |
| 暂缺足够证据，不是判负 | 101 |

154 个公开成员、14 个自制私有成员，合计 168；其工坊页面共 111 条直接依赖边，20 个不同目标在目录外。没有据此自动下载或加入这 20 个目标。对照了 165 项[历史验收账本](../HISTORICAL_ACCEPTANCE.md)、212 条历史明细及 246 条路线来源。在目前公开成员中，22 项有旧版针对性运行证据，17 项仅随旧组运行；这些数字不能与上表重复相加或视为本版通过。

## 哪些组合已经实际进游戏

| 对象 | 精确范围与结论 |
|---|---|
| [探索基线](../world-first/README.md) | 5 个公开内容 + 4 份自制支持；两项只订不启。Windows / Linux 专服验证，以及 Windows 同一存档重读。用真实 9 项的原生预设做下载、文件和顺序核对。Windows [工坊结构双进程对照](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48066251732) 的四个私包使用**合成 ID**。Dot Linux 原版专服被环境的网络接口权限拦在启动前，不能算真实私人 ID 已开局。|
| 扩展 A | [原始清单和哈希](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/5541bb95d593ffda810730754754628d9cad7d85/projects/preplay_2026-12-08/CANDIDATE_EXPANDED_A.json)：探索 + Kubek AI、医疗 UI/中文、制造/库存等。12 项公开 + 6 份支持，原生交付应启用 18，下载闭包 20。[Windows：Azimuth 新战役开局、同档另进程重入和两次正常退出](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48066720564)。|
| 扩展 B | [原始清单和哈希](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/5541bb95d593ffda810730754754628d9cad7d85/projects/preplay_2026-12-08/CANDIDATE_EXPANDED_B.json)：再加信标、性能补丁和两艘船。16 项公开 + 6 份支持，应启用 22，下载闭包 24。**同一轮 Bastion F 开局/同档重入通过**；首轮 D-15 中文名被控制台替成问号，当时不计；后续 B 和 B0 的指定船无损确认已另列于上。|

[逐船 Windows 运行记录](windows-expanded-run.json)与[Linux 原版对照](linux-native-control.json)保留原始边界。B 的性能包虽加载，其两条优化路径在本轮环境自动回退，未证明帧率提高或修复卡死。

A/B 是内部比较，不是两份 Steam 合集。两者的工坊来源都已在现有目录内，但这轮实测的自制汉化按本地包加载。现有私人工坊版 BetterHealthUI 增补和 Kubek 中文与冻结版仅 BOM/换行有差异，分别核到 2 和 309 个文本项。专服双进程通过不证明 HUD、实际按键、长战役性能或所有船型都通过。

## 整套交付必须还原的实际路径

1. 按证据选定一个冻结组合，列清**要订阅、仅作依赖、实际启用**三者；中文、内容质量、依赖、冲突与跨路线组合证据按相应层级保留。
2. 以所有者当前快照复算拟保留、拟移出和待新增的具体条目，临近执行再读；成员漂移即停止并重算。只改合集成员，不操作玩家订阅。保留原始顺序快照；恢复成员集合不代表 Steam 能自动复原展示顺序。
3. 收敛到同一私人合集；核查最终回读、准确的启用包/依赖数、实物身份、版本与加载顺序。保留真实的跨进程存读档与功能测试，且对没有客户端实测的部分单列，不以 CI 全绿替代。
4. 工坊“订阅全部”只下载，不会替游戏启用正确顺序。[Steam 订阅来源是无序集合](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaShared/SharedSource/Steam/Workshop.cs#L65-L78)；[原生预设从游戏根的 ModLists 目录读取，未安装项会跳过](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaClient/ClientSource/Steam/WorkshopMenu/Mutable/ModListPreset.cs#L26-L69)。提供同版原生 XML，等模组全部安装，游戏内加载预设、核对条目数、关闭自动排序再应用；不用手排。不得碰正在运行的游戏或当前配置。

运行 `python docs/preplay/collection/verify_census.py` 检查公开合计与配置边界。持有私域原件时额外传 `--owner-snapshot SNAPSHOT --private-ledger LEDGER`；脚本核对逐项处置和依赖边、只输出结论。勿把私域文件上传公共 CI。

以后发布时保留这次原始账本，另在 STATUS.json 的 whole_collection.current_release 登记完整成员和顺序的目标/回读指纹、包数、专服重载、原生预设及未测边界。缺证或指纹不同，CI 拒绝把整套声明成已交付。

**不要用旧清单回灌。** 历史 release 分支的 [Steam 同步 CI](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/c4b08e83422e6d0909d504ec28d2aa7cde013e66/.github/workflows/steam-private-collection-sync.yml)只验证存档，不写 Steam；旧版所有者工具配旧 `WORKSHOP_IDS_V2.txt` 且手动加 `--apply` 会把已移出研究目录的条目加回来。以后新增先从本页冻结版本和最新 owner 快照起步，取得差集、精确组合及回退证据后再维护原合集。

### 工坊原件更新：同版本号也可能不同

用[当前公共包内容锁](B0-public-payload-lock.json)和[匿名只读检查](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/workflows/b0-public-payload-drift.yml)核对是否仍是验收时的实物。12 月 8 日同为 Kubek 3.5.6、同一 filelist，首发时是 191 个文件，随后是 193 个，整树哈希改变。后者在同期 [Windows Bastion 再开新档并重载](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48079847787/job/147524604158)；保留两次证据，不把新版冒充首发旧树。这个 Windows 样本与同期 Linux 的全部 21 个来源包精确相同，不证明 GUI。

仓库原来的每周巡检复用一次触发，或到上述 Actions 手动运行。匿名 SteamCMD 仅下载 15 个公开启用项和 2 个只订依赖；逐路径/逐内容比较 15 份冻结树，两项只订只验可下载，六份私包及合集的成员/可见性另按所有者回读取证。只归档输出 JSON，不执行模组、不用个人账号、不动 Steam、不改锁，也不加 Dot 定时/订阅。**DRIFT** → 看是哪一项、文件数及 manifest 是否变化，在精确 B0 上重跑受影响能力后经审查更新固定证据；**UNAVAILABLE** → 下载或读取失败，不能算更新或通过。旧版本分支的手工写回 snapshot 仍保留，不可代用。

### 现在进游戏，这 21 个包究竟提供什么？

[逐包实际声明](B0-content-footprint.json)来自已订阅的 21 个原始包。**不含原版：89 个任务 ID、96 个角色/生物 SpeciesName、1,450 个物品 ID；116 条信标站文件、31 条沉船文件声明。** 按同类标识去重；包含变体、功能零件、剧情资源和 Override，不是“1,450 件全新可购买装备”或“96 种都为强敌”。数字不是把每个场景实玩一遍。

- 过滤隐藏模块、NPC 船及穿梭艇后，`type=Player` 的可见船体定义有 **7**：关外、Bastion F、D-15、守夜人/打捞型以及渡鸦/打捞型。打捞变体分别计，不能据此说所有都能在每座前哨购买。三包自己的船装和设备亦贡献物品数。
- T.S.M 已自带 89 个任务与 89 个角色定义；Astrobiology 另有 7 个。现行版不以修复 Barotraumatic 才算有强敌。[整组受控真实航段](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48081996639/job/147532279928)由 T.S.M origin4 自己创建存活机械蠕虫，清除该目标后状态 0→1；不是纯资料注册，也不声称真人航行、奖励结算已测。
- [当前两舰 Linux 实况](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48082654964)：Azimuth、Bastion 各自真实按指定关卡启动，100 秒内每艘 9 次主动读取同一主艇对象，无所查硬错、缺件、脚本或对接警告；21/21 份完整原件与同期 Windows 一致（20/21 与更早首发 Windows 一致）。不是承诺无限长战役稳定或玩家端帧率。

有已下载实物可运行 `python scripts/summarize_b0_play_content.py <Steam公开602960内容目录>`；从已验 15 项公开启用清单读取，六份自有汉化不添加上述类型的定义，排除两个只订依赖。脚本只读清单中声明的本包资源，未解析的报告为缺口，不把缩略图或未启用的文件算内容。
