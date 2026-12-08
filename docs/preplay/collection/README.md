# 整套私人合集：现在该订阅了吗？

**还没有交付整套。** 项目只维护[这一份私人 Steam 合集](https://steamcommunity.com/sharedfiles/filedetails/?id=3852311895)。最终目标是：点“订阅全部”即可取得本版所需的一切，在游戏中加载配套的原生预设即可按验证顺序启用。所有候选都可以继续研究，但不应该为了留存研究成果把尚未验过的条目留给玩家下载。旧 ZIP 和探索测试组不是最终合集。

## 168 项逐项对账，而非将 157 项一并淘汰

已在私人环境按原顺序冻结完整成员、元数据和依赖；可回读快照，未删成员或取消个人订阅。公开的[脱敏账本摘要](census.json)汇总每一项的**唯一处置**：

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
| 扩展 B | [原始清单和哈希](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/5541bb95d593ffda810730754754628d9cad7d85/projects/preplay_2026-12-08/CANDIDATE_EXPANDED_B.json)：再加信标、性能补丁和两艘船。16 项公开 + 6 份支持，应启用 22，下载闭包 24。**同一轮 Bastion F 开局/同档重入通过**；首轮 D-15 中文名被控制台替成问号，未按指定船验收。|

[逐船 Windows 运行记录](windows-expanded-run.json)与[Linux 原版对照](linux-native-control.json)保留原始边界。B 的性能包虽加载，其两条优化路径在本轮环境自动回退，未证明帧率提高或修复卡死。

A/B 是内部比较，不是两份 Steam 合集。两者的工坊来源都已在现有目录内，但这轮实测的自制汉化按本地包加载。现有私人工坊版 BetterHealthUI 增补和 Kubek 中文与冻结版仅 BOM/换行有差异，分别核到 2 和 309 个文本项。专服双进程通过不证明 HUD、实际按键、长战役性能或所有船型都通过。

## 整套交付必须还原的实际路径

1. 按证据选定一个冻结组合，列清**要订阅、仅作依赖、实际启用**三者；中文、内容质量、依赖、冲突与跨路线组合证据按相应层级保留。
2. 以所有者当前快照复算拟保留、拟移出和待新增的具体条目，临近执行再读；成员漂移即停止并重算。只改合集成员，不操作玩家订阅。保留原始顺序快照；恢复成员集合不代表 Steam 能自动复原展示顺序。
3. 收敛到同一私人合集；核查最终回读、准确的启用包/依赖数、实物身份、版本与加载顺序。保留真实的跨进程存读档与功能测试，且对没有客户端实测的部分单列，不以 CI 全绿替代。
4. 工坊“订阅全部”只下载，不会替游戏启用正确顺序。[Steam 订阅来源是无序集合](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaShared/SharedSource/Steam/Workshop.cs#L65-L78)；[原生预设从游戏根的 ModLists 目录读取，未安装项会跳过](https://github.com/FakeFishGames/Barotrauma/blob/d0f6921309e3e172ca9e6113bea8335d5bd35324/Barotrauma/BarotraumaClient/ClientSource/Steam/WorkshopMenu/Mutable/ModListPreset.cs#L26-L69)。提供同版原生 XML，等模组全部安装，游戏内加载预设、核对条目数、关闭自动排序再应用；不用手排。不得碰正在运行的游戏或当前配置。

运行 `python docs/preplay/collection/verify_census.py` 检查公开合计与配置边界。持有私域原件时额外传 `--owner-snapshot SNAPSHOT --private-ledger LEDGER`；脚本核对逐项处置和依赖边、只输出结论。勿把私域文件上传公共 CI。

以后发布时保留这次原始账本，另在 STATUS.json 的 whole_collection.current_release 登记完整成员和顺序的目标/回读指纹、包数、专服重载、原生预设及未测边界。缺证或指纹不同，CI 拒绝把整套声明成已交付。
