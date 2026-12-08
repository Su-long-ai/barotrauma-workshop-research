# QOL、UI 与战役便利性 — 当前状态

更新时间：2026-12-08  
目标版本：Barotrauma 1.15.34.1

## 当前发布默认

当前一键发布说明列出的 QOL 内容：
- BetterHealthUI；
- QuickInventoryKeys；
- BetterFabricatorUI；
- 显示物品属性。

BetterHealthUI V4 有既有 Windows 客户端/UI 验收记录；BetterFabricatorUI 已在此前接受的 Neutral 路线中。该历史证据只适用于对应 V4/profile，不自动替代当前一键 ZIP 的精确组合验收。

## 当前包级静态审计

QOL 静态审计覆盖 5 个当前 Workshop 包，全部下载成功，0 XML parse errors：

| Mod | 版本 | 结论 |
|---|---|---|
| BetterHealthUI Rework 3231293294 | 2.3.0.2 | MAIN QOL；已有客户端/UI 验收证据 |
| BetterHealthUI CN 3638836658 | 1.0.3 | 仅作为支持补丁 |
| ConditionBars Fixed 3847124130 | 1.1 | OPTIONAL；客户端 UI/热键/中文门禁未闭环 |
| Crew Health Display 3715230190 | 3.1.0 | OPTIONAL；C# 客户端插件，需视觉与性能验收 |
| BetterFabricatorUI 2811300302 | 1.4.6 | MAIN/保留基线；自带简体中文 |

本轮未发现这些包的 XML 内容定义或 Override 冲突；这不证明客户端 HUD、热键、插件生命周期或性能兼容。

## 重要决策

- ConditionBars Fixed 是原版问题包的替代支持，不得与损坏的原始包同时启用。
- Crew Health Display 需要单独检查硬编码可见文本、HUD 占位、Alt+U 热键和 DLL 行为。
- Improved Quick Interactions 3702794488 保持 HOLD：其嵌入的 IgnoresAccessChecksToAttribute 曾污染后续 LuaCs C# 编译。
- BetterHealthUI 不从零重验，继承已有 V4 证据；但当前一键组合仍要做精确 profile smoke。

## 当前缺口

1. ConditionBars Fixed 与 Crew Health Display 的真实客户端 UI、热键、存档重载、性能验收。
2. BetterHealthUI + ConditionBars + Crew Health Display + BetterFabricatorUI 的组合 HUD 检查。
3. 复核当前包中 QOL 的实际可见中文与版本漂移。
4. 将路线 MAIN / OPTIONAL 与 RELEASE_DEFAULT 分开记录。

## 主要证据

- QOL_STATIC_AUDIT_V1.md
- ../latest_unrestricted_cn_2026-12-07/qol/STATE.md
- ../latest_unrestricted_cn_2026-12-07/client_acceptance/BETTER_HEALTH_UI_V4_CLIENT_ACCEPTANCE_V1.md
- ../latest_unrestricted_cn_2026-12-07/qol/evidence/PRIMARY_DEEP_AUDIT_V1.md
