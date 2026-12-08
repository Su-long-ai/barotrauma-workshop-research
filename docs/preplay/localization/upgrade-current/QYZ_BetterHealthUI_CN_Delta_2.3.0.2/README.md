# BetterHealthUI 首次公告简中别名 — current-root owner upgrade

这不是新增第 22 个 B0 包，而是对现有 `QYZ BetterHealthUI CN Delta 2.3.0.2` 的**同名后继内容**。当前 B0 不自动应用。

## 已闭合

- 2026-12-09 重新下载 Workshop 3231293294：2.3.0.2 / 1.15.34.1；
- 当前 `Windows/Client/BetterHealthUI.dll` SHA-256 为 `f134dffb37257c172c6753c443480959fda4b5ea9658b39c6d08c4f540ae889c`；
- 它与旧 #52 的真实编译 DLL resolver probe 使用的二进制逐字节一致；
- 因此旧 probe 锁定的 MVID、`ResolveText` IL hash、14 个公告字段测试仍绑定**当前**根包，而不是只绑定版本号；
- shim 只 prefix `AnnouncementManager.ResolveText`：只有请求 `Simplified Chinese` 且 canonical 键不存在时，才回退到旧的 `SimplifiedChinese`；英文/俄文/繁中和已经存在的 canonical 简中不被覆盖；
- Dispose 会移除自己的 Harmony patch。

## 仍未闭合

真实 Windows 图形客户端尚未打开“未读公告”验证。下一次隔离 client acceptance 应用本目录**替换**现有同名 owner support，验证首次公告简中、英文/俄文不变、关闭/重启和卸载回滚；不要修改或清空用户自己的公告已读状态。

`VALIDATION.json` 是当前根包与旧 exact resolver probe 的交叉绑定证据。
