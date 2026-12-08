# Barotraumatic 正式 MonsterEvent：作者原身份恢复实验
目标游戏 **1.15.34.1**。以 [main B0](../collection/README.md) 为交付基线，精确审计起点 `59f1294b1669b4e5aa19267cbd220e8cf9c1a40d`。现有 B0 的 23 订阅成员、21 启用项及玩家资料不改变。本路线是**独立实验，整体 HOLD**。

## 现行正式生成闭包
Steam 公开原包 `2518816103`，Barotraumatic **1.0.282**，Steam depot manifest `2859393719950746838`；实际整包匿名下载及官方校验完成。原 filelist SHA-256 `3944394b418542b6ce805ce50d9e735cec468b5b96f79cd661792be591e5d7db`。扫描注册的 **340** 个角色 XML（25 个大小写唯一匹配，无未解析）以及 Vanilla 73 角色和已冻结的五个 B0 世界公开包，区分**文件路径查找**、**真实 species ID**与只用于比对的近邻名。原始游戏 [MonsterEvent](https://github.com/FakeFishGames/Barotrauma/blob/master/Barotrauma/BarotraumaShared/SharedSource/Events/MonsterEvent.cs#L104-L118) 把找不到完整路径的属性转为物种 ID，[预载时按已注册物种查找](https://github.com/FakeFishGames/Barotrauma/blob/master/Barotrauma/BarotraumaShared/SharedSource/Events/MonsterEvent.cs#L168-L179)，不是按显示名或编辑距离。仓库先前的精简静态门禁关注 TESTevents 的 `SpawnAction`，不包含本轮的 `MonsterEvent characterfile`。

[逐项证据](PRODUCTION_MONSTEREVENT_EVIDENCE.json) 记录正式 `Events/randommissionevents.xml`（`289ce8313d0e6f81773240f3acb15d7ea2357949a42b0089c848892b677694cf`）行号、父链、同 tag 一基 XPath、全元素零基 sibling index 和选择/生成参数：

| 范围 | 未闭合物种 | 替代或恢复决定 |
|---|---|---|
| Cold Caverns 的 Coldfish1/2/3 和 Cold20/40/60/80，共 15 条 | `Watcherold` | 旧作者厂牌确切同名物种存在。前三处必为 1，后 12 处范围 0–1 / probability 0.5，不应以单次没抽到当回归，更不把现行 Watcher 当别名。 |
| Wastes 的 `abyssal_void › swarm`，第 8886 行 | `Charybdisdol` | 未见有效同名物种。旧档存在 **另一个** `Charybdisadol`，两份旧事件表各实际用它 11 次；旧 Wastes 同父节点只有 Charybdis/Charybdisre，不含 adol，而现行相邻另有 Charybdis_young。不能证明任何近邻是此槽应取物种，不做替换。 |
| 正式任务的 Plateau / Great Sea，多 16 条 | `WatcherWanderer`（有两种大小写，同一 ID） | 当前所查作用域缺；废弃旧确切定义存在。后续独立审查，不纳入本轮单物种修复。 |
| 正式战役的 Wastes1/2 残骸内，共多 2 条 | `Yellowboy_hatchling` | 当前角色定义注册的是不带下划线的 `Yellowboyhatchling`。当前可定位原触发链，未随本轮 Watcher 变更。 |

闭包检查覆盖 12,299 个登记战役 MonsterEvent 与 6,387 个任务 MonsterEvent。这些是文件节点数，不表示每个条件都同时激活。上述额外 18 条不纳进 “15/16” 分母，但阻止把该修复宣称为 BT 全部已恢复。两份其他注册 RandomEvents 文件无 MonsterEvent（不同于 SpawnAction）。五个公开世界包不是整个 B0，整套 B0 是否有独立物种供应，以协作路线的逐包回读为准。

## 自制最小候选：只恢复旧版原物种，不改原事件
作者 [废弃 Creature Pack](https://steamcommunity.com/workshop/filedetails/?id=2831987252) 真官方旧包 **1.0.182**（游戏 1.10.5.0，depot manifest `84210454409327314`）明确登记 Watcherold。旧角色目录含配置、两套游泳动画、ragdoll、PNG、OGG 共 **6** 项，均已按 [固定官方输入清单](WATCHEROLD_OFFICIAL_FOOTPRINT.json) 落 SHA-256、重新校验。不整体启用旧包：作者称旧包已整合并不再需要，且新旧清单有 **205** 个同物种 ID，旧包还登记整个事件和全局设置。当前包没有这两缺失对象的已注册定义或文件树，不能只重新登记一个现有 XML。

[自制构建脚本](../../../scripts/stage_bt_watcherold_audit.py) 只在新 scratch 目录即时取原官方字节并注册 **一个精确物种**，依赖现行 Barotraumatic；15 条正式事件保持逐字节不变。唯一上游文件变化是 ragdoll 内仅一处旧包 ID 限定的自己纹理路径改为当前测试包自己的 `%ModDir%`，逆向一换可还原原文件；其余五个文件逐字节不变。真实生成后[静态回执](WATCHEROLD_STAGING_PROOF.json)确认只注册 Watcherold；运行 NOT_RUN。16 个原版音画被当代 Vanilla Watcher 原始 XML 按原路径声明，专服 depot 不带这些客户端 PNG/OGG，**不是游戏图音已验**。

使用原 Steam 公开下载填充两个目录（不接订阅/账号）。旧包只需要 `filelist.xml` 与完整 `Characters/Watcherold/` 子树，当前 BT 用完整原包，且需要官方 1.15.34.1 专服原装目录作 Vanilla 相对路径证明。示例：
```sh
python scripts/stage_bt_watcherold_audit.py \
  --bt "$CURRENT_BT" --donor "$OFFICIAL_OLD_CREATURE_PACK" --vanilla "$DEDICATED_115341" \
  --source-plan docs/preplay/bt-production-spawn/WATCHEROLD_OFFICIAL_FOOTPRINT.json \
  --out "$SCRATCH/bt-watcher-audit-repro" --receipt "$SCRATCH/watcherold-repro.json"
python -m unittest discover -s scripts/tests -p test_audit_bt_monsterevent.py -v
```
测试服操作只把这一层加入 BT 后的隔离测试配置；不得回写原包、B0／Steam 订阅或真实游戏。对照在同原始事件 ID（非 spawn 命令）下，应记录主要必刷点真 Watcherold 实体，另外按实际概率核对期望，Charybdisdol 必须继续是红对照。另验随机多 seed、新档/重入和有界 AI 生存，最后才讨论可启用。

## 许可与明确不可做的事
[现行工坊发布](https://steamcommunity.com/workshop/filedetails/?id=2518816103)、[旧作者工坊](https://steamcommunity.com/workshop/filedetails/?id=2831987252)及 [作者公共源码入口](https://github.com/Draconis13/Barotraumatic)均未找到允许我们再分发这六个作者素材的明确授权；工坊可访问并不等于它的许可可转移给我们的发布。参考 [Steam 订户协议第 6 节](https://store.steampowered.com/subscriber_agreement/#6)；不对各作者资产权利作法律结论。仓库只留自写代码、元数据/指纹与合成测试。**任何生成含原始素材的目录、ZIP、第三方原文件均不得 push、传 Actions artifact、上传 Steam 或提供给其他用户。** 有一手授权或上游正式修复前，候选只用于独立重新从官方来源生成的隔离审计，不是可订阅修复。若需撤销实验，删除独立的 scratch 输出即可；不改现行事物。
