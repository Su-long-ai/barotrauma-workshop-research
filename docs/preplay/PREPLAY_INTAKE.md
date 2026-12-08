# 唯一合集：游玩前准入与路线吸收

**候选不限来源或数量，默认列表只收游玩前门禁全部通过的内容。** 本页区分已吸收的候选、两套大型未交付组合，以及首发专服验收版。只维护现有私人 Steam 合集 3852311895；没有在这轮改成员、订阅清单、可见性或用户正在玩的配置。

[B0 当前已交付](collection/README.md) · [本轮 B1 两项隔离选型](#2026-12-08-横向决策只试两项不改已发-b0) · [探索底座历史记录](world-first/README.md)

## 大型候选的状态（不是首发）

| 配置 | 内容 | 已知排除 |
|---|---:|---|
| [丰富版](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/75fc2e024a1b7c316908010e1559b664bb1ce21b/projects/preplay_2026-12-08/CANDIDATE.json) | 31 项＝Vanilla 1＋Workshop 23＋本地 7 | 欧若拉 MK-X、奇点级（DLC Prefab 缺失）、Artifacts and Ruins Enhanced 与对应中文增量（内容/DLC 门禁未补齐） |
| [保守排障版](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/75fc2e024a1b7c316908010e1559b664bb1ce21b/projects/preplay_2026-12-08/CANDIDATE_SAFE.json) | 27 项＝Vanilla 1＋Workshop 21＋本地 5 | 再暂去 T.S.M、New Wrecks 和两个对应本地增量；用于定位问题，不证明这两项不兼容 |

- **Steam 已读证据**：北京时间 19:55 的所有者只读 Steamworks 查询核实了 **30/30 个公开项目**。丰富版软依赖递归覆盖 25 个项目、13 条边；额外的 M&S 与 3846835191 都在私人合集订阅列表中，但没有放入启用配置。保守版 21 个项目、8 条边，没有启用表之外的软依赖。这覆盖本次查询范围，不是 154 个旧目录条目的全量依赖状态，也不表示 Steam 玩家账户已实际下载每项。
- **软边不等于引擎启动要求**：New Wrecks 和 M&S 在工坊有互指软边。[世界路线 V6](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/7136a0208dc21d4159eb3459a45bc21aa849b1a2/projects/world_exploration_2026-12-08/cloud_new_wrecks_main_campaign/MAIN_V6_CAMPAIGN_GATE.json)已实测启用 New Wrecks、不启用 M&S 的新战役、开局、重载均通过；不能把这份范围证据迁给丰富版。旧网页 429 只保留为历史，不再是此次候选工坊依赖结论。
- **早期诊断（下述不是最新结论）**：[首次两套精确校验](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48054998108)的公开依赖检查两项通过。两套完整 Workshop 下载后，Windows 校验均在进入运行测试前因 Steam 预建目录触发探针错误。不能据此判定 MOD 不兼容。[第二次校验](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48055449863)已越过目录问题，确认 Windows 专服 1.15.34.1 与两个配置的文件依赖；仍未通过专服启动、未证明真实开局或客户端通过。[候选分支](https://github.com/Su-long-ai/barotrauma-workshop-research/tree/audit/preplay-2026-12-08)保留后续同哈希运行证据。要进入唯一默认组合，必须以本轮精确配置对应的可核实结果为准。

- **后续真运行**：旧大组合已完成特定样本的 Windows 首次开局；更换场景后 rich 与另一套 compact 均命中 EA 医疗商人缺物品。早期 CI 工具故障不是 mod 缺陷，这一条后续缺物品则是引擎实际观测。新世界首版不启用 EA。详见 [Windows 原始通过与失败对照](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/dd7a083fceff9e256ca3770d64856d4e85d994ee/projects/preplay_2026-12-08/windows_evidence/README.md)、[按五艘舰及各组合记账](https://github.com/Su-long-ai/barotrauma-workshop-research/tree/af49053c99cbd38f412256278118b5564baab17e/projects/preplay_2026-12-08/evidence/fleet-exact-2026-12-08)。

## 与旧 19 项版的关系

这里的旧 19 是当时 Steam V1.1 的 18 个已回读项目再加 Kubek，不是本机「17 Workshop＋DLC＋QuickBuyAll」的 19 项，也不是 NEUTRAL V4 Git XML 的 18 项。丰富版保留旧 Steam Workshop ID **13/19**，新增 10；保守版保留 **12/19**，新增 9。原 Barotraumatic 和 EA 的两份私人 Workshop 汉化由新版对应本地中文增量承接，作用仍在，但 ID 不同。两版不启用 M&S、ARE、Shadow Culling 及旧设置汉化；保守版另外不启用 T.S.M。用户本机 DLC、QuickBuyAll 都不在自动改动范围。

## 用已有成果继续，不重做选包

[按 Mod 查历史实测和配包](HISTORICAL_ACCEPTANCE.md) · [逐模组验收表](HISTORICAL_MOD_ACCEPTANCE.csv)。按固定的验收源核实，rich 23/23、safe 21/21 个 Workshop 包有直接或历史同组运行记录；这不等于当前配置验收。早期快照未列出的 3D、QOL、DDA/EK 和世界实测已经补进新表，不改写旧快照。

- [当前 154 项去向](PREPLAY_CANDIDATE_STATUS.csv)：按 Workshop ID 查看旧分类、在两套配置中的顺序或阻塞原因。
- [原始账本快照](PREPLAY_SOURCE_SNAPSHOT_2026-12-08.tar.gz)：不可变，含**完整**旧目录 154 项、七条专题及早期通用来源的 246 个固定提交/行链接、旧目录之外的 1,581 项完整候选数据、历史说明、输入清单和复现脚本。额外候选中 7 项有专项运行/强证据，53 项有专项或静态证据，其余按路线索引待查；优先级不是准入。历史私有支持包只以 12 项聚合表示，不包含 ID。
- [来源与哈希](PREPLAY_SOURCES.json)：五个发布候选相关文件绑定实际远端 Git blob。另含世界 V6 XML 与运行、旧原始清单、三个生成文件及压缩包内容的 SHA256。候选范围开放，不声称扫完 Steam。

**硬门禁**：真实下载与版本、配置文件和准确顺序、引擎/本地必需依赖闭包、冲突/缺件、中文与可观察错误、安装器、同哈希运行及真实开局分别验证。还有必须用户实玩才得知的内容时明确列为后续，不能冒充通过；任何实际检查不得关游戏、切前台或覆盖正在玩的配置。

## 2026-12-08 横向决策：只试两项，不改已发 B0

**[B0 已交付](collection/README.md)**：同一私人合集仍为 23 项（21 启用＋2 只订）。[逐项路线归属](collection/B0-route-membership.json)列出已纳入的公开包和未纳入的路线；不表示每条路线都已验收。[T.S.M 的受控敌对任务证据](b0-authored-encounter/README.md)已确认生成真实敌体和受控目标状态变化；该结果不是玩家实战通关、奖励到账或正常撤离。

**B1 为隔离试验，不是发布。** 只在 B0 上增加两项，不删或重排旧成员：若日后通过且另行发布，才是 23 启用＋2 只订；目前 Steam、B0 预设和玩家存档均不因 B1 改动。

| B1 增量 | 选择依据 | 当前边界 |
|---|---|---|
| [海夜曲护航型无人机母舰 `3330701878`](https://steamcommunity.com/sharedfiles/filedetails/?id=3330701878) | 原生中文，1.0.79 / 1.15.34.1；补上 B0 两艘强舰没有的无人机航母玩法。旧 [FLEET V4](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/88f6c34c3bf7cfc4195dff2a88a731faf7d78487/projects/latest_unrestricted_cn_2026-12-07/fleet/runtime_full_v4_v1/RESULT.json)实际选中「海夜曲级洋誓歌号」并开局；[公开工坊依赖回执](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/75fc2e024a1b7c316908010e1559b664bb1ce21b/projects/preplay_2026-12-08/STEAM_REQUIRED_ITEMS_LIVE_2026-12-08.json)无 Required Items | 不外推旧运行到新整组。B1 需确认当前实物、命名船体、缺件和新档/同档重入 |
| [Simple Scannable Plants `3701257910`](https://steamcommunity.com/sharedfiles/filedetails/?id=3701257910) | 1.1 / 文件声明 1.12.7.0，只用两个 XML 为带 plant 标签的野生植物接入原生矿物扫描，无脚本、无覆盖、无新增可见词；工坊说明未列依赖，[旧隔离专服](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/47978170337)已在 1.15.34.1 真开局 | 声明版本较旧；不承诺客户端扫描画面或每个自定义植物都能显示 |

[B1 的冻结候选与锁定规则](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/7a2e3922da123653a19a0d6984372316de6bbf77/docs/preplay/b1/STATE.md)绑定源码 `7a2e3922da123653a19a0d6984372316de6bbf77`、profile SHA-256 `1f8cd74dac43b4ca2f7fcaa8618b6f29a31418ced8de63d47d57f471b901949e` 和[一次真实 Windows 组合验证](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48085464492)。先做原始包与闭包核验，再做开局和同档重入；遇单项阻塞单独回退，不重跑 154 个历史条目。

### 旧目录 154 ＋额外 11：逐项证据仍查原表

以同一 [165 行历史表](HISTORICAL_MOD_ACCEPTANCE.csv)的 Workshop ID、`原154目录` 和证据等级，联合 [B0 公开成员/只订](collection/B0-route-membership.json)与上述两项本轮决定分类；只做此轮决策分区，不复制旧表或替它改旧证据。旧表的 29 项专项实证、21 项真实同组、115 项尚无严格绑定，不是当前兼容通过数。

| 互斥去向（按表序取首次命中） | 旧公开 154 | 额外实测索引 11 |
|---|---:|---:|
| B0 已交付，公开启用 | 15 | 0 |
| B0 已交付，仅订阅 | 2 | 0 |
| B1 隔离试验，本轮只选上表两项 | 1 | 1 |
| 明确阻塞或替代前置 | 9 | 0 |
| 已有专项或同组运行，仅作备选 | 14 | 10 |
| 已有路线分类，但无同品验收 | 13 | 0 |
| 仍缺证据，不判淘汰 | 100 | 0 |
| **合计** | **154** | **11** |

- 明确阻塞/替代前置：`2518816103`（怪物生成引用）、`2764968387`（商人物品）、`2911269447` / `3851110956`（无 DLC 材料缺口）、`3169653196` / `3218219821`（分别看 AA 和 ARE 自己的资源/中文门槛，非同一项）、`3413495302`（已有按键冲突）、`3574799606`（工坊列旧 C# 依赖）、`3715230190`（已有医疗 UI 替代且原项中文未闭合）。
- 运行备选保留上述历史等级，另补记 [AutoRecycleLoot `3819670743` 独立开局](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/47976237074)，它会改变掉落经济，暂不混入。ConditionBars `3847124130` 保留 4 键中文和旧专服证据，等专门客户端需求；军工和性能线不因这次挑两项而作废。
- 只有路线分类的 13 个 ID 可从 [旧表一览](PREPLAY_CANDIDATE_STATUS.csv)按 ID 交叉读取：`2532991202`、`3211134748`、`3272104490`、`3561979908`、`3578631758`、`3618710101`、`3659141035`、`3744761298`、`3775883833`、`3804378948`、`3816533832`、`3846673823`、`3850130219`。旧 165 行之外的 [Wave 6](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/47974418989) 与 [Wave 7](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/47976237074) 还提供若干独立备选证据，不加入这两个分母：AI Gear Up 的 Kubek 补给职责、制作配方及遗迹手持屏全部覆盖，都不该拖住本轮。

## 复现与保持更新

从完整 clone 取出固定证据提交；用 [构建脚本](rebuild_preplay_main_bundle.py)重复生成，纯读 Git 对象：

```sh
python rebuild_preplay_main_bundle.py --repo /path/to/clone \
  --history PREPLAY_SOURCE_SNAPSHOT_2026-12-08.tar.gz --out /tmp/baro-intake
```

压缩包内的 `build_preplay_intake.py` 与历史 receipt 可单独重建 154 项与 1,581 项的原始账本。更新候选时保留历史快照，更新新配置与证据引用，重新验证同一配置实际结果；不通过覆盖旧记录来“清”门禁。
