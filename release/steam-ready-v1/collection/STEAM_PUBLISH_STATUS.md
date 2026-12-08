# Steam 私人合集状态（已实测）

目标合集：QYZ Barotrauma 中文战役合集 V1.1
合集 ID：3852311895
游戏版本：Barotrauma 1.15.34.1
可见性：Private

## 当前实际状态

已于 2026-12-08 通过合集所有者当前登录的 Steam 客户端，使用 Barotrauma 自带 Facepunch.Steamworks / ISteamUGC 查询真实合集成员：

- 实际合集成员：166
- 云端公开 Workshop 清单：154
- 清单中已存在于合集：154/154
- 缺失：0
- 重复：0
- 额外私人支持包：12
- 合集所有权验证：通过
- Private 可见性验证：通过

额外 12 项均为账号所有者创建的 QYZ 私人支持包；已确认均为 Private、已订阅、已安装。为避免在公开仓库暴露私人支持包明细，云端报告只记录数量，不记录这 12 项的 ID。

## 关于旧的 result=9

此前公开 Steam Web API 的 GetCollectionDetails 对该 ID 返回 result=9。该公开查询不能读取当前 Private 合集；这不是合集未发布或不存在的证据。使用合集所有者的 Steamworks 登录态查询后，已确认合集存在且包含 166 项。

## 云端同步

- WORKSHOP_IDS_V2.txt 是 154 个公开 Workshop 项目的云端权威清单。
- STEAM_COLLECTION_SYNC_STATUS_V1.json 是本机登录态核验后生成的去敏状态快照。
- tools/steam-collection-sync 提供 Windows 本地同步器。
- GitHub Actions 校验清单哈希、成员覆盖、Private 状态和去敏报告的一致性。
- 同步器仅支持添加缺失项目；不会删除任何成员，也不会修改合集可见性、标题或描述。

当前状态：已同步，无需向 Steam 合集添加或移除任何项目。
