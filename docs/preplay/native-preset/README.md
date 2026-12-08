# 复验原生工坊预设

入口：[当前规则、证据与状态](STATE.md)。Python 3.11+，只有标准库。示例中的文件名及目录是占位，按已授权的真实来源指定；本工具不搜索账号、浏览器或凭据。

```sh
python scripts/verify_native_workshop_preset.py \
  --plan public-plan.json --plan-sha256 <独立记录的公开计划SHA256> \
  --profile frozen-profile.xml --runtime-evidence-archive <公开原始运行ZIP> \
  --raw-download-root <Steam原始下载根> \
  --owner-snapshot <私域拥有者快照.json> --private-bindings <私域绑定.json>
```

默认无写入。需要交件时加 `--out <已核私域目录下未存在的新子目录>`。只取通过 SHA 核验的 `NATIVE_WORKSHOP_PRESET.xml` 私发给拥有者；`PRIVATE_READBACK.json`、拥有者回执和绑定文件一律不进入 GitHub / CI。Windows 支持只读验证，但尚不能通过此工具可靠复核导出 ACL，因此拒绝写入；导出仅在 POSIX 上允许，并检查父目录归本人且无组、其他用户权限。使用经过明确授权的私域传输，不把拥有者数据送往公开 CI。创建后不安装、不写配置、不启动客户端或服务端。

## 输入的最小契约

| 输入 | 必须具备 |
|---|---|
| **公开计划** | `schema:1`、`app_id:"602960"`、`game_version`、`collection_id`（已有目标合集身份）、`preset_name`、`source_commit` 和 `profile_sha256`。`runtime_evidence` 提供同一个 `profile_sha256`、实际检出的 `checked_out_commit` 和原始产物 `artifact_sha256`。从已独立查验的源证据生成计划，并另外记录该计划原字节 SHA256；工具另读公开原始 ZIP，复核文件摘要、内含 `server.json` 的 PASS、Windows 新建/重载、版本、实际检出的提交、精确 profile，以及所有公开启用包的整树指纹与计划一致；不是签名或身份验证器。 |
| **公开包及支持源要求** | 计划中的 `public_downloads` 以公开 Workshop ID 为键，每行记录 `file_count`、完整树 `sha256`、算法 `method`。公开启用项必须使用 `windows-runner` 算法与公开运行 ZIP 对齐。`subscribe_only` 单列两层中受闭包要求、但不应启用的公开项。`owned_supports` 以源 XML 里的 Local 名称为键：`assets` 把有效相对路径映射到 `{"method":"raw" 或 "utf8-lf","sha256":"…"}`；`requires_public_before` 为已验证的必须先加载的公开 ID；`allowed_non_runtime_documents` 只列明确无运行引用的历史文档。 |
| **私域包绑定** | `schema:1`、同一个 `source_profile_sha256`；`supports` 行为 `local_name`、真实 `workshop_id`、有效相对路径到原始字节摘要的 `raw_assets`。绑定以拥有者实际下载文件与上传／复用原始记录为准，不按名字猜 ID。 |
| **私域 Steam 拥有者快照** | `ownerVerified:true`、`visibility:"Private"`、同一 `collectionId`、`checkedUtc`（含时区）、`orderedMemberCount` 及 `uniqueMembers` 与完整 `orderedMembers` 对齐。每行含字符串 `id`、`appId`、`ownerIsCollectionOwner`、`visibility`、当前 `workshopRequired` 数组。现有合集允许大于候选闭包；此工具不做成员差集，也不决定增删。 |

公开树算法 `windows-runner` 与 [现有 Windows 运行器](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/60890d66644d370dc6e7962201cbc01f460b893e/scripts/preplay_exact_server.py#L409-L420) 一致：按 Windows 路径顺序排列 `[相对 POSIX 路径, 文件 SHA256]` 数组，紧凑 UTF-8 JSON 后求 SHA256。独立树算法 `canonical-tree`：相对 POSIX 路径到 SHA256 的映射，键排序、UTF-8、JSON 缩进 2、末尾一个 LF 后求 SHA256。支持文本只有在计划指定时才折叠 UTF-8 BOM/CRLF；任何内容变化仍会失败。WorkshopMods 中由引擎重写过的解包缓存不是这里的原始下载。

输出不包含运行承诺。检查失败得到脱敏代号，改为复核新快照或重新锁源版本，不要修改门槛以消除失败。实际 Steam 变更、玩家 UI、原生真实 ID 生命周期及手动应用必须单独验证。
