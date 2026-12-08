# 路线状态索引

> 全局概览以 STATUS.md / STATUS.json 为准。本页提供路线入口和晋级边界，不替代原始证据。

| 路线 | 当前默认/基线 | 当前状态 | 主要入口 |
|---|---|---|---|
| 发布与一键安装 | 35 条目发布配置；Vanilla 1 + 26 Workshop + 8 本地支持包 | 已构建；精确 ZIP 客户端验收需单独确认 | release/steam-ready-v1/README_CN.md |
| 全局兼容 | CORE / FULL / COMBAT / FLEET / EXPERIMENTAL | 静态 PASS；CORE READY；FULL、COMBAT、FLEET BLOCKED | global_compat/results/GLOBAL_STATIC_AUDIT_V1.md |
| 超级潜艇与舰队 | 默认 7 艘；DTV-N 下载后生成第 8 艘 | 默认集成与大规模候选排名分开管理；静态排名不等于驾驶验收 | projects/latest_unrestricted_cn_2026-12-07/fleet/ |
| 军工 | Enhanced Armaments 当前基线 | DDA/VCE 与扩展军工组合继续受兼容/客户端门禁约束 | projects/latest_unrestricted_cn_2026-12-07/ |
| 敌对生态 | Barotraumatic + Kubek 基线 | 增强海盗、Adaptive Europa 等保持分层/隔离验证，不自动晋级 | projects/hostile_ecology_2026-12-08/ |
| 世界与探索 | Barotraumatic、ARE、Astrobiology、New Wrecks、Beacons、T.S.M | 默认内容已组合；重叠和大型替代路线继续隔离 | projects/world_exploration_2026-12-08/ |
| QOL / UI | BetterHealthUI、QuickInventoryKeys、BetterFabricatorUI、物品属性显示 | 默认包已选定部分；ConditionBars、Crew Health Display 等仍需对应验收 | projects/qol_2026-12-08/ |
| 中文与本地化 | QYZ 本地支持包 + 当前 Mod 自带中文 | 已覆盖主要包；不得宣称全组合无英文，硬编码运行时文本仍需检查 | projects/localization_closure_2026-12-08/ |
| 性能与卡死诊断 | Performance & Anti-Rubberband、Enhanced Loading | Shadow Culling 保持可选 A/B；性能结论必须来自可复现对照 | projects/performance_freeze_2026-12-08/ |

## 当前全局门禁的精确解释

- CORE：静态 PASS，晋级 READY。
- FULL：静态 PASS，但 Windows runtime 与 round-start 证据的 profile hash 过期，故 BLOCKED。
- COMBAT：静态 PASS，但 Windows runtime 与 round-start 证据的 profile hash 过期，故 BLOCKED。
- FLEET：静态 PASS，但 runtime / round-start hash 过期，且舰船 round probe 缺失或过期，故 BLOCKED。
- EXPERIMENTAL：只表示隔离组合的静态检查结果，不代表可以加入默认配置。

## 发布包默认内容

以当前发布分支 README 为准。当前文档列出的方向包括：

- 世界：Barotraumatic、Artifacts and Ruins Enhanced、Astrobiology、New Wrecks、Beacons Extended、ADV Beacon Stations、T.S.M。
- 军工：Enhanced Armaments 1.15.34.1 基线。
- AI：Kubek 3.5.6 中文文本包。
- QOL：BetterHealthUI、QuickInventoryKeys、BetterFabricatorUI、显示物品属性。
- 性能：Performance & Anti-Rubberband、Enhanced Loading；Shadow Culling 不默认启用。
- 舰队：7 艘默认玩家船；DTV-N 在 Workshop 下载后生成中文本地包。

## 路线接手规则

接手前先读本页，再打开对应路线目录的 STATE.md。若目录没有 STATE.md，先盘点目录内实际文件并补建当前状态索引，不得虚构状态文件或继续创建多个版本。路线工作完成后，更新自己的 STATE.md，再由 integration owner 更新全局索引。
