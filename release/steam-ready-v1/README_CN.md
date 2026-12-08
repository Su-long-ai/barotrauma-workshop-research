# QYZ Barotrauma 1.15.34.1 一键开箱版

面向简体中文玩家的配置与本地中文支持包。

## 安装

1. 在 Steam 中订阅私人合集 QYZ Barotrauma 中文战役合集 V1.1。
2. 等待 Workshop 项目下载完成。
3. 解压本包，运行 Install-QYZ-OneClick.ps1。
4. 在游戏 Mod 菜单选择 QYZ_ONE_CLICK_MAIN_V1，应用并重启游戏。

默认主配置有 7 艘玩家潜艇。另提供 8 艘舰队配置：

1. 确保已订阅并下载 DTV-N 源 Workshop 项目 3851090051（已包含在私人合集清单中）。
2. 先运行 Install-QYZ-OneClick.ps1。
3. 再运行 Prepare-DTVN.ps1，生成 QYZ DTV-N CN Local 并复制 QYZ_ONE_CLICK_FLEET_8_V1 配置。
4. 在游戏 Mod 菜单选择 QYZ_ONE_CLICK_FLEET_8_V1。

Prepare-DTVN.ps1 需要游戏用户数据目录已创建；若从未启动过游戏，先启动一次再运行。DTV-N 生成器依赖已随包提供，不需要额外下载仓库脚本。

## 默认内容

- 世界：Barotraumatic、Artifacts and Ruins Enhanced、Astrobiology、New Wrecks、Beacons Extended、ADV Beacon Stations、T.S.M。
- 军工：Enhanced Armaments 1.15.34.1 基线。
- AI：Kubek 3.5.6 中文文本包。
- QOL：BetterHealthUI、QuickInventoryKeys、BetterFabricatorUI、显示物品属性。
- 性能：Performance & Anti-Rubberband、Enhanced Loading；Shadow Culling 不默认启用。
- 舰队：主配置 7 艘；Fleet 8 配置增加生成式中文 DTV-N。

## 私人合集现状

Steam 私人合集 ID：3852311895。
已通过合集所有者登录态实际核验：166 个成员，其中 154 个公开 Workshop 清单项目全部存在，另有 12 个账号所有者自制私人支持包。合集保持 Private，不需要公开发布。

## 合集使用原则

项目只维护这一个 Steam 私人合集，不另建可选内容合集。该合集是统一订阅目录：玩家可以一次订阅全部成员；默认配置只启用经过对应精确配置验收的稳定内容。合集内的可选/隔离候选不会因为已订阅就自动启用，也不应为了追求成员数量而强行叠加。后续只保留有明确分类、中文状态、依赖与兼容证据的成员。

## 兼容性验收状态（2026-12-08）

主配置 35 项，Fleet 8 配置 36 项。两套配置的 26 个 Workshop 包均已下载；主配置 8/8、Fleet 8 配置 9/9 本地支持包均可解析；2 条必需 Workshop filelist 依赖和 13 条必需本地依赖均满足；静态扫描 0 个硬错误、18 个警告。

安装器与 DTV-N 生成流程已在隔离临时用户数据目录烟测通过。但这不等于完整运行验收通过：
- 两套精确配置尚未取得各自配置哈希对应的 Windows Dedicated Server 与真实 Round Started 证据
- CRUX 欧若拉号 MK-X 和 Singularity 在最新舰队 Prefab 完整性探针中有缺失物品；相关 DLC 不应成为默认硬要求
- Steam Community Required Items 页面受到 HTTP 429 限流，Steam 页面级依赖闭包尚未确认

详细报告：projects/one_click_exact_audit_2026-12-08/ONE_CLICK_EXACT_GATE_V1.json 与 ONE_CLICK_FLEET_8_GATE_V1.json

## 可选而非默认启用

- Movable and Sellable Wrecks：保留 OPTIONAL，避免与 New Wrecks 内容重叠。
- Shadow Culling：单独 A/B 配置；曾出现客户端渲染异常。
- Press R to Reload：与当前 Attack=R 按键绑定冲突。
- QoL Medical Icons：存在硬编码英文标签。
- DDA/VCE、Tidebreaker、SAFS、XCOM/Enhanced Pirates：保留可选路线，待完整客户端/组合验收。

## 中文边界

已打包 Barotraumatic、EA、ARE、T.S.M、New Wrecks、ADV Beacon、BetterHealthUI、Kubek 的当前本地支持。Kubek 3.5.6 的键值文本闭包已通过校验，但少量硬编码运行时英文仍可能出现；不宣称整个游戏 100% 无英文。

## 目录

- profiles：主配置与八舰配置
- workshop_packages：本地中文/兼容支持包
- tools：DTV-N 下载后生成中文本地包的工具及依赖
- collection：Workshop ID 清单、DTV-N 生成记录与私人合集同步状态
