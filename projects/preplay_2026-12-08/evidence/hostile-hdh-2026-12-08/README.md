# World NO_BT：单增量高难狩猎
游戏 1.15.34.1。这里只是公开内容的隔离资格审计，不改私人合集、玩家配置，也不等于公开候选已进入默认。

## 为什么是这一项
[高难狩猎（2750789266）](https://steamcommunity.com/sharedfiles/filedetails/?id=2750789266) 1.0.148 原包从 Steam 匿名下载并校验。自身没有 filelist 必需依赖；实时公开页 Required items 同样为空（HTML SHA-256 `2e45bd76e6e9ab7fc48cedd41ce9a881a46ec6b8533d56253a0ceb24dd2a90b6`）。提供原生简中、55 生物定义、35 条任务、两类事件、57 物品、2 afflictions，可给“单人带 AI、强敌强我”补充一层挑战，而不用一起引入新的全局 AI 或军工框架。它不等于增强己方 AI，也不证明单机与长流程平衡。

- 按 filelist 激活的顶层定义、按类别与 ID 去重；允许唯一大小写配对的文件定位。与 World NO_BT 的五个公开原包在这些类别中 **0** 同类同 ID 交集。此处不声称检测了所有内嵌依赖及事件总量冲突。
- 两处真实 Linux 大小写差异：`Characters/Alienhuskdh/` 实物为 `Characters/AlienhuskDH/`，`Characters/Crawlersubspecies/` 实物为 `Characters/crawlerSubspecies/`。没有缺失输入文件；测试按原包，不悄悄改路径。
- 当前 `Missions.xml` 校验：`6686ea603e9c8f5cb8114a9c64dd3a3cedae1eaf87843be80f6804ae7367c694`。原包 filelist：`c5d8b6784ef0b40688533526d02b3d0410b43e99b6145f341c0a6482dbda818a`。指定任务是“爬行者之母歼灭战”，7–10 大爬行者、3–5 爬行者之母，定义奖励 4,000 mk，实际结算未证。
- 原世界基线裸 XML SHA-256 `929123b9e46d14f11a54551086a0736ec0b63572875e2ddf665955ca6d9d4a7a`。增量裸 XML SHA-256 `df5b60d818e9d7bb098a8ff100f5b5340b836261b89420b32c5cc02627c95f54`；其余九个原顺序位置及 Vanilla 不变，只在末尾加这一个公开项。不含其他 A/B 已测试的 QOL/Kubek/EA，也不是 native 私有 ID 预设。

## 用了什么历史成果，为什么不直接抬升
| 候选 | 可复用 | 不能当作当前默认通过的原因 |
|---|---|---|
| 高难狩猎 | 历史 [原始任务结构](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/47984565173) 和敌对路线压力探针已验证一条有内容的候选。 | 老配置有 Barotraumatic + Kubek。游戏 `mission` 命令参数供服务器按**类型**选任务，回显字符串不能证明具体任务被实例化；看真实局内 Mission 名称才算。 |
| Barotraumatic 1.0.282 | [历史修法](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/6efcbc1648524779376a457ee3b0d0aed41075d1) 可复用：移除 Debug TESTevents 注册、修 25 个 Linux 大小写。 | [旧静态报表](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/27c25c3dfd7b4ad21067043b157f7a712ec0482c) 证明的是 `SpawnAction/SpeciesName` 子集。生产文件的 `MonsterEvent/characterfile` 仍有 [实物 15× Watcherold、1× Charybdisdol](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48060074001)，同包缺可识别定义，实际 Linux/Windows 已遇相应错误。不能把删调试项误当作修了生产生成。 |
| Enhanced Pirates / Adaptive Europa | [敌对路线已做](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/2c1c8b449a49a31ad2e35a3b08f4cc9ef9a0e6b9/projects/hostile_ecology_2026-12-08/HOSTILE_PROFILES_V2.md)：修掉旧 API，保留了海盗真实轮次和压力采样，可复用精确补丁。 | 原包需兼容修；EP 与 Better Submarine Upgrades 的 Steam 依赖环、Kubek 补给权、EP/Adaptive 战役导航异常（[定向 A/B](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/2c1c8b449a49a31ad2e35a3b08f4cc9ef9a0e6b9) 保留脚本有 40,432 次栈溢出 / 55 次越界，只停 ShipCommandTweaks 清零）与 1.349x 平均 CPU 档各有边界，不是单增量。 |
| 军工丰度 | [军工原路线](https://github.com/Su-long-ai/barotrauma-workshop-research/tree/addbb71a3c82150b2f48f403e19969eadfbe1fe2/projects/latest_unrestricted_cn_2026-12-07/military_industrial)：Tidebreaker 中文 delta、SAFS hide 与 AdvancedArmor 修补有各自的运行证据；替代 DDA+EK 在重构 VCE 的另一套配置有真回合。 | 替代 DDA+EK 不可直接复用作当前玩家安装：原版 VCE 2.1.0 引用了不兼容的 Immutable9/ItemPrefab.tags；重构 VCE 的 exact 组合不等于原工坊工件。DDA broad Override 与玩家经济仍须选定系统归属。EA 医疗修复只消除了已证范围，一个 Rich 基底又暴露夜店 `scp_m27`，不能泛化。 |
| AVP、XCOM、Evil Fish | 保留主题线压力测试、XCOM 基于 VCE 兼容桥的隔离战役、Evil Fish 15-token 命名空间修法。 | 在原基底消费，不直接叠加：AVP 是三公开根的主题生态，XCOM 替换战役地图及外部框架，Evil Fish 不能带未经判定的 `fishscale` 冲突进以后的 BT 组合。 |

## 实际验收
结论：**HOLD（对接 hull 警告），不进入当前默认／可一键全部启用的集合。** 候选不是崩溃：两轮共 6 个增量/对照样本分两种 seed，实际 Azimuth 均开局，LuaCs、Lua、T.S.M C# 都运行，俱无缺素材／硬内容错误；但 B 在固定一 seed 上可重复出现一个对接警告。

| 实际轮次 | 同一 seed A：原配置 | 同一 seed B：仅加高难狩猎 |
|---|---|---|
| [原始 48068442702](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48068442702) `qyz-world-preflight-07` | PASS，0 对接警告 | 真开局、0 硬错，1 对接警告 |
| [复验 48069226031](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48069226031) `...-07` | PASS，0 对接警告 | 真开局、0 硬错，同类 1 对接警告 |
| 同一复验、反顺序 `...-19` | PASS，0 对接警告 | PASS，0 对接警告 |

首次结果证明 DedicatedServer/服务器设置及九个原包内容哈希、原顺序全部相同，第二轮复制同一批内容指纹。警告来自地图生成阶段，早于日志报告所选 Azimuth；一次紧随 `opdeco_diningtablesmall` 转 Item 提示。**不能说玩家的 Azimuth 本身哪里坏了。** 后续若要恢复候选，先定位该 seed 具体 outpost/dock 或 wreck 组合，既不能靠删日志，也不能因此替换玩家潜艇。然后用相关真实战役路线复测对接、通行和撤离。

定向尝试使用合法 `Monster` 类型，游戏实际回显 `Monster,KingOfTheHull` 并提示找不到适配任务后强制 fallback；没有出现该候选的真实 Mission 实例，判 **NOT_PROVEN**。更合适的下一个验收点是从战役导航台实际接取并开局，再核对选中任务名、两种实际生成和奖励/声望。不要重跑只会确认命令回显的探针。对比能回答“这项能否作为默认”所需的保守边界，不阻塞已通过独立证据的首发其他组合。

原始 [首测 JSON](RESULT-48068442702.json)、[复验 JSON](RESULT-48069226031.json) 与 [SHA/分类收据](RECEIPT.json) 不依赖 Actions 工件保留期继续可读。完整日志仍在各 run 对应 artifact，绝不提交公开工坊原包。

无论正负结果，客户端、单人 AI 鉴定、持续会战稳定性、完整过关、奖励／声望结算及真实私有 ID 的组合均不在本测试范围。
