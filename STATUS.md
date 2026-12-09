# 项目当前状态

> 本文件是全仓库唯一的人类可读当前状态入口。更新日期：2026-12-10。B0 交付事实仍以本页与 Steam owner receipt 为准；B1 开发事实唯一认 docs/governance/PRODUCT_TARGET.json 和 PRODUCT_EXECUTION_PLAN.json。

## 一句话结论

**唯一私人合集 B0 已收敛并独立回读，实际 23 项（21 启用 + 2 只订）。现在可点「订阅全部」，按同版原生预设应用。两艘强舰与原版 Azimuth 均有新档/同档重入证据；专服不是玩家客户端画面。** [168 项逐项盘点、扩展组合真实开局与下一步](docs/preplay/collection/README.md)。下文单列已验证的探索底座。

## 当前产品主线：B0 稳定基线 + 唯一 B1 候选

- **B0**：唯一私人 Steam 合集 `3852311895`，Private，23 项订阅 / 21 项启用 / 2 项仅订阅依赖。B0 是回滚基线；本次 B1 候选变更没有修改 Steam 合集。
- **B1**：唯一开发产品候选，当前产品修订号 **19**。方向已切换为 **中文优先 + 最新支持版本 + 大型全面但少而精 + replacement-first / low-churn**。候选发现不设上限；正式 B1 默认 replacement-first，但真正高价值的大型 Mod 可通过机器化例外净增加。

| B1 批次 | 阶段 | 当前含义 |
|---|---|---|
| military-core | RUNTIME_PASS | revision-19 exact final 超集已在 1.15.38.1 真实 server/round start，军工组合不扩张 |
| hostile-counterbalance | RUNTIME_PASS | AVP、AdvancedArmor bridge 与 Barotraumatic 自然事件语义已在 1.15.38.1 闭合；BT 后置 harness 故障不借作 G7 稳定性证据 |
| fleet-expansion | RUNTIME_PASS | DTV-N exact runtime/G6/SP1 均 PASS_EXACT；高分辨率 SP1 以 194/155 个主探针样本闭合，未放宽数值阈值 |
| qol-client-cn | RUNTIME_PASS | 当前精简 UI 组合已在 exact final 运行；LuaCs/BetterHealthUI 当前树已纳入同一 39 包身份，图形客户端仍由 owner 验收 |
| qol-utility-expansion | RUNTIME_PASS | More Orders 保留并随 exact final 重绑定；Medical Icons 继续移出默认 |

**B1_FINAL revision-19 已恢复到 RUNTIME_PASS。** 精确组合仍为 **26 个 Workshop + 13 个本地支持（39 个非原版包，含 Vanilla 共 40 节点）**，composition SHA-256 仍为 `c1da60d606a17958b2856465eb1c9fc5c8d53f3848d5fac71c45ad406de55edd`。exact run `48375514944` 已在实际 **1.15.38.1** campaign save 上证明 Bastion 与 DTV-N 均可 server/round start、舰体身份匹配、hard error=0；同一 final 超集 receipt 已绑定五个产品批次。DTV-N G6 run `48370465270` 已提升为 PASS_EXACT：A→B、保存、独立进程在 B 重载、再 B→C，三份 save 均为 1.15.38.1。G7 复用也已严格闭合：当前 exact identity 与成功的 8-cycle run `48370713491` 使用相同 Windows server SHA，39/39 package tree SHA 全相等、零漂移。Required Items 递归闭包为 **26→26，missing=[]**，因此未来 B1 交付仍是 **39 个合集成员**、不再携带 B0 两个历史只订项。B0 回滚与 Steam 当前状态均未改。

机器事实源：
- [唯一 B1 批次与最终组合状态](docs/governance/PRODUCT_TARGET.json)
- [六条工作线、下游消费者与唯一 Steam 交付目标](docs/governance/PRODUCT_EXECUTION_PLAN.json)
- [产品方向与 PR 机器门禁](docs/governance/PRODUCT_PROGRESS_GATE.md)

后续只推进这一个 B1：冻结 revision-19 的 26 Workshop + 13 support 精确组合。**机器侧 exact runtime、dependency closure、SP1、semantic G4、DTV-N G6、8-cycle G7 与 machine G8 已全部闭合。** 当前只剩唯一新增 `QYZ DTV-N CN Runtime 1.0` 的 owner/private Workshop 绑定、Windows 图形客户端验收，以及这些前置闭合后对现有私人合集 3852311895 的 39-member 更新与双回读；新候选不自动进入默认。

**探索底座历史：** [World NO_BT](docs/preplay/world-first/README.md) 是本版使用的较小世界组合，不是另一个合集。原始 5 公开/4 自制的专服与本机只读预检可追溯；11 项是当时的订阅范围（仅 9 启用）。35 与 36 项的旧大型安装包保留在历史分支，不能替代 B0。

在[旧候选准入表](docs/preplay/PREPLAY_INTAKE.md)中，rich 的 23、safe 的 21 是两套历史实验的 Workshop 启用数。现在的 23/21 是**同一份 B0** 的实际订阅/启用数，与那两套实验无关。逐路线看[首发成员与游玩门槛](docs/ROUTE_INDEX.md)。

## 当前权威分支

| 想核对什么 | 权威入口 |
|---|---|
| 产品目标、B1 批次与晋级 | 默认分支 main；[PRODUCT_TARGET](docs/governance/PRODUCT_TARGET.json) · [执行计划](docs/governance/PRODUCT_EXECUTION_PLAN.json) · [机器门禁](docs/governance/PRODUCT_PROGRESS_GATE.md) |
| 项目说明、规则与历史 | 默认分支 main；[历史差异盘点](docs/BRANCH_RECONCILIATION.md) |
| 跨路线集成与组合晋级 | [集成状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/integration/cloud-continuation-2026-12-08/projects/cloud_integration_2026-12-08/STATUS.md) · [全局静态审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/integration/cloud-continuation-2026-12-08/global_compat/results/GLOBAL_STATIC_AUDIT_V1.md) |
| 当前私人合集 B0 的成员、预设与证据 | [所有者最终回读、专服、预设与未验证范围](docs/preplay/collection/README.md) |
| 较早 35/36 项 ZIP、配置和中文支持（非当前工坊默认） | [中文安装说明](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/README_CN.md) · [发布摘要](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/RELEASE_SUMMARY_V1.json) |

两个工作分支与 main 的职责不同；main 与 integration 分叉，不做强行重置或整分支合并。STATUS.json 中的 authority 快照字段用于审计追溯，而不是当前分支头。

## 较早的两套大型发布配置：精确证据

| 配置 | 组成 | 静态 / 安装器烟测 | 精确运行状况 |
|---|---|---|---|
| [MAIN](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/one_click_exact_audit_2026-12-08/ONE_CLICK_EXACT_GATE_V1.json) | 35 项：Vanilla 1 + Workshop 26 + 本地包 8；7 艘 | 0 硬错误、18 警告；安装器 PASS | Dedicated Server、真实 round-start 未执行；Windows 客户端／战役验收待补 |
| [FLEET_8](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/one_click_exact_audit_2026-12-08/ONE_CLICK_FLEET_8_GATE_V1.json) | 36 项：Vanilla 1 + Workshop 26 + 本地包 9；准备 DTV-N 后 8 艘 | 0 硬错误、18 警告；生成和安装准备 PASS | Dedicated Server、真实 round-start 未执行；Windows 客户端／战役验收待补 |

[对照两个报告及剩余阻塞](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/one_click_exact_audit_2026-12-08/README_CN.md)。两套配置的 Workshop filelist 必需依赖及本地必需依赖闭包在该轮静态审计中通过；Steam 页面 Required Items 仍因 HTTP 429 未确认。舰船探针中的 DLC Prefab 缺失另行处理，不把 Home & Harbor 静默改成默认硬要求。

## 发布包与私人合集

| 项目 | 当前事实 |
|---|---:|
| 游戏版本 | 1.15.38.1 |
| 一键 ZIP | 已构建 |
| Steam 合集 | [3852311895](https://steamcommunity.com/sharedfiles/filedetails/?id=3852311895) |
| 合集可见性 | **Private** |
| Steam 实际成员 | **23（原 168 移出 145、无新增；没有取消任何玩家订阅）** |
| 本版公开成员 | 17 / 17 存在 |
| 私人自制支持 | 6 / 6 存在 |
| 本版缺失 / 额外 / 重复 | 0 / 0 / 0；19 条工坊依赖边全部闭合 |

Steam 所有者执行后两次回读，并由独立 Steamworks 进程再次双读；保留成员相对顺序不变。145 项只移出合集，不取消个人订阅，不删除工坊条目、不改当前游戏。私人支持包 ID 不写入公开报告。

**合集维护原则（当前用户决策）：全项目只维护这一个 Private Steam 合集 3852311895，不另建可选合集。** 研究候选在库中继续；玩家所订清单须与已证交付一致，23 个可订成员不是 23 个同时启用。保留/新增成员必须有分类、中文状态、依赖与兼容证据。

## 全局验证门禁

全局静态组合审计为 PASS，但静态 PASS 不等于运行时 PASS。

| 组合 | 静态组成 | 晋级状态 | 当前原因 |
|---|---|---|---|
| CORE | PASS | READY | 当前基线可作为稳定起点 |
| FULL | PASS | BLOCKED | Windows runtime 与 round-start 证据 hash 过期 |
| COMBAT | PASS | BLOCKED | Windows runtime 与 round-start 证据 hash 过期 |
| FLEET | PASS | BLOCKED | runtime / round-start hash 过期，舰船 round probe 缺失或过期 |
| EXPERIMENTAL | 分项 PASS | ISOLATED_EXPERIMENTAL | 只允许隔离测试，不自动进入默认配置 |

**组合口径提醒：** CORE / FULL / COMBAT / FLEET 描述的是 global_compat 中各自的组合 profile，不自动等于发布目录里的 QYZ_ONE_CLICK_MAIN_V1.xml。除非配置内容和 profile SHA256 完全对应，不得把某一组合的 READY/PASS 套用到当前一键 ZIP。

## 当前需要继续完成的工作

现在只围绕 revision-19 的唯一 B1_FINAL 收尾，不再把“扩候选、补更多 Mod、重跑所有历史路线”当主线：

1. exact runtime、DTV-N G6、8-cycle G7、39-member Required Items 闭包、SP1、semantic G4 与 machine G8 均已闭合；不再做无漂移机器重测。
2. 12 个旧 owner/local support 绑定已证明可精确复用；新增 `QYZ DTV-N CN Runtime 1.0` 的精确发布前置也已冻结（tree SHA `185d472bbbe47fa0f83f3a10f05e53b820e25738330838d979858e2704256d64`）。现在只差 owner 会话把这份已验证字节发布/绑定为 1 个 Private Workshop 项并 DownloadAsync 回读比对；support 准备阶段不改合集。
3. 由用户在 Windows 图形客户端完成最终 UI、热键、中文、DTV-N 实战与帧节奏验收；这两项 owner gate 闭合后才更新现有私人合集到 39 项并执行双回读。机器不得替代视觉结论。
4. 发现新候选时先做“是否值得替换当前项”的比较；若候选确实是高覆盖、深度高、成熟、中文条件好、依赖简单、不可替代且低维护的大型 Mod，可带例外净增加，不因 30/47 这两个数字直接淘汰。
5. Workshop 漂移只重验受影响证据；不因无关更新触发全组合重测。

## 研究范围数字不要混用

- 1,488：早期双榜 Top 1000 合并候选池，是历史受限候选集。
- 7,033：后续 unrestricted 研究状态记录的 913 页发现快照，是另一套更广的发现数据。
- 154：历史研究目录的公开 Workshop 清单，非当前首发。
- 166 → 168 → 23：同一私人合集各阶段实际成员；最后一次为 17 公开 + 6 私人，保留 21 个启用项目和 2 个只订依赖。

这些数字代表不同层级，不能互相替代。当前交付只认首发页的 B0 冻结配方和最终 owner 回读。历史发布清单不代表当前 Steam。

## 快速入口

- [仓库结构与事实源规则](docs/REPOSITORY_GUIDE.md)
- [Agent 工作规范](AGENTS.md)
- [路线状态索引](docs/ROUTE_INDEX.md)
- [协作与提交规范](docs/WORKFLOW_STANDARD.md)
- [分支与工作流收敛清单](docs/BRANCH_RECONCILIATION.md)
- [机器可读状态](STATUS.json)

---
更新规则：任何影响发布、组合晋级、Steam 清单或路线状态的变更，都必须同步更新 STATUS.json、STATUS.md 或对应路线 STATE.md，并附可复核证据。
