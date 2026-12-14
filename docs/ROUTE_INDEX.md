# 路线状态索引

> [全局状态](../STATUS.md)与[机器可读入口](../STATUS.json)收录当前发布与阻塞。本页指向已纳入发布或集成的路线快照；独立研究分支可能更靠前，不能自动覆盖集成结论。


## 全局统一登记与验收入口

- [全局 Mod 登记表](governance/GLOBAL_MOD_REGISTRY.csv)：所有已跟踪 Workshop / 私有支持 / 订阅依赖的唯一跨路线登记入口；B0、研究状态、晋级状态和 Gate 状态分列记录。
- [专服 G0-G8 验收规范](governance/SERVER_ACCEPTANCE_GATES.md)：包含新增的 **G6 进站/出站** 门禁；世界、任务、敌对、战役和玩家潜艇的新默认晋级必须通过。
- [机器校验器](../scripts/validate_global_mod_registry.py)：禁止缺 Gate 的候选被标成 PROMOTE，并固定当前 B0 为 21 active + 2 subscribe-only。
- 历史路线表和 PREPLAY 表继续保留作证据来源；登记表中的 IMPORT_PENDING 表示历史证据尚待映射，不表示测试被作废。

## 一眼看懂

[机器可读逐项归属](preplay/collection/B0-route-membership.json)覆盖全部 15 项公开启用、6 份自制支持及 2 项只订依赖；按主用途只计一次，T.S.M 的敌对任务等跨线贡献单列，不等于实战通关。当前发布只认 B0 的[精确启用清单/实际选船](preplay/collection/B0-server-evidence.json)和[Steam 所有者最终回读](preplay/collection/B0-final-owner.json)。下表最后一列保留旧路线深入研究入口，不用于认定当前成员。「历史大型安装包」和「全局兼容」是独立对象，其状态不是 B0 的运行状态。

| 路线 | 当前默认/基线 | 当前状态 | 当前证据入口 |
|---|---|---|---|
| 单一私人合集 | B0：21 个启用、2 个只订 | 所有者与独立进程双读，23/23；[首发页](preplay/collection/README.md) | [证据](preplay/collection/B0-server-evidence.json) |
| 历史大型安装包 | MAIN 35 项；FLEET_8 36 项（准备 DTV-N 后） | 静态与安装器烟测通过；两套精确运行门禁未完成 | [安装说明](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/README_CN.md) · [两套发布审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/one_click_exact_audit_2026-12-08/README_CN.md) |
| 全局兼容 | CORE / FULL / COMBAT / FLEET / EXPERIMENTAL | 静态 PASS；CORE READY；FULL、COMBAT、FLEET BLOCKED | [集成状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/integration/cloud-continuation-2026-12-08/projects/cloud_integration_2026-12-08/STATUS.md) · [全局静态审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/integration/cloud-continuation-2026-12-08/global_compat/results/GLOBAL_STATIC_AUDIT_V1.md) |
| 超级潜艇与舰队 | Bastion F 1.06 与 [LRSS] D-15 歼星舰；另有原版 Azimuth 对照 | 两艘强舰分别真实选船、新档/同档重入；旧 ZIP 的 7/8 艘不是本版，也不等于实际驾驶验收 | [舰队当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/fleet/STATE.md) · [静态总览](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/fleet/final_complete/FLEET_STATIC_MANIFEST_V3.md) |\n| 自制 QYZ-OMEGA 旗舰（研究分支） | R33，1.15.38.1；不属于当前 B0 默认 | STATIC PASS；专服 round、90s 冷却与跨甲板 AI 仍 PENDING | [当前路线状态](../projects/qyz_omega_ship_2026-12-12/STATE.md) |
| 军工 | B0 没有单独军工整合包 | Enhanced Armaments 是旧 ZIP 基线。S.A.F.S. 等须另证战役商人、装备或制造与重载，不能按旧分支直接启用 | [军工当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/military_industrial/STATE.md) · [V1 详细证据](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/latest_unrestricted_cn_2026-12-07/military_industrial/STATE_V1.md) |
| 敌对生态 | T.S.M 提供任务；Kubek 是船员 AI | Barotraumatic 不在 B0，也不是必需项；新敌对候选要与 B0 真实任务/生成做对照，登记 prefab 不是刷出敌人 | [敌对路线状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/hostile_ecology_2026-12-08/STATE.md) · [已记录运行轮次](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/hostile_ecology_2026-12-08/ROUND_06_WAVE2.md) |
| 世界与探索 | Astrobiology、New Wrecks、ADV Beacon Stations、T.S.M、Beacons Extended | Barotraumatic 和 ARE 均未启用。存档重载不自动等于所有遗迹、残骸或任务可完成 | [世界路线当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/world_exploration_2026-12-08/STATE.md) · [路线 README](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/world_exploration_2026-12-08/README.md) |
| QOL / UI | BetterHealthUI + 汉化、QuickInventoryKeys、BetterFabricatorUI、物品属性、Kubek 伙伴 AI | 旧 V4 客户端通过只在旧版本组有效；[B0 医护](preplay/collection/B0-medic-inconclusive.json)未观察到指定角色施药，HUD/快捷键待实机 | [QOL 当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/qol_2026-12-08/STATE.md) · [静态审计](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/qol_2026-12-08/QOL_STATIC_AUDIT_V1.md) |
| 中文与本地化 | B0 为 6 个自制支持 + 1 个公开医疗界面汉化 | 只有自制支持按 6 计；库存中有中文键不证明按钮/公告通过运行时语言选择 | [本地化当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/localization_closure_2026-12-08/STATE.md) · [扫描汇总](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/localization_closure_2026-12-08/results/STATUS.md) · [B0 实际可见性与复验](preplay/localization/STATE.md) |
| 性能与卡死诊断 | Enhanced Loading；不启用 Performance & Anti-Rubberband 或 Shadow Culling | 干净短时专服退出不证明 FPS 提升、玩家端不会卡死；旧组合优化回退不拿来给 B0 作背书 | [性能路线当前状态](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/performance_freeze_2026-12-08/STATE.md) · [运行时证据缺口](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/projects/performance_freeze_2026-12-08/RUNTIME_EVIDENCE_GAPS_V1.md) |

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

这些记录只证明各自 V4 profile 和当时的测试条件。除非与要验的配置内容和 profile hash 完全匹配，否则不能代替 B0 或历史 ZIP 的客户端验收。

## Steam 私人合集

- [原生工坊预设只读门禁与重现步骤](preplay/native-preset/STATE.md)：校验原始下载、私人支持与精确顺序，不改合集或用户配置。
- [Steam 合集 3852311895](https://steamcommunity.com/sharedfiles/filedetails/?id=3852311895)
- [Steam 所有者登录态同步报告](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/release/one-click-2026-12-08/release/steam-ready-v1/collection/STEAM_COLLECTION_SYNC_STATUS_V1.json)

这份早期同步报告对应 Private 目录历史的 166 项（154 公开、12 自有），不代表此刻成员。以[唯一首发与 Steam 真实回读](preplay/collection/README.md)及根 STATUS 为准。不得擅自更改隐私或成员。

## 路线接手规则

接手前先读根目录 STATUS.md，再打开对应链接中的路线当前状态。若目录没有 STATE.md，先盘点实际文件并补建唯一状态文件，不得虚构状态或继续创建多个版本。路线工作完成后更新自己的 STATE.md，再由 integration owner 更新全局索引。
