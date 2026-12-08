# Steam 私人合集同步工具

针对 Barotrauma 1.15.34.1 的 QYZ 私人合集 3852311895。

## 做什么

- 从 GitHub 仓库中的 WORKSHOP_IDS_V2.txt 读取云端权威 Workshop 清单。
- 通过本机已登录 Steam 客户端和 Barotrauma 自带的 Facepunch.Steamworks 查询私人合集。
- 比较合集成员与云端清单，只补加缺失项目。
- 输出机器可读的验证报告，提交到 GitHub 后由 Actions 做云端校验。

## 安全边界

- 默认是 dry-run，不修改合集。
- -Apply 只调用 AddDependency 添加缺失项目。
- 永远不移除合集成员。
- 不改变合集标题、描述或 Private 可见性。
- 仅在登录账号是合集所有者且合集仍为 Private 时运行。
- 云端报告不公开额外私人支持包的 ID，只记录数量。

## 运行

在 Windows PowerShell 7 中，从仓库目录运行：

    $env:BAROTRAUMA_GAME_DIR = "D:\steam\steamapps\common\Barotrauma"

    # 只检查，不修改
    .\tools\steam-collection-sync\Sync-Collection.ps1

    # 需要补齐缺失成员时才执行添加
    .\tools\steam-collection-sync\Sync-Collection.ps1 -Apply

    # 检查完成后，将验证报告提交并推送到当前 Git 分支
    .\tools\steam-collection-sync\Sync-Collection.ps1 -PushReport

要求 Steam 正在运行且已登录；不需要 Steamworks Partner 注册或 API Key。

## 云端

steam-private-collection-sync.yml 会验证云端清单与本机生成的报告是否对应。GitHub Actions 不登录 Steam、不接触 Steam 凭据，也不会尝试修改私人合集。
