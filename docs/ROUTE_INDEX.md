# 路线状态索引

> 全局概览以根目录 STATUS.md / STATUS.json 为准。本页是可点击导航，不替代路线原始证据。路线资料当前主要位于 release/one-click-2026-12-08 分支；跨路线门禁位于 integration / release 分支。

## 一眼看懂

| 路线 | 当前默认/基线 | 当前状态 | 当前证据入口 |
|---|---|---|---|
| 发布与一键安装 | 35 条目配置：Vanilla 1 + Workshop 26 + 本地支持包 8 | ZIP 已构建；当前 ZIP 精确组合客户端验收需单独确认 | [发布说明](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/README_CN.md) · [发布摘要](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/RELEASE_SUMMARY_V1.json) |
| 全局兼容 | CORE / FULL / COMBAT / FLEET / EXPERIMENTAL | 静态 PASS；CORE READY；FULL、COMBAT、FLEET BLOCKED | [全局静态审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/global_compat/results/GLOBAL_STATIC_AUDIT_V1.md) · [组合矩阵](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/global_compat/COMBINATION_MATRIX_V1.json) |
| 超级潜艇与舰队 | 默认 7 艘；DTV-N 下载后生成第 8 艘 | 默认发布配置与大规模静态候选排名分开；静态排名不等于驾驶验收 | [舰队当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/fleet/STATE.md) · [舰队静态总览](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/fleet/final_complete/FLEET_STATIC_MANIFEST_V3.md) |
| 军工 | Enhanced Armaments 当前基线 | DDA/VCE 与扩展军工组合继续受兼容、中文和客户端门禁约束 | [军工当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/military_industrial/STATE.md) · [V1 决策证据](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/military_industrial/STATE_V1.md) · [跨路线 hardening](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/military_industrial/hardening/crossroute_v1/REPORT.md) |
| 敌对生态 | Barotraumatic + Kubek 基线 | 增强海盗、Adaptive Europa 等保持分层/隔离验证，不自动晋级 | [敌对路线状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/hostile_ecology_2026-12-08/STATE.md) · [最新运行轮次](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/hostile_ecology_2026-12-08/ROUND_06_WAVE2.md) |
| 世界与探索 | Barotraumatic、ARE、Astrobiology、New Wrecks、Beacons、T.S.M | 默认内容已组合；重叠和大型替代路线继续隔离 | [世界路线当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/world_exploration_2026-12-08/STATE.md) · [路线 README](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/world_exploration_2026-12-08/README.md) · [V2 静态审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/world_exploration_2026-12-08/cloud_static_v2/WORLD_STATIC_AUDIT_V2.json) |
| QOL / UI | BetterHealthUI、QuickInventoryKeys、BetterFabricatorUI、物品属性显示 | 默认包已选定部分；ConditionBars、Crew Health Display 等仍需对应验收 | [QOL 当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/qol_2026-12-08/STATE.md) · [历史 V4 路线证据](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/qol/STATE.md) · [新路线静态审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/qol_2026-12-08/QOL_STATIC_AUDIT_V1.md) |
| 中文与本地化 | QYZ 本地支持包 + Mod 自带中文 | 已覆盖主要包；硬编码运行时文本仍需检查，不宣称全组合无英文 | [本地化当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/localization_closure_2026-12-08/STATE.md) · [扫描汇总](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/localization_closure_2026-12-08/results/STATUS.md) · [支持包清单](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/localization_closure_2026-12-08/results/LOCAL_SUPPORT_PACKAGES.csv) |
| 性能与卡死诊断 | Performance & Anti-Rubberband、Enhanced Loading | Shadow Culling 保持可选 A/B；性能结论必须来自可复现对照 | [性能路线当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/performance_freeze_2026-12-08/STATE.md) · [路线 README](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/performance_freeze_2026-12-08/README.md) · [运行时证据缺口](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/performance_freeze_2026-12-08/RUNTIME_EVIDENCE_GAPS_V1.md) |

## 当前全局门禁的精确解释

- CORE：静态 PASS，晋级 READY。
- FULL：静态 PASS，但 Windows runtime 与 round-start 证据的 profile hash 过期，故 BLOCKED。
- COMBAT：静态 PASS，但 Windows runtime 与 round-start 证据的 profile hash 过期，故 BLOCKED。
- FLEET：静态 PASS，但 runtime / round-start hash 过期，且舰船 round probe 缺失或过期，故 BLOCKED。
- EXPERIMENTAL：只表示隔离组合的静态检查结果，不代表可以加入默认配置。

## 激活层级不能混用

- ROUTE_MAIN：该路线内部优先候选，不代表已经进入发布默认配置。
- RELEASE_DEFAULT：精确出现在当前发布配置 XML 中。
- GLOBAL_READY：指定全局组合通过全部必需门禁，且证据与当前 profile hash 匹配。

三者互不自动推导。某个路线 MAIN 可能仍未进入 RELEASE_DEFAULT；某个 RELEASE_DEFAULT 也不能仅凭打包状态称为 GLOBAL_READY。

## 客户端证据的适用范围

已有 NEUTRAL V4、BETTER_HEALTH_UI V4、BAROTRAUMA_3D V4 的客户端验收记录：

- [NEUTRAL V4](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/client_acceptance/NEUTRAL_V4_CLIENT_ACCEPTANCE_V1.md)
- [BETTER_HEALTH_UI V4](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/client_acceptance/BETTER_HEALTH_UI_V4_CLIENT_ACCEPTANCE_V1.md)
- [BAROTRAUMA_3D V4](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/client_acceptance/BAROTRAUMA_3D_V4_CLIENT_ACCEPTANCE_V1.md)

这些记录只证明各自 V4 profile 和当时的测试条件。除非与当前一键 ZIP 的配置内容及 profile hash 完全匹配，否则不能代替当前 ZIP 的客户端验收。

## Steam 私人合集

- [Steam 合集 3852311895](https://steamcommunity.com/sharedfiles/filedetails/?id=3852311895)
- [Steam 所有者登录态同步报告](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/collection/STEAM_COLLECTION_SYNC_STATUS_V1.json)

当前为 Private，166 个实际成员；154 个公开清单 ID 全部存在，另有 12 个私人支持包。不得擅自更改隐私或成员。

## 路线接手规则

接手前先读根目录 STATUS.md，再打开对应链接中的路线当前状态。若目录没有 STATE.md，先盘点实际文件并补建唯一状态文件，不得虚构状态或继续创建多个版本。路线工作完成后更新自己的 STATE.md，再由 integration owner 更新全局索引。
