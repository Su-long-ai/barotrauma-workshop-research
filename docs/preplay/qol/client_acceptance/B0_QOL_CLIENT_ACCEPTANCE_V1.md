# B0 QOL + 中文客户端验收 V1

基线是当前唯一 B0（1.15.34.1，21 个启用项，profile SHA-256 `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`）。本验收**不复用旧 V4 的 Shadow Culling / Anti-Rubberband 测试栈**，只在 B0 上叠加三个本地支持和两个客户端 QOL 根包。

## Overlay

按 `B0_QOL_CLIENT_OVERLAY_V1.json`：

- LuaCs 前加入 `QYZ LuaCs Policy Options CN 1.0.122`；
- BetterFabricatorUI 前加入 `QYZ ConditionBars Fixed CN Delta 1.1` + Workshop `3847124130`；
- BetterHealthUI 中文补丁前加入 `QYZ Crew Health Display CN Compat 3.1.0` + Workshop `3715230190`。

三个支持包都声明根依赖 `order="Below"`：根包在列表中位于支持包下方并先加载；Crew Health 兼容层同时会在 PreInit / Initialize / OnLoadCompleted 幂等重试，不再依赖单一生命周期时点。

## 一次客户端会话必须覆盖

1. 启动到主菜单：LuaCs/C# 正常，0 Package Error、0 C# compile failure、0 unhandled/fatal/crash。
2. LuaCs 设置页：Disabled / Prompt / Enabled 三个策略显示名为简中，不改变策略实际值。
3. ConditionBars：设置页四个字段为简中；实际交互标签可见；种植箱状态条可见；与 BetterFabricatorUI 同时打开制造机，反复打开/关闭、搜索/筛选、制造/拆解一个原版物品，无卡死、错位或输入残留。
4. Crew Health：HUD 标题/状态和 Alt+U 设置页为简中；Alt+U 开关正常；Scale / Opacity / X / Y / Hide AI / Hide dead / threshold / Always show self 能修改并立即反映；关闭重开设置不丢当前会话状态。
5. Crew Health + BetterHealthUI 同屏：无严重遮挡、无限重绘、鼠标/键盘焦点卡住；短时移动/受伤/治疗过程 HUD 正常；记录明显帧时间退化或异常日志。
6. QuickInventoryKeys 仅做回归烟测：换手/悬停和健康窗口抑制仍正常，不重新证明已通过的完整 ClientGate。
7. 保存战役 → 回主菜单 → 重载同档 → 完整退出客户端 → 再启动 → 重载；上述设置页/HUD/ConditionBars 仍可工作，日志无新增材料级错误。
8. 完成后执行 rollback，恢复原 `config_player.xml` 和被覆盖的 LocalMods；不改变 Steam 合集成员或订阅。

## Gate interpretation

只有真实 Windows 图形客户端走完上述路径，才允许：
- Crew Health root/support：`ClientGate PENDING -> PASS_PROFILE`；
- ConditionBars root/support：`ClientGate PENDING -> PASS_PROFILE`；
- LuaCs Policy Options support：关闭客户端设置页显示门禁。

本轮云端/静态证据不能替代 GUI PASS；G7 长生命周期和 exact G8 若未覆盖足够轮次，仍保持 PENDING。
