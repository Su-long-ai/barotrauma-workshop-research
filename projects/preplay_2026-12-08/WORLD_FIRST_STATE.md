# 世界探索首发候选

## Scope

Barotrauma 1.15.34.1、原版 Azimuth、新战役；唯一既有私人合集的候选，不新建或修改 Steam 合集、客户端配置、存档、可见性。起点：Windows 精确验证分支 `89c814b3420e8c9d89238eb4cd380caa72de80fb`。

## Current decision

PENDING。优先无 Barotraumatic 版 5 个 Workshop、4 个本地第一方中文支持和 Vanilla；另保留带 Barotraumatic 的 7＋5 隔离变体用于诊断，不作为首发候选。原始旧世界 V6 实跑日志中 Barotraumatic 确有 Watcherold 角色定义缺失，现行版闸门也捕获过；一次随机种子不触发不代表修复。6 个内容根沿用世界 V6 实测，外加 Barotraumatic 的公开汉化。禁用 EA、QuickInventoryKeys、所有外部玩家舰、第三方性能补丁及 M&S；不是宣称这些包本身失败。工坊递归软连带的 M&S 和应急修复仍只订阅、不启用。不能用此档清理收藏的其他历史成员。

## Completed this round

由冻结的 rich XML 筛出有关项，保顺序，核真实本地包名/依赖声明/中文 XML；将 LuaCs 中文菜单放在 LuaCs 后。生成器可执行 `python projects/preplay_2026-12-08/build_world_first.py --check`。修正验证器写入报告的命名遮蔽。使用 GitHub 临时工作区 SteamCMD；订阅闭包只读独立检查；Windows 真实开局、正常退出、独立进程重载同 SHA 存档、再次开局；两轮额外验证 New Wrecks/ADV 两个运行时中文支援都实际加载。

## Evidence

`CANDIDATE_WORLD.json` 记录 XML SHA、顺序、5 个自有支持树及语言覆盖边界。纯旧证据 `7136a0208dc21d4159eb3459a45bc21aa849b1a2` 的 V6 云端 Windows 验收包含六个 Workshop 内容根和一个本地 New Wrecks CN；它不替新候选通过。真实版证据以本支 Actions 的 `server.json`、两个隔离终端日志和 `world_language_smoke.json` 为准。

## Blockers

客户端视觉、个人 Windows 缓存和正式安全安装未验证。运行时中文支持已实际加载不表示全部文本、所有随机种子或玩家 HUD 都验证。当前不是正式安装包。

## Next actions

先用两份 Actions 实物证据确认 Windows 及依赖；如通过，向整合线交固定提交、哈希及中文/客户端边界；核同一树和同一 XML 后使用项目安全安装器。

## Changed files

此状态、生成器与候选 XML/JSON，LuaCs 纯中文菜单，隔离 Actions 与报告守门；不改现行正式交付。
