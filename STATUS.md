# 项目当前状态

> 本文件是全仓库唯一的人类可读当前状态入口。更新日期：2026-12-08。机器读取请使用同目录的 STATUS.json。

## 一句话结论

Barotrauma 1.15.34.1 的一键开箱包已经构建，私人 Steam 合集已通过所有者登录态核验；但全局 FULL / COMBAT / FLEET 的运行时证据存在 profile hash 过期问题，当前一键 ZIP 的精确组合客户端验收也尚未在发布状态文件中得到明确证明。因此：**交付包已形成，不能把所有组合都称为最终验收完成。**

## 当前权威分支

| 层级 | 分支 | 当前用途 | 审计快照 SHA |
|---|---|---|---|
| 默认入口 | main | 历史研究基线 + 仓库规范入口 | 79febfbe |
| 集成 | integration/cloud-continuation-2026-12-08 | 跨路线组合、全局门禁 | 0f6a045d |
| 当前发布 | release/one-click-2026-12-08 | 一键包、配置、中文支持、Steam 清单 | e773d2cb |

**重要：main 与 integration 已分叉，不能直接把 main 整体合入或重置。** 表内 SHA 与文件数是治理文档提交前的审计快照；后续仅文档提交不会改变当时记录的发布包内容。 main 有 77 个独有文件（主要是旧研究工作流），发布分支有 809 个独有文件。发布分支比 integration 多 2 个提交、没有落后提交。历史内容必须先盘点、归档和映射，再做分支收敛。

- [当前一键发布说明](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/README_CN.md)
- [当前发布摘要 JSON](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/RELEASE_SUMMARY_V1.json)
- [当前集成状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/integration/cloud-continuation-2026-12-08/projects/cloud_integration_2026-12-08/STATUS.md)
- [全局静态兼容审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/global_compat/results/GLOBAL_STATIC_AUDIT_V1.md)

## 发布包与私人合集

| 项目 | 当前事实 |
|---|---:|
| 游戏版本 | 1.15.34.1 |
| 一键 ZIP | 已构建 |
| 发布配置条目 | 35（Vanilla 1 + Workshop 26 + 本地支持包 8） |
| 默认 Workshop 项目 | 26 |
| 默认本地支持包 | 8 |
| 默认舰队玩家船 | 7 艘 |
| DTV-N | Workshop 下载后生成第 8 艘本地中文包 |
| Steam 合集 | [3852311895](https://steamcommunity.com/sharedfiles/filedetails/?id=3852311895) |
| 合集可见性 | **Private** |
| Steam 实际成员 | 166 |
| 云端清单成员 | 154 / 154 存在 |
| 额外私人自制支持包 | 12 |
| 缺失 / 重复 / 本次变更 | 0 / 0 / 0 |

Steam 核验使用合集所有者登录态下的 Facepunch.Steamworks / ISteamUGC 查询。没有删除成员、没有改变隐私，也没有修改合集内容。私人支持包 ID 不写入公开报告。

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
2. 对当前一键 ZIP 的实际默认配置做一次精确组合客户端 smoke：新战役、进入可玩场景、中文可见文本、存档/重载、日志错误。
3. 对需要 Home & Harbor 的配置确认 DLC 已拥有并启用。
4. 继续处理 Kubek 等少量硬编码运行时英文；不宣称整个组合 100% 无英文。
5. 对 main 的 77 个独有文件做保留/归档/替代映射；在此之前不删除旧工作流、不强制重置分支。

## 研究范围数字不要混用

- 1,488：早期双榜 Top 1000 合并候选池，是历史受限候选集。
- 7,033：后续 unrestricted 研究状态记录的 913 页发现快照，是另一套更广的发现数据。
- 154：当前云端公开 Workshop 清单成员。
- 166：Steam 私人合集实际成员，含 12 个额外私人支持包。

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
