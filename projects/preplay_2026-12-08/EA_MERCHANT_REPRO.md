# Enhanced Armaments 医疗商人：可复现的下一版实验

## 范围与当前决定

**EXPERIMENTAL，未加入首版。** 独立从 [3564bb2](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/3564bb2ae4c0a9dfbac03113b9b2064ee3acf9b1) 延伸。锁定 Barotrauma Dedicated Server **1.15.34.1** / Enhanced Armaments **1.46** / [原 Workshop 2764968387](https://steamcommunity.com/sharedfiles/filedetails/?id=2764968387)。不触及原玩家目录、实时客户端、存档、Steam 私人合集、一键首发与其安装器。不能用本条验证证明客户端、重开/存档、其它种子、其它任务或自定义舰船通过。

[旧 Windows compact](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48061945698) 已实际开档开局、运行 20 秒并实例化枪/弹，但两条 `spawnitem` 不能证明 NPC 天然会选择出错分支；[原始失败](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48058360624) 是 EA 医疗商人的第三套装引用了不存在的 `scp_357mag`，引擎从该引用实例化 6 次都失败。修复仅换成同一已注册包的 `scp_357round`；第三套装权重与数量均保持。旧证据和精确文件锁见 [EA_MERCHANT_COMPAT.md](EA_MERCHANT_COMPAT.md) 与 [EA_MERCHANT_STATIC_RECEIPT.json](EA_MERCHANT_STATIC_RECEIPT.json)。

## 获取与可分发边界

1. **公开仓库、安装包或证据中只发自行编写的检查/变换脚本、必要标识符、哈希和最小运行结果。** 不提交、镜像、缓存到共享制品或二次上传第三方 Mod 文件、资源、生成的 EA 副本或测试用 NPC XML。日志只允许使用必要的运行事实，不做第三方文档/配置导出。
2. 原包只能由使用者或测试环境从 Valve 的 Workshop / SteamCMD 另外取得。不抓私人支持项、不绕过访问限制、不要求提供 Steam 登录凭据。上述文件路径和精确哈希只能验证本次拿到的字节等于先验锁，不代替服务端身份凭证。
3. Workshop 的可订阅性不证明作者授权重新分发。我们未在核对的公开 [EA 页面](https://steamcommunity.com/sharedfiles/filedetails/?id=2764968387) 找到对第三方修改版再分发的明确许可；[Steam 订户协议 §2、§6](https://store.steampowered.com/subscriber_agreement/) 也区分订户使用、适用条款与上传者权利。这不是法律结论。未来如需上传修改版或船队包接纳，应先核对适用条款与作者权限；更好的长期修复是原作者更新 Workshop，之后重新锁定其官方字节。
4. CI 仅在一次性 runner 中使用下载原始内容：不运行面向公众的服务器，不对玩家开放调试命令，不打包原包或试验资产。独立验证 CLI 不联网，不往安装目录写入。实验不支持覆盖局域网游戏或把临时副本导出供游玩。

## 严格重建与两档证据

| 档位 | 原始 XML SHA-256 | 原始条目数和 EA 位置（从 0 计） |
|---|---|---|
| rich | `b1b97d830a0829c4483247b933efe2c99bceab6f7db348ccb7ccaee5bc033f87` | 31，其中 23 个 Workshop，位置 11 |
| compact | `b7cc870de8bc12722712acd7e4187376f74ea77a9d2a51178b07ccadb4d937a0` | 19，其中 13 个 Workshop，位置 7 |

任何档位其他字节，包括只改顺序、名称、换行符，均拒绝。来源版本/游戏版本、EA 3 份关键文件、整棵包树（文件路径、目录与 SHA-256）、修改后的两个精确文件均要通过；不存在“未知版本先复制试试”的兼容路径。锁定源树 `f811e50dd3aded440205a66dd8d5b592bb9965908d6d0629a70a002fb40aff66`（434 文件／21 目录），计算目标树 `79143339692861ad5322541cb06e75858a361a062f6e3a5fa0a040e6499db155`。来源是 Windows SteamCMD `workshop_download_item 602960 2764968387 validate` 与独立公开元数据项（Workshop update `1796686019`），见 [固定版本根目录回归](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48063773662)。整树检查针对 EA 包，不声称其它数十个 Workshop 都经过全树锁。拒绝目录/包内符号链接、NTFS reparse points、大小写歧义、任何复制前后漂移。临时目录使用独占系统临时路径；包含程序异常路径的释放，不改源目录，不让原包和修改后的 EA 同时启用。

在已按适用条款合法获得原 mod 并复制到隔离 SteamCMD 下载目录的测试机器上：

```text
python scripts/ea_merchant_repro.py --package <隔离SteamCMD>/steamapps/workshop/content/602960/2764968387 --profile release/steam-ready-v1/profiles/QYZ_ONE_CLICK_PREPLAY_V1.xml
```

替换成 `QYZ_ONE_CLICK_PREPLAY_COMPACT_V1.xml` 即测另一档。建议通过 Git 获取精确 XML、不要用会同步 CRLF 的导出来源。脚本只在临时目录试做，返回摘要后删除，不产生可分发 ZIP。专服试验也销毁启用的 EA 复制件与模拟 NPC 定义。永久留存只使用本目录结构化凭证，不用短期 Actions artifact 充当唯一结论。

## 运行判据

使用同组真实 Windows 新档与 Dugong 开局，有 20 秒正常运行；先查引擎仍校验修改副本，验证两项真实 ItemPrefab 实例化，再调用原生 `spawnnpc outpostnpcs1 merchantmedical` 观察原表。rich 叠有 T.S.M，可能覆盖原 NPC 或随机选其它套装，三种情况都不能当作 EA 第三套装回归通过。为消除随机及覆盖，锁定原 NPC 精确第三套装，测试目录临时生成两个只差一处标识符的 NPC set（非新增玩家内容）：正例必须真的生成原武器与 6 枚已注册的弹，原始负例必须生成原武器而准确报 6 次旧引用缺失；过滤只在原始负例命令之后且只针对预先指定的错误，其余错误仍失败。首次 rich 实际生成了另外的夜店商人缺失项 `merchantnightclub → scp_m27`；该唯一已知错误只允许专门实验继续读取医疗链，始终留在真实 material-errors，不能被解释成 rich 通过。原生路径依据 [Barotrauma 调试命令](https://github.com/FakeFishGames/Barotrauma/blob/master/Barotrauma/BarotraumaServer/ServerSource/DebugConsole.cs) 与 [HumanPrefab](https://github.com/FakeFishGames/Barotrauma/blob/master/Barotrauma/BarotraumaShared/SharedSource/Characters/HumanPrefab.cs)；实际结果必须由锁定版本日志复核，而不是以当前上游代码替代。

上线阻塞仍未消失：原作者正式改版，或维护者明确批准合规的使用者端方案后，还需新的正式安装、Windows 客户端首玩、退出/回退、其它舰船、存档/重开和组合门禁。不要改冻结的世界首发，不要让证据整理挡住它。

## 已核验的结果（2026-12-08 UTC）

两档均独立由 Windows SteamCMD 从 Workshop 下载，重算并通过相同的 EA 整树锁，再分别在锁定 XML 配置上实际开新档、Dugong 开局并存活 20 秒。验收对象明确包含两份暂时生成的 NPC 实验条目，不是冻结首发或安装器。两个参加者仅为诊断用生成文件；原始与修正的第三套装是同一个真实回合的 A/B，不靠换种子找一次无报错。

| 档位／种子 | 原样第三套装 | 修正后第三套装 | 当前此轮材料错误／清理 |
|---|---|---|---|
| [rich / LocationName.city.1843](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48064522393/job/147470931408) | 真生成 1 把原武器，旧弹药缺失 6 次 | 真生成原武器 1 把、修正弹药 6 枚，无缺失 | 正常阶段 0；EA 复制件和测试用 NPC 生成目录已删除 |
| [compact / LocationName.generic.651](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48064522393/job/147470931322) | 真生成 1 把原武器，旧弹药缺失 6 次 | 真生成原武器 1 把、修正弹药 6 枚，无缺失 | 正常阶段 0；EA 复制件和测试用 NPC 生成目录已删除 |

两档都单独运行了原 `outpostnpcs1/merchantmedical` 命令；这两次随机取样没有出现目标武器或子弹，不能作为修复证明。真正证据是随后被强制选择的原始第三套装。负例六条在两份原始日志都明确由测试包报出，不是误计其他商人。远端 CI 的 4 项组合全绿仅表示本轮两档及订阅闭包；**首轮 rich（`LocationName.generic.14118`）另有夜店商人 `scp_m27` 缺失，仍未修复**。因此 rich 全量 PENDING/BLOCKED，不把本次两个种子外推。compact 同样没有客户端、长期游玩或首发资格。

永久证据：[EA_MERCHANT_REPRO_EVIDENCE.json](EA_MERCHANT_REPRO_EVIDENCE.json) 含原始 artifact ZIP SHA-256、控制台及原始 JSON SHA-256、两档原始和生效配置 SHA、二进制 SHA、初次错误与实测边界。GitHub Actions 的 ZIP 仅辅助核对，可到期；资料本身不需要 ZIP 即可阅读。
