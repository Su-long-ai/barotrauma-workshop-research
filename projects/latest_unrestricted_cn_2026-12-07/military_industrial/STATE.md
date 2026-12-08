# 军工体系 — 当前状态

更新时间：2026-12-08  
目标版本：Barotrauma 1.15.34.1

## 必须区分两个层级

- **军工路线 MAIN V1**：Enhanced Armaments + S.A.F.S + AdvancedArmor + Ssparky's Gunnery + Ammo Storage，路线报告记录了完整组合 Dedicated Server runtime PASS、639 个合并唯一 Item ID、0 个跨包重复 Item ID、0 个共享具体 Override 目标。
- **当前一键发布 RELEASE_DEFAULT**：仅以 Enhanced Armaments 作为军工基线。不要把路线 MAIN V1 的更大组合误写成当前一键包已经默认启用。

## 当前军工路线层级

- MAIN V1：EA + SAFS + AdvancedArmor + Ssparky's Gunnery + Ammo Storage。
- MAIN support：BetterFabricatorUI。
- OPTIONAL / 中文门禁：Tidebreaker、FFE、Deep Sea Warfare、Anomalous Artefacts。
- Alternative：EK Remastered；EK Definitive 是另一条互斥替代路线，不与 Remastered 叠加。
- HOLD / API 阻塞：DDA + 当前 VCE。

## 关键证据

- EA + SAFS：静态 Item ID / Override 交集为 0，当前服务器组合 PASS。
- EA + Tidebreaker：结构交集为 0，当前服务器 PASS；当前中文替换只覆盖 44/117 项，未达到中文完整度要求。
- FFE：当前服务器组合 PASS；原生中文直接覆盖 38/112 项，EA 中文补丁没有覆盖 FFE 的 112 项。
- Deep Sea Warfare：当前服务器组合 PASS；中文补丁覆盖不完整，不能当作完整中文 MAIN。
- Anomalous Artefacts：结构组合无交集；当前 EA 中文补丁对其 235 个物品无直接覆盖。
- DDA：当前 VCE 在 1.15.34.1 上运行报错，明确缺少 Barotrauma.ItemPrefab.tags 字段；DDA 不得晋级为可用组合，除非完成兼容修复并重新测试。
- 军工与敌对/舰队跨路线检查中，精确军工物品引用为 0；部分舰船炮塔硬点是可改造机会，不是自动兼容证明。

## 经济与制造体系

已对 EA、DDA、EK、Tidebreaker 等进行装备、弹药、制造和商店经济静态对比。不同包即使没有 Item ID 冲突，也可能存在语义重叠、价格梯度断层、制造链断开和装备强度失衡。后续晋级必须同时检查制造配方、弹药消耗、商店经济与舰船军工适配。

## 当前缺口

1. DDA + VCE API/二进制兼容仍是明确阻塞，继续尝试可复现兼容层或替代依赖。
2. Tidebreaker 中文闭包和最终组合需要精确版本覆盖。
3. SAFS 客户端/经济/装备梯度验收仍需补足。
4. EA / EK / DDA / Tidebreaker 的制造链、弹药链、商店经济和功能去重需要持续 hardening。
5. 与敌对生态、舰队路线继续联动，确保玩家军工增强后敌人和舰艇生态匹配。

## 主要证据

- STATE_V1.md
- MAIN_V1.md
- COMPAT_MATRIX_V1.csv
- ECONOMY_DECISIONS_V1.md
- hardening/ecosystem_v1/REPORT.md
- hardening/crossroute_v1/REPORT.md
- dda_immutable9_runtime/DDA_IMMUTABLE9_DIAGNOSTIC.json
