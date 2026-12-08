# 中文、本地化、版本与依赖闭包 — 当前状态

更新时间：2026-12-08  
目标版本：Barotrauma 1.15.34.1

## 当前扫描规模

本轮静态闭包报告覆盖 119 个目标：

| 状态 | 数量 |
|---|---:|
| CLOSED | 27 |
| LOW_TEXT_OK | 21 |
| PATCHABLE_TEXT | 25 |
| CODE_UI_BLOCKER | 17 |
| REVIEW | 23 |
| DOWNLOAD_FAILED | 6 |

其他扫描结果：
- 声明版本漂移：50 项；
- 外部 Steam Required Item 未进入本次审计集合：11 项；
- 纯文本补丁候选：24 项；
- 潜在硬编码 Lua/C# UI 字符串：279 项。

这些是静态扫描分类。CODE_UI_BLOCKER / 硬编码命中表示需要人工源码或运行时复核，不代表所有命中都已证明会显示给玩家。

## 当前发布包

当前一键包包含 8 个 QYZ 本地中文支持包，覆盖 ADV Beacon、ARE、Barotraumatic、BetterHealthUI、Enhanced Armaments、Kubek、New Wrecks、T.S.M。发布说明明确：Kubek 3.5.6 键值文本闭包已校验，但少量硬编码运行时英文仍可能出现；不得宣称全组合 100% 无英文。

LuaCs 与 Shadow Culling 的 Mod Settings 中文支持包也已独立制作并加入私人合集；视觉验收仍需按游戏重启后的实际设置界面确认。

## 证据与限制

- results/LOCALIZATION_CLOSURE.json：119 个目标的机器结果。
- results/STATUS.md：扫描分类汇总。
- results/LOCAL_SUPPORT_PACKAGES.csv：本地支持包清单。
- results/HARD_CODED_UI_REVIEW.csv：潜在硬编码 UI 命中。
- results/DEPENDENCY_EDGES.csv：依赖边。
- README.md：扫描范围、priority/all 模式和外部候选接入规则。

版本漂移不能单独作为淘汰依据；必须结合实际包、内容兼容、作者说明、加载顺序和运行时证据。

## 当前缺口

1. 处理 6 个下载失败目标，确认是否仍在有效候选/发布路线。
2. 对 17 个 CODE_UI_BLOCKER 和 279 个潜在命中做玩家可见性分类。
3. 补齐 11 个外部 Required Item 的依赖闭包，区分根 Mod 与支持项。
4. 为高价值 PATCHABLE_TEXT 项生成可复现纯文本补丁并验证目标版本。
5. 对发布包中的中文支持按精确根版本和加载顺序做最终复核。

## 下一步

优先处理当前 RELEASE_DEFAULT 与 GLOBAL_READY 组合中的中文/依赖闭包；随后处理高价值 OPTIONAL / EXPERIMENTAL。其他路线新增候选通过 EXTERNAL_TARGETS.csv 接入，不重复扫描整个 Workshop。

