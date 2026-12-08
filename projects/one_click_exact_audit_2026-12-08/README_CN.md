# QYZ One-Click 精确配置兼容审计

目标：Barotrauma 1.15.34.1，精确对应 release/steam-ready-v1/profiles/QYZ_ONE_CLICK_MAIN_V1.xml；不是把私人合集 166 项当作同时启用的配置。

## 当前静态结果

- 配置：35 项（Vanilla 1 + Workshop 26 + 本地支持包 8）
- Workshop 本地缓存：26/26 齐全
- Workshop filelist.xml 必需依赖：2 条，均指向 LuaCs 2559634234，全部满足
- 可选 Steam App 依赖：EA 声明可选 SteamAppId 3714450；不属于必需闭包
- 本地支持包：8/8 解析成功，13 条必需依赖边全部满足
- 依赖环：0
- 跨 Mod 静态扫描：0 ERROR、18 WARN
- 11 个 Workshop 包声明的 gameversion 早于 1.15.34.1；这是作者元数据，不直接等于不兼容，但必须由精确配置运行测试兜底

## 18 个警告

- 9 个共享 Harmony 目标：Performance & Anti-Rubberband、T.S.M、Bastion 之间有方法目标重叠，静态名称扫描不能证明执行顺序安全
- 2 个 Override 链：
  - BTdistressbeacon：Barotraumatic 与中文支持包的覆盖
  - outpostnpcs1：EA 与 T.S.M 的 NPCSet 覆盖；EA 有 62 个 NPC，TSM 有 61 个，交集 61，EA 独有 securitynpc。当前顺序是 TSM 在后，会由阵营专用 NPC 变体取代通用项，仍需战役实测
- 1 个 Escape 上下文按键重叠：TSM 卡牌 UI 与 Bastion 监控 UI
- 3 个事件、任务、职业体系重叠提示
- 3 个相对历史快照的 Mod 版本漂移：Performance 0.4.17、EA 1.46、Kubek 3.5.6；本配置的 EA/Kubek 中文支持包已对齐这些版本

## 尚未通过的发布门槛

1. 尚无针对当前 One-Click 配置语义哈希的 Windows Dedicated Server 编译/启动和真实 Round Started 记录。
2. 最新舰队完整性探针发现 CRUX 欧若拉号 MK-X 与 Singularity 有缺失物品 Prefab，来源于 Home & Harbor DLC 内容；当前配置仍包含它们。不要把可选 DLC 静默变成硬要求。
3. Steam Community Required Items 页面探测返回 HTTP 429。本轮只做了单页探测，没有得出其余 25 个项目的 Required Items 闭包结论。

## 报告文件

- ONE_CLICK_EXACT_GATE_V1.json：精确配置、依赖、冲突警告、版本与未完成门槛
- CROSSROUTE_CONTENT_AUDIT_V1.json：26 个 Workshop 包的定义、Harmony、Lua Hook、热键、依赖与版本扫描
- FINDINGS_V1.csv：逐条警告
- WORKSHOP_IDS_V1.txt：本配置实际启用的 26 个 Workshop ID

## 重建本机静态报告

在已下载 26 个 Workshop 包的 Windows 环境中：

    python scripts\workshop_crossroute_audit.py D:\steam --targets projects\one_click_exact_audit_2026-12-08\WORKSHOP_IDS_V1.txt --out projects\one_click_exact_audit_2026-12-08

    python scripts\build_one_click_exact_gate.py

Steam Community Required Items 页面被限流时，脚本不会伪造闭包结果；应保留 BLOCKED_HTTP_429_RATE_LIMIT 状态。

## 重要范围说明

私人合集 166 项是 MAIN/OPTIONAL/EXPERIMENTAL/HOLD 和支持包的目录，不是 166 个 Mod 同时加载。此报告只审计当前 One-Click 的 35 项精确配置。静态通过不等于完整发布通过。
