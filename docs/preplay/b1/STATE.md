# B1 候选：先验完整组合，不动 B0

## Scope

1.15.34.1，独立集成分支的公共原始包与获准的自有源文件。主线基点 `66c36fcb8cce57d1b1555f32d4fc77eafd95fcf4`；B0 冻结布局与已有已验证的 Windows 控制器 `b3066c36ce7a0a7d91046eb0e2d247f4961ad047`。现行唯一 Private Steam 合集继续是 [B0 23 项、21 启用](../collection/README.md)。

## Current decision

**候选，非发布。** B0 全部 21 个启用相对顺序保留，LuaCs 设置中文与 BetterHealthUI 自有覆盖层按 [#52](https://github.com/Su-long-ai/barotrauma-workshop-research/pull/52) 的精确字节原位替换；新增 Simple Scannable Plants 和海夜曲护航型无人机母舰，热键/医疗 HUD 等备选暂不加入。不增只订项；M&S 与其余现有只订配套保持只订。候选 23 启用、2 只订；若未来通过所有者与玩家客户端门禁，才对应 25 项。详见 [机器差集](member_delta.json)。

## Completed this round

冻结 [本轮计划](B1_PLAN.json) 与 [精确候选 XML](B1_PROFILE.xml)。路径和资产锁来自原始 Git blobs，先用同一产品已有 B0 的公开回执锁定15常驻公共包的完整内容树和 filelist；新加的两项也要求 Windows 实际工坊文件与已复核的公开版本+整个目录树一致。只执行一次完整组合：Windows 专服选中「海夜曲级洋誓歌号」、固定种子新建战役、记录存档哈希、另起进程选原档读入并再次回读实际船名。不运行单 mod 分批矩阵。

## Evidence

profile SHA-256 `1f8cd74dac43b4ca2f7fcaa8618b6f29a31418ced8de63d47d57f471b901949e`；[B1 固定计划](B1_PLAN.json) 带2个新候选的独立 filelist/tree SHA、中文及 Required Items 证据。[一次性实际工作流](../../../.github/workflows/preplay-b1-single.yml) 仅在此分支冻结计划改变时执行。计划布局、闭包边界与安全路径本地 4/4。Windows 专服执行之前，当前 Steam 下载的包必须全匹配、硬依赖无缺项、不得引入未经核实的 DLC。版号标注不替代原生实测。

## Blockers

已发 B0 不变。此分支记录本地公开源码形态，不能证明私有支持包下载身份、成员是否已写入、客户端实际渲染/HUD/扫描器表现或母舰无人机操作、存量 B0 存档跨版本兼容；仅跑 B1 自己新建的同档。Windows 同档通过后，以上边界仍单列待实机检验，不把冒烟写为可发布。

## Next actions

只取本轮一个 Windows job：检查鲜下载全部 hash、依赖、船名、同档哈希、退出和硬错，再归档可核结果。未过则保留 B0 与明确红点；过也不动 Steam，另交付所有者预设/客户端门禁。

## Changed files

本目录的计划、XML、差集、验证脚本/单测和独立工作流。撤回只需放弃此快照，已发布的 B0 无需操作。
