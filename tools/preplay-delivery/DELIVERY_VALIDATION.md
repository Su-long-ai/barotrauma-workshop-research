# 一键交付构建与安装烟测

此目录的工具只生成和校验 ZIP，不登录、不发布、不修改 Steam，不包含工坊原包。默认生成 **DIAGNOSTIC_NOT_FOR_INSTALL**；即使手动调用其中的安装脚本，也会拒绝写入。游玩前验证尚未完成时，不得把此包作为已验收发布。

## 固定来源与构建

- 仓库：Su-long-ai/barotrauma-workshop-research；Git 精确来源 2fc266b5a5b27923edf6d0edb7917db52a092ead。
- 配置 XML 原字节及顺序用仓库的 CANDIDATE.json 或 CANDIDATE_SAFE.json 校验；通过 Git 对象而不是工作区读入本地支持包。
- 生成文件按路径排序、固定元数据、ZIP_STORE，避免版本、压缩器、时戳与 Windows 换行导致字节差别。同一个输入两次构建的 ZIP 字节相同；侧车提供 SHA256。
- 逐项订阅链接及递归 Steam Required Items 来自项目脱敏证据；ACTIVE 与 SUBSCRIBE_ONLY 分开。实际安装顺序由 LOAD_ORDER.csv 和原样 XML 明确，不靠 Steam 合集顺序。不发布私人支持包 ID、账号、凭据或私有详情。
- 仅选择所引用、Git 内 QYZ 目录、没有 Workshop 身份的本地包；拒绝游离二进制和第三方原始包。
- 正式模式需 --approval 与 --approval-sha256。审批 JSON 必须据原始证据构建，不能手填 PASS：需绑定 Git、原样 profile / 语义 hash、Steam 收据 hash、支持包完整树、启用 Workshop 完整树（仅订阅项绑定 filelist）和 Steam 实测客户端 build ID。每项游玩前验证必须引用同 commit／同 profile 的 Actions 证据 URL 和 SHA256：static_dependencies / windows_dedicated_server / true_round_start / vessel_safety / installer_smoke。该输入不包括用户实际上手游玩的验收。

命令示例（在三个脚本同目录运行）：

    python build_preplay_delivery.py --repo /path/to/repo --commit 2fc266b5a5b27923edf6d0edb7917db52a092ead --profile QYZ_ONE_CLICK_PREPLAY_SAFE_V1.xml --candidate projects/preplay_2026-12-08/CANDIDATE_SAFE.json --receipt projects/preplay_2026-12-08/STEAM_REQUIRED_ITEMS_LIVE_2026-12-08.json --out QYZ_PREPLAY_SAFE_DIAGNOSTIC.zip
    python -m unittest -v test_preplay_delivery

## 安装与回退边界

Windows 拒绝 Barotrauma 或 Dedicated Server 运行中写入；Steam build、下载目录、包名、同名目录、包文件树和目标文件均先预检。只新增一个可选择的 ModList 和选中 QYZ 本地包。已有同名若完全一致就不写，若不一致就停止，绝不覆盖。存档、当前 config_player.xml、Steam 订阅和现有游戏文件均不改。回退记录此次从「不存在」新增的路径和哈希，只移除字节完全未改动的此次输出；已有同名文件没有被覆盖，因此无旧文件需恢复。如果传输中断、工具报告失败或系统异常重启，请先查安装回退记录和本次唯一前缀的 ModList；时间上不能宣称文件系统事务绝对原子。

## 实测（夹具，不是游戏验收）

- Dot 云端 Linux，包含只读预检的 9/9 项通过；此前 Windows 后台隔离临时目录 8/8 通过，新增预检见本提交的 Windows CI。
- 覆盖诊断拒绝且无写入，精确配置与过期门禁拒绝，订阅闭包不完整拒绝，安装前 build／Workshop树／篡改检查，运行中拒绝，同名异内容拒绝，正常复制、二次运行幂等、保留先前存在的相同包、回退、用户手改后拒绝删。
- 修复后正式候选 Git 输入两次构建 ZIP 完全一致，ZIP CRC 与侧车验证通过；仅诊断用途。rich 23 个启用 Workshop + 2 个仅订阅；safe 21 个启用 + 0 个仅订阅。不含第三方 Workshop 原始包。
- Windows fixture 不读真实 Workshop 缓存或游戏数据，不启动、关闭或切换游戏，不调用 Steam，未宣称真正游戏运行、实机存档或回合已通过。
