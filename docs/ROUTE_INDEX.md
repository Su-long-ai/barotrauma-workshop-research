# 路线状态索引

> [全局状态](../STATUS.md)与[机器可读入口](../STATUS.json)收录当前发布与阻塞。本页指向已纳入发布或集成的路线快照；独立研究分支可能更靠前，不能自动覆盖集成结论。

## 一眼看懂

| 路线 | 当前默认/基线 | 当前状态 | 当前证据入口 |
|---|---|---|---|
| 单一私人合集 | B0：21 个实际启用、2 个只订依赖 | 目标与实际 Steam 成员是否已一致，核对[首发页](preplay/collection/README.md)；两艘强舰已在精确同组真实开局及同档重入 | [证据](preplay/collection/B0-server-evidence.json) |
| 历史大型安装包 | MAIN 35 项；FLEET_8 36 项（准备 DTV-N 后） | 静态与安装器烟测通过；两套精确运行门禁未完成 | [安装说明](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/README_CN.md) · [两套发布审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/one_click_exact_audit_2026-12-08/README_CN.md) |
| 全局兼容 | CORE / FULL / COMBAT / FLEET / EXPERIMENTAL | 静态 PASS；CORE READY；FULL、COMBAT、FLEET BLOCKED | [集成状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/integration/cloud-continuation-2026-12-08/projects/cloud_integration_2026-12-08/STATUS.md) · [全局静态审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/integration/cloud-continuation-2026-12-08/global_compat/results/GLOBAL_STATIC_AUDIT_V1.md) |
| 超级潜艇与舰队 | 发布默认 7 艘；DTV-N 下载后生成第 8 艘 | 静态研究 MAIN 9 艘；不是 9 艘都已进入发布配置或完成驾驶验收 | [舰队当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/fleet/STATE.md) · [静态总览](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/fleet/final_complete/FLEET_STATIC_MANIFEST_V3.md) |
| 军工 | 发布默认以 Enhanced Armaments 为基线 | 军工路线 MAIN V1 是更大的独立组合；DDA/VCE 仍有明确 API 阻塞 | [军工当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/military_industrial/STATE.md) · [V1 详细证据](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/military_industrial/STATE_V1.md) |
| 敌对生态 | Barotraumatic + Kubek 基线 | 增强海盗、Adaptive Europa 等保持分层/隔离验证，不自动晋级 | [敌对路线状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/hostile_ecology_2026-12-08/STATE.md) · [已记录运行轮次](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/hostile_ecology_2026-12-08/ROUND_06_WAVE2.md) |
| 世界与探索 | 发布默认包含 Barotraumatic、ARE、Astrobiology、New Wrecks、Beacons、T.S.M | New Wrecks 的路线 OPTIONAL 与发布 DEFAULT 曾存在口径差异，需按当前状态文件处理 | [世界路线当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/world_exploration_2026-12-08/STATE.md) · [路线 README](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/world_exploration_2026-12-08/README.md) |
| QOL / UI | 发布默认包含 BetterHealthUI、QuickInventoryKeys、BetterFabricatorUI、物品属性显示 | BetterHealthUI 有 V4 客户端证据；ConditionBars、Crew Health Display 仍需客户端验收 | [QOL 当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/qol_2026-12-08/STATE.md) · [静态审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/qol_2026-12-08/QOL_STATIC_AUDIT_V1.md) |
| 中文与本地化 | 发布包含 8 个 QYZ 本地中文支持包 | 119 个目标已扫描；仍有代码 UI blocker、下载失败和版本漂移需处理 | [本地化当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/localization_closure_2026-12-08/STATE.md) · [扫描汇总](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/localization_closure_2026-12-08/results/STATUS.md) · [B0 实际可见性与公告复验](preplay/localization/STATE.md) |
| 性能与卡死诊断 | 发布默认包含 Performance & Anti-Rubberband、Enhanced Loading | 服务端两轮生命周期已有 PASS；当前组合 hash、客户端渲染和多人同步仍有门禁 | [性能路线当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/performance_freeze_2026-12-08/STATE.md) · [运行时证据缺口](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/performance_freeze_2026-12-08/RUNTIME_EVIDENCE_GAPS_V1.md) |

## 激活层级不能混用

- ROUTE_MAIN：该路线内部优先候选，不代表已经进入发布默认配置。
- RELEASE_DEFAULT：精确出现在当前发布配置 XML 中。
- GLOBAL_READY：指定全局组合通过全部必需门禁，且证据与当前 profile hash 匹配。

三者互不自动推导。某个路线 MAIN 可能仍未进入 RELEASE_DEFAULT；某个 RELEASE_DEFAULT 也不能仅凭被打包就视为 GLOBAL_READY。

## 当前全局门禁的精确解释

- CORE：静态 PASS，晋级 READY。
- FULL：静态 PASS，但 Windows runtime 与 round-start 证据的 profile hash 过期，故 BLOCKED。
- COMBAT：静态 PASS，但 Windows runtime 与 round-start 证据的 profile hash 过期，故 BLOCKED。
- FLEET：静态 PASS，但 runtime / round-start hash 过期，且舰船 round probe 缺失或过期，故 BLOCKED。
- EXPERIMENTAL：只表示隔离组合的静态检查结果，不代表可以加入默认配置。

## 客户端证据的适用范围

已有 NEUTRAL V4、BETTER_HEALTH_UI V4、BAROTRAUMA_3D V4 的客户端验收记录：

- [NEUTRAL V4](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/client_acceptance/NEUTRAL_V4_CLIENT_ACCEPTANCE_V1.md)
- [BETTER_HEALTH_UI V4](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/client_acceptance/BETTER_HEALTH_UI_V4_CLIENT_ACCEPTANCE_V1.md)
- [BAROTRAUMA_3D V4](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/client_acceptance/BAROTRAUMA_3D_V4_CLIENT_ACCEPTANCE_V1.md)

这些记录只证明各自 V4 profile 和当时的测试条件。除非与当前一键 ZIP 的配置内容及 profile hash 完全匹配，否则不能代替当前 ZIP 的客户端验收。

## Steam 私人合集

- [原生工坊预设只读门禁与重现步骤](preplay/native-preset/STATE.md)：校验原始下载、私人支持与精确顺序，不改合集或用户配置。
- [Steam 合集 3852311895](https://steamcommunity.com/sharedfiles/filedetails/?id=3852311895)
- [Steam 所有者登录态同步报告](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/collection/STEAM_COLLECTION_SYNC_STATUS_V1.json)

这份早期同步报告对应 Private 目录历史的 166 项（154 公开、12 自有），不代表此刻成员。以[唯一首发与 Steam 真实回读](preplay/collection/README.md)及根 STATUS 为准。不得擅自更改隐私或成员。

## 路线接手规则

接手前先读根目录 STATUS.md，再打开对应链接中的路线当前状态。若目录没有 STATE.md，先盘点实际文件并补建唯一状态文件，不得虚构状态或继续创建多个版本。路线工作完成后更新自己的 STATE.md，再由 integration owner 更新全局索引。
