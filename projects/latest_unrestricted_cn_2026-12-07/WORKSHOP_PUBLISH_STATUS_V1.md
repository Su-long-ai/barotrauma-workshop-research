# QYZ Barotrauma Workshop 发布记录 V1

更新时间：2026-12-07 16:04（本机时间）  
游戏：Barotrauma 1.15.34.1  
当前可见性：**Private（私有）**

## 已上传的 QYZ Workshop Mod

| Mod | Workshop ID | 状态 | Steam 依赖 |
|---|---:|---|---|
| QYZ Barotraumatic 简体中文补充包 | `3852297547` | Private / 已回读 | `2518816103`、`3073925793` |
| QYZ Enhanced Armaments 简体中文补充包 | `3852298238` | Private / 已回读 | `2764968387`、`3736991687` |
| QYZ BetterHealthUI 简体中文补充包 | `3852298276` | Private / 已回读 | `3231293294`、`3638836658` |

每个包只上传 QYZ 自己编写的增量中文文本、`filelist.xml` 和说明，不包含原 Mod 的 Lua、DLL、贴图或其他原作者文件。Barotrauma 包内依赖与 Steam Workshop Required Items 均已登记。

## 默认 NEUTRAL 总合集

**QYZ Barotrauma 中文战役合集 V1**  
Workshop ID：`3852298337`  
链接：https://steamcommunity.com/sharedfiles/filedetails/?id=3852298337  
状态：**Private / 已回读 / 17 个子项全部加入**

组成：原 NEUTRAL 的 15 个 Workshop 项目 + QYZ 自制的 Barotraumatic、Enhanced Armaments 两份中文补充包。Steam 回读显示 17/17 项均已添加。

BetterHealthUI 是可选扩展，已单独上传，但刻意不放进 NEUTRAL 默认合集。

## 暂不上传的内容

- Kubek 3.5.2 的 XML 中文包虽已完成，但 253 条直接 UI 文本目前通过修改原 Mod Lua 文件的确定性补丁实现，不是独立 Workshop 内容包；在改造成独立插件前不发布该部分。
- Barotrauma 3D 的兼容修补针对原程序集，不是普通内容包，不与汉化包混装发布。
- NTCS、EK、VWO、Baroverhaul、COL 等仍属于延期 profile，不进入首发合集。

## 隐私与后续

当前三个 Mod 和总合集全部为 **Private**，尚未公开发布。可以先在自己的 Steam 账号下订阅测试；确认无误后，再统一调整为 Friends Only 或 Public。后续更新应从仓库 `workshop_publish_staging` 对应目录提交更新，不要直接改 Steam 云端副本。

机器可读结果：`workshop_publish_staging/PUBLISH_RESULTS_PRIVATE.json`  
发布清单：`workshop_publish_staging/PUBLISH_MANIFEST_PRIVATE.json`
