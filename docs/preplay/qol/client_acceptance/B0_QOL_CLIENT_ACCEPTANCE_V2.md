# B0 QOL + 中文客户端验收 V2

基线仍是当前唯一 B0：Barotrauma 1.15.34.1，21 个启用包，profile SHA-256 `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`。

V2 继承 V1 的两个客户端 QOL 根包和三个新增本地支持，同时把 BetterHealthUI 的公告修复作为**同名 owner support 原位替换**纳入。它不会增加一个新的 package 节点，所以仍是 **21 → 26** 个启用包。

## Overlay 组成

新增 package 节点（5 个）：

- LuaCs 前加入 `QYZ LuaCs Policy Options CN 1.0.122`；
- BetterFabricatorUI 前加入 `QYZ ConditionBars Fixed CN Delta 1.1` + Workshop `3847124130`；
- BetterHealthUI CN Patch 前加入 `QYZ Crew Health Display CN Compat 3.1.0` + Workshop `3715230190`。

同名替换（0 个新增节点）：

- 将当前 B0 已存在的 `LocalMods/QYZ_BetterHealthUI_CN_Delta_2.3.0.2/filelist.xml` 对应目录临时替换为
  `docs/preplay/localization/upgrade-current/QYZ_BetterHealthUI_CN_Delta_2.3.0.2`；
- package name 保持 `QYZ BetterHealthUI CN Delta 2.3.0.2`；
- Prepare 前必须在 21 包基线里恰好找到一个该路径，否则 fail-closed；
- Prepare 会备份原目录；Rollback 恢复原目录与原 `config_player.xml`。

## 一次客户端会话必须覆盖

1. 启动到主菜单：LuaCs/C# 正常，0 Package Error、0 C# compile failure、0 unhandled/fatal/crash。
2. LuaCs 设置页：Disabled / Prompt / Enabled 三个策略显示名为简中，不改变实际枚举值。
3. ConditionBars：四个设置字段为简中；真实交互标签和种植箱状态条可见；与 BetterFabricatorUI 同时反复打开制造机、搜索/筛选并制造/拆解一个原版物品，无卡死、错位或输入残留。
4. Crew Health：HUD 标题/状态和 Alt+U 设置页为简中；Alt+U 正常；Scale / Opacity / X / Y / Hide AI / Hide dead / threshold / Always show self 能修改并立即反映。
5. Crew Health + BetterHealthUI 同屏：无严重遮挡、无限重绘、输入焦点卡住；短时移动/受伤/治疗正常；记录明显帧时间退化或异常日志。
6. BetterHealthUI 首次公告候选：
   - **只在自然存在未读/新公告时做图形验收**；
   - 简体中文公告应走旧 `SimplifiedChinese` 别名回退并显示中文；
   - 不清空、不篡改用户自己的公告已读状态来强行制造“首次公告”；
   - 若本次没有自然未读公告，把该子项记录为 `NOT_RUN`，不因此否定其他 QOL ClientGate；
   - 英文/俄文/canonical `Simplified Chinese` 不变已由 exact compiled-DLL resolver probe 单独证明，不需要在 GUI 里重复切语言。
7. QuickInventoryKeys 仅做回归烟测：换手/悬停和健康窗口抑制仍正常，不重新证明已通过的完整 ClientGate。
8. 保存战役 → 回主菜单 → 重载同档 → 完整退出客户端 → 再启动 → 重载；上述设置页/HUD/ConditionBars 仍可工作，日志无新增材料级错误。
9. 完成后执行 Rollback：恢复原 `config_player.xml`、原 BetterHealthUI owner support 和其余被覆盖 LocalMods；不改变 Steam 合集成员或订阅。

## 产品组合绑定

Activate 成功必须同时满足：

- 实际 `config_player.xml` 的 26 个启用包转换为 `W:<WorkshopId>` / `L:<package name>` 后，与 `projects/product_candidate/B1_QOL_CLIENT_V1.xml` **逐项同序一致**；
- 状态文件记录 `ProductCompositionSha256`、token count 和激活后 config SHA-256；
- 若 token 数量、名字或顺序任一不一致，Activate fail-closed 并恢复原 B0 配置和 BetterHealthUI owner support。

后续 CLIENT_PASS 证据必须携带该 `ProductCompositionSha256`，从而直接绑定到 B1 `qol-client-cn` composition，而不是只证明“某个相似的 26 包 profile”。

## Gate interpretation

只有真实 Windows 图形客户端走完对应路径，才允许：

- Crew Health root/support：`ClientGate PENDING -> PASS_PROFILE`；
- ConditionBars root/support：`ClientGate PENDING -> PASS_PROFILE`；
- LuaCs Policy Options support：关闭三个设置显示名的客户端门禁；
- BetterHealthUI announcement owner-upgrade：只有真实未读公告被看到时，才关闭其 graphical announcement 子门禁；无自然未读公告则保持该子门禁 PENDING。

已有 BetterFabricatorUI、BetterHealthUI root/CN patch、QuickInventoryKeys、LuaCs root 等历史 exact-payload ClientGate PASS 不重复测试为主任务，只做必要回归烟测。
