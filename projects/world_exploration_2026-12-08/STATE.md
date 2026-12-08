# 世界、任务与探索路线 — 当前状态

更新时间：2026-12-08  
目标版本：Barotrauma 1.15.34.1

## 路线范围

区域/地图生成、遗迹、残骸、空间站、信标、任务、事件、剧情与非战斗生态。这里的路线 MAIN/OPTIONAL 是路线研究结论，不自动等于一键发布默认启用。

## 当前基线与发布关系

研究基线：T.S.M MISSIONS、Artifacts and Ruins Enhanced、Astrobiology、Barotraumatic。

当前一键发布配置另包含 New Wrecks、Beacons Extended、ADV Beacon Stations。注意：本路线早期 README 将 New Wrecks 标为 OPTIONAL candidate，而当前发布配置已将其放入默认 profile。**这是一个需要正式决策并同步的口径差异**，不能让旧 README 覆盖当前实际 profile，也不能仅凭被打包就视为所有运行时门禁通过。

## 已有证据

- cloud_static_v2 请求 22 个世界/探索相关包，22/22 下载成功，missing 为空。
- 当前静态扫描记录的包级 Errors 为空；这只代表该轮解析/扫描未报错。
- 已生成 V2 文件：WORLD_MOD_STATIC_SUMMARY_V2.csv、WORLD_OVERRIDE_ROOTS_V2.csv、WORLD_PAIRWISE_TOPLEVEL_COLLISIONS_V2.csv、WORLD_STATIC_AUDIT_V2.json。
- 多个包的 filelist gameversion 低于 1.15.34.1，例如 New Wrecks、ARE、DynamicEuropa 等。版本声明差异需要结合实际内容、运行时与作者兼容信息判断，不能直接等同于必然不可用。

## 当前决策

- DynamicEuropa：EXPERIMENTAL。作者 DLC 兼容声明和新战役隔离验证未满足前，不进入默认长档。
- New Wrecks：当前发布 profile 已启用；路线旧文档仍标 OPTIONAL，需补齐精确组合 round/client 验收并统一决策记录。
- Movable and Sellable Wrecks：OPTIONAL，避免与 New Wrecks 的残骸内容重叠。
- More Content for Europa 与其旧组件根分开比较，不默认叠加所有旧根。
- 大型世界包按定义覆盖、任务/事件重复、存档风险和文本闭包判断，不按人气直接晋级。

## 当前缺口

1. 对当前一键发布 profile 中的 New Wrecks + Barotraumatic + ARE + T.S.M 做精确组合新战役、地图生成、任务/事件和 round-start 验收。
2. 核实 DynamicEuropa 当前 DLC 状态、依赖与新战役隔离结果。
3. 将世界路线的 MAIN/OPTIONAL/EXPERIMENTAL 与 RELEASE_DEFAULT 分列，避免把路线候选误认为发布启用。
4. 更新本目录 README 与候选表的过期版本声明和加载顺序结论。

## 下一步

先解决 New Wrecks 的“路线 OPTIONAL / 发布 DEFAULT”口径差异，再按精确 profile hash 补齐运行时证据；随后推进 DynamicEuropa 的隔离方案，而不是重新开展无边界候选搜索。

## 主要证据

- cloud_static_v2/WORLD_STATIC_AUDIT_V2.json
- cloud_static_v2/WORLD_MOD_STATIC_SUMMARY_V2.csv
- cloud_static_v2/WORLD_OVERRIDE_ROOTS_V2.csv
- PUBLIC_EVIDENCE_DECISIONS_V1.md
- README.md
