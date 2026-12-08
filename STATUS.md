# 项目当前状态

> 本文件是全仓库唯一的人类可读当前状态入口。更新日期：2026-12-08。机器读取请使用同目录的 STATUS.json。

## 一句话结论

**唯一首发选定 B0（21 启用 + 2 只订）：两艘强舰各自新档/同档重入已过。Steam 实际仍 168 项，尚未收敛为目标 23，因此目前不要点全订。** [168 项逐项盘点、扩展组合真实开局与下一步](docs/preplay/collection/README.md)。下文单列已验证的探索底座。

**探索底座为[中文探索版 World NO_BT](docs/preplay/world-first/README.md)**：原版 Azimuth、5 个工坊项目、4 个自有本地中文包。Windows/Linux 专服、既有 LuaCs 本机设置的专服复验、玩家机上最终 V2 文件只读预检均通过（没有动游戏）。这只是可用的私发过渡包；四个自有汉化的工坊实物和依赖已经核对，现有唯一私人合集涵盖已测世界配方11/11。11是该配方依赖闭包而非最终成员已定，更丰富整组正在另验，168的完整目录不代表已可玩。原生九项配置与精确版本运行另行验收。客户端画面另未测试。旧 35 项主配置和 36 项八舰配置保留，均未完成各自精确组合的运行验收。现有私人合集中 168 是可订阅成员数，不是同时启用数量。

下一版合集的[游玩前准入、旧目录去向与候选证据](docs/preplay/PREPLAY_INTAKE.md)已建立独立跟踪入口；23 和 21 指候选配置的 Workshop 数，不代表已改 Steam 或替换发布 ZIP。

## 当前权威分支

| 想核对什么 | 权威入口 |
|---|---|
| 项目说明、规则与历史 | 默认分支 main；[历史差异盘点](docs/BRANCH_RECONCILIATION.md) |
| 跨路线集成与组合晋级 | [集成状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/integration/cloud-continuation-2026-12-08/projects/cloud_integration_2026-12-08/STATUS.md) · [全局静态审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/integration/cloud-continuation-2026-12-08/global_compat/results/GLOBAL_STATIC_AUDIT_V1.md) |
| 实际交付的 ZIP、配置、中文支持与订阅清单 | [中文安装说明](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/README_CN.md) · [发布摘要](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/RELEASE_SUMMARY_V1.json) |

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
| 游戏版本 | 1.15.34.1 |
| 一键 ZIP | 已构建 |
| Steam 合集 | [3852311895](https://steamcommunity.com/sharedfiles/filedetails/?id=3852311895) |
| 合集可见性 | **Private** |
| Steam 实际成员 | 168（原 166 个全部保留） |
| 云端清单成员 | 154 / 154 存在 |
| 额外私人自制支持包 | 14（既有 12、新增 2） |
| 本版 11 项缺失 / 重复 / 本次增加 | 0 / 0 / 2 |

Steam 核验使用合集所有者登录态下的 Facepunch.Steamworks / ISteamUGC 查询。本次新增两个自有 Private 工坊项（LuaCs-only、ADV）；New Wrecks、T.S.M 复用。未删除成员，未改变隐私、订阅或正在使用的游戏配置。私人支持包 ID 不写入公开报告。

**合集维护原则（当前用户决策）：全项目只维护这一个 Private Steam 合集 3852311895，不另建可选合集。** 合集是一次性订阅目录，可包含已分类的可选内容；默认开箱配置只启用通过精确配置验收的稳定内容，不能把 168 个订阅目录成员等同于 168 个同时启用的 Mod。保留/新增成员必须有分类、中文状态、依赖与兼容证据。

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

1. 为 FULL、COMBAT、FLEET 重新生成与当前 profile **精确 hash 匹配**的 Windows runtime 和 round-start 证据。
2. 分别为 MAIN 与 FLEET_8 补齐精确 SHA 对应的 Windows Dedicated Server、真实 round-start 和 Windows 客户端烟测。客户端检查新战役、可玩场景、中文可见文本、存档/重载、日志错误。
3. 对需要 Home & Harbor 的配置确认 DLC 已拥有并启用。
4. 继续处理 Kubek 等少量硬编码运行时英文；不宣称整个组合 100% 无英文。
5. 旧工作流按[历史差异盘点](docs/BRANCH_RECONCILIATION.md)跟进；没有等价和回归证据前，保留历史工作流，不强制重置分支。

## 研究范围数字不要混用

- 1,488：早期双榜 Top 1000 合并候选池，是历史受限候选集。
- 7,033：后续 unrestricted 研究状态记录的 913 页发现快照，是另一套更广的发现数据。
- 154：当前云端公开 Workshop 清单成员。
- 166：本轮发布前的 Steam 私人合集成员快照；现为 168（154 个原公开项与 14 个私人支持）。世界基线实际需要其中 11 个，游戏中只启用 9 个；扩大整组与候选分流仍在验证。

这些数字代表不同层级，不能互相替代。当前一键发布的实际内容以发布分支的 COLLECTION_MANIFEST_V2.csv 和发布配置为准。

## 快速入口

- [仓库结构与事实源规则](docs/REPOSITORY_GUIDE.md)
- [Agent 工作规范](AGENTS.md)
- [路线状态索引](docs/ROUTE_INDEX.md)
- [协作与提交规范](docs/WORKFLOW_STANDARD.md)
- [分支与工作流收敛清单](docs/BRANCH_RECONCILIATION.md)
- [机器可读状态](STATUS.json)

---
更新规则：任何影响发布、组合晋级、Steam 清单或路线状态的变更，都必须同步更新 STATUS.json、STATUS.md 或对应路线 STATE.md，并附可复核证据。
