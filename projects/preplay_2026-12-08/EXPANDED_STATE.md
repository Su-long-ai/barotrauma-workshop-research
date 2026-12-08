# 唯一合集｜世界起点的扩展候选

**目标是首发有足够内容，不拿 168 项待审目录和世界 5+4 的最小可启动验收当作终点。** 仍只有原私人合集；这个分支不改变 Steam 成员、隐私、正版客户端和实时设置，不覆盖冻结的世界版。候选来自旧大组合、可复核历史与当前实际门禁，开放补入；有旧 PASS 的包不自动取得此组合安装资格。

- 固定起点：[世界版 Windows 两轮存读/回合/退出与独立场景](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48061324867)，底层 `2e8617d20b503e00c047d4281e0076a32f1d837d`、原 XML `929123b9e46d14f11a54551086a0736ec0b63572875e2ddf665955ca6d9d4a7a`。
- 逐包来源：[历史接受总览](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/c5f7185a/docs/preplay/HISTORICAL_ACCEPTANCE.md)、[逐模组实测细项](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/c5f7185a/docs/preplay/HISTORICAL_EVIDENCE_DETAIL.csv)、[逐船原始报告](https://github.com/Su-long-ai/barotrauma-workshop-research/tree/af49053c99cbd38f412256278118b5564baab17e/projects/preplay_2026-12-08/evidence/fleet-exact-2026-12-08)。
- 两档相同的世界主干相对顺序不变：Astrobiology、New Wrecks、ADV Beacon Stations、LuaCs、T.S.M，加四个对应的自有中文包。增强部分从锁定字节的旧 rich 取名称和 ID，**重新**验证当前完整有效顺序与玩法层门禁。

| 档位 | 内容 | 计划 Windows 真门禁 |
|---|---|---|
| [A：世界＋中文便利＋AI](CANDIDATE_EXPANDED_A.json) | 12 个公共 Workshop ＋ 6 本地支持；额外 2 个只订阅。加入 BetterHealthUI 公共双件及中文增量、BetterFabricatorUI、物品属性、QuickInventoryKeys、Enhanced Loading、Kubek AI＋中文。 | Azimuth 新战役、实际选艇/首轮、写同一份存档、第二进程确认路径与 SHA 读档、再入同一艇和正常结束；两进程实际加载 LuaCs、Kubek、Enhanced Loading、T.S.M、世界中文 Lua。 |
| [B：再加信标、性能和两艘强舰](CANDIDATE_EXPANDED_B.json) | 16 公共 ＋同 6 本地，额外 2 个只订阅；A 的完整超集，再加入 Beacons Extended、Anti-Rubberband、Bastion F 1.06、D-15。 | 以 Bastion F 1.06 和 [LRSS] D-15 各完成相同的两进程门禁，检查适用 C# 编译与已知潜艇对接几何错误。短样本不代表 FPS 提升或无长时卡死。 |
| [B0：只去性能调优的单项对照](CANDIDATE_EXPANDED_B0.json) | 15 公共＋同 6 本地，额外 2 只订阅；与 B **唯一启用项差别**是移除 Anti-Rubberband 3848036735。额外信标、两艘强舰及中文完全保留。 | 相同的两艘船和首档/重载/正常退出判据；给 B/B0 相同地图种子请求，再比较实际级别种子和其余包树是否确实相同，不把本轮当性能 benchmark。 |

公共 *Required Items* 闭包分别为 14、18、17，三档均有 M&S（2772926011）及 3846835191 **只订阅、不启用**。若未来走纯 Workshop，6 个自有本地包各改成实际可获得的工坊 ID 后，完整集合应分别为 20、24、23；必须重新回读所有者访问权限、实物、加载次序、Lua 模块与当前二进制，不能把仓库文件夹或同名旧包当作私人 ID。6 个本地实物与准确 SHA/公开依赖在上表 JSON；BetterHealth CN Delta 2.3.0.2 和 Kubek CN Full 3.5.6 是相较世界版仅新增的两个本地支持。

## 已查清 rich 23 / safe 21 的去向

完整正反选择及两个历史配置的所属见 [EXPANDED_RICH_SAFE_LEDGER.csv](EXPANDED_RICH_SAFE_LEDGER.csv)。以下不隐藏落选内容：

- **两种仍开放的已知硬阻塞**：EA 2764968387 和其公开完全汉化 3736991687 不选。医疗商人复制件的 rich 与 compact 确定性 A/B 已独立通过，但 rich 另有夜店商人 `scp_m27`，正式安装未证明，原包也未更新（[EA #41](https://github.com/Su-long-ai/barotrauma-workshop-research/pull/41)）。BT 2518816103 及其 3073925793 公开汉化、本地 BT 增量留候选，旧随机事件 `watcherold` 实际缺失、近期个别罕见生物线单独修复不代表精确包已过；不拿汉化替代本体定义。EA 本地增量也保留在研究，不装入两档。
- **三艘暂缓，不是淘汰**：潜龙级-镇海 2801643929、海夜曲级洋誓歌号 3330701878 在旧两组各有 docking hull warning；海鲨号MK1 3744659028 是旧 safe 真开局通过、旧 rich 对接有警告，在保留 T.S.M/New Wrecks 的新结构不能移用 safe 标签。Bastion 旧 rich 真开局通过，旧 safe 少 T.S.M 的自由工坊元数据没列游戏资产依赖（`tsm_fabricator` 及相关等共 108），B 保持 T.S.M。D-15 旧 rich、safe 真开局均通过，仍独立复测本轮。
- **safe 独有差异**：原 safe 比 rich 少 2 个 Workshop（New Wrecks、T.S.M）与两个对应汉化；这是排障策略，不表示更新的世界 5+4 不兼容。六个可重复局部包从当前已验世界路径与旧大组合交叉绑定。

## 额外机制与下轮入口

| 候选 | 收到的实证 | 为什么此轮没有默认加入 |
|---|---|---|
| Anomalous Artefacts 3169653196 | AA 1.0.53 独立世界 V5 实际存读、6/6 生物、12/12 物品；动态事件四种已初始化，未声称任务奖励完成。 | 独立回读原包 1.0.53、作者声明目标游戏 1.13.5.0，filelist SHA `abf184f56c034de3ee9c9c56817f39a2e9a6ef18c70eb3ee1e12a735215c4930`；引擎与 Steam Required Items 均无边，但不等于中文闭合。旧实测还启用聚合汉化 2861028841（不在当前 168）和 QYZ AA CN Delta 1.0。旧组合出现 BT 覆盖 AA 的 `watchersgaze`/`invertcontrols`；风格亦明显改变战役。保留成独立下一档，不与早期 ARE 混同。 |
| More Content for Europa 3696204435 | 旧 Windows 独立路线真开局、读档，严重错误 0。 | A/B 未做地图任务或派系层冲突验收，且不在当前 168；候选不限这 168。 |
| Crew Health Display 3715230190 与 ConditionBars Fixed 3847124130 | Windows/Linux 各自对应历史源码/服务器/真实开局证据；HUD 尚未通过。 | 与 BetterHealthUI 覆盖同类 HUD，且还要测客户端画面和新顺序。 |
| More Orders 3574799606、Press R to Reload 3413495302 | 历史组合真开局提供局部证据。 | 可能与 Kubek/TSM 的换弹与热键交叉；先验证真实客户端输入，不把专服进局当输入通过。 |
| ARE 3218219821、奇点级、欧若拉 MK-X | 历史路线可运行或曾经有相关船只通过。 | 已见 DLC 资源/运行缺件，需精确版本与合法 DLC 门禁；不与 AA 混同。 |
| Barotrauma 3D＋中文、Shadow Culling、DDA＋4 EK | 3D 0.1.5 Windows 固定中文补丁有专属通过；Shadow Culling 有限定旧关外实机 A/B；军工路线 Linux 特定关外真开局。 | 对应客户端视觉/兼容、旧 Lua 设置依赖、DDA Win/Linux 与包版本分流，不能进本轮专服候选充数。 |

## 真验收状态与下一步

第一轮 [Actions 48066720564](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48066720564) 精确版本完成四项：A/B 的两项公开依赖闭包，另加 A/Azimuth 一整组 Windows 首次、存档与重入，及 B/Bastion F 1.06 同样一整组。A 是 `LocationName.generic.1171`，B/Bastion 是 `LocationName.generic.46185`；每个在相同保存上两次真开局并各维持至少 20 秒，两个进程均以 0 正常退出。A 的两条中文 Lua、LuaCs、T.S.M、Enhanced Loading 与 Kubek 均实际出现；B 另有 Anti-Rubberband assembly 与 Bastion C# 类。没有硬错误或航船对接几何警告。这些证据不代替教程/真实平台玩家按键、HUD、渲染、帧率或整个战役完成。

第一轮 B/D-15 单独真实开局和退出，硬错误 0，但 Windows 控制台把三字变成 `[LRSS] D-15???`，未放宽为等价名字、未记已完成；后继用只读引擎字符码反查非 ASCII 主艇名字，并保持同一 XML SHA。原始选艇失败和所有 SHA 按范围分别留存。第二次探针尝试的 `string.byte` 仍得到三个 63，不是船名变化：[MoonSharp 源码](https://github.com/moonsharp-devs/moonsharp/blob/master/src/MoonSharp.Interpreter/CoreLib/StringModule.cs) 显示 `byte()` 会把超过 255 的值替换成问号，`unicode()` 才是未经处理的 UTF-16；纠正后比较完整字符码，不接受前缀。

原 B 的 Rebound C# 已加载，但日志中 Lua bridge 和 reference-enumeration 两处优化主动回退；这不是崩溃，亦不证明剩余实现没有用。场景里少量云机 “Running slowly” 只作为诊断，不能当玩家 FPS 或可靠性排序。采用 B0 的判断是保留玩法且减少一个尚无当前可复验证收益的运行注入，不是删关卡或按件数倒推稳定。

两个增量包的私人镜像经独立所有者回读存在，BOM/CRLF 规范化后 4/4 源字节哈希相符；不可在此公开私人 ID。替换 Local 为真实私人 Workshop ID、同玩家端缓存与下载对齐、Steam 形态启用、实际可见内容与安装/回滚是另外的门禁。能更轻松原生启用的 A 推荐先给发布负责人复验，B 是更完整的增量，不要求先切走世界冻结配方。

## 唯一扩展首发推荐：B0

最终 [Actions 48068325889](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48068325889) 5/5 Windows 案例＋3/3 公开闭包皆成功。B 与 B0 两舰的实际地形种子均为 `LocationName.generic.1468`，对照的所有共用包树及所用二进制均相同；唯一的启用差别是 B0 不含 Anti-Rubberband。这个样本两组均通过，不是性能收益证明。因 B0 保留完整内容而减少一个无本轮实证收益的注入，将 **B0** 作为这一轮唯一进入首发交付的组合，而不是要求玩家二选一。

- 固定源与实物：[B0 配置及本地支持](CANDIDATE_EXPANDED_B0.json)，Git `60890d66644d370dc6e7962201cbc01f460b893e`，原 XML `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`；诊断 ZIP `e678736cc547f43e4053ad929001e05f0fec40ee22c7dc06f2d3749e4d074c42` 仅供复核，**不是正式可安装 ZIP**。
- [Bastion F 1.06](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48068325889/job/147484141417)：两进程都回读同一个精确艇名，写档与重载确认 `c966fe759e3f85ccf313f855555da473a235aac601bfcbad42a2c3417bc6e449`（121,233 字节）；真实开局，各维持 20 秒，两次正常结束且退出 0，零硬错。原 Windows ZIP `005541e8919410b7cf2aedc70f62ca8ed3d64e273c5a023d19128aee6222528e`。
- [[LRSS] D-15歼星舰](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48068325889/job/147484141308)：两次由真实主艇对象回传完整 UTF-16（歼星舰码序列 27516, 26143, 33328）。写档与独立重载的 SHA 同为 `e8a157f2e959ff1e39d227d9f5e6b731329b6ad89aaf4d7ef9da5370b4a9a0c3`（289,598 字节）；真实开局各 20 秒、两次退出 0、零硬错。原 Windows ZIP `4d4ed118a23525e534b1565354b4f6bc229c9f7eed6a060b764baa755ab38cce`。
- 两舰均通过 applicable Lua/C# 插件标志和准确文件依赖、无对接问题；没有核验真实客户端 HUD/输入/可视、永久存档迁移、长期卡死、对战联网、人类商店或所有 AI 行为。纯工坊形态拟为 **21 启用＋2 仅订阅**；它的私人 ID、实际下载、游戏启用及发布必须另有原生回执。本分支没改合集、玩家电脑、Steam 订阅或已有冻结首发。

可直接绑定到主线：[B0 精确范围、双艇、同档和 SHA 接收凭证](EXPANDED_B0_RELEASE_EVIDENCE.json)；[含原始失败与单变量对照的永久总凭证](EXPANDED_RUNTIME_EVIDENCE.json)。不要以短期 ZIP 当唯一证据来源。

供接手：运行 `python projects/preplay_2026-12-08/build_expanded.py --check` 复核原顺序、字节 SHA、公开闭包、本地逐文件 hash；`preplay-expanded.yml` 拒绝快照漂移，下载的是实际公开 Workshop，原生验证不采集本机或私人内容。Windows 执行和验收、客户端 HUD/输入/视觉、纯工坊安装形态是三个不同层次。
