# 原生工坊预设：静态核验与交接

## Scope

维护一份只读核验工具。输入是冻结的本地／工坊混合候选、可读取的公开运行原 ZIP（同一 profile）、工坊原始下载字节、拥有者对现有私人合集的快照及单独的私有发件对应表。输出是可选的原生工坊预设和本机回执。工具不计算 Steam 成员增删决策，不调用 Steam，不自动应用预设。

## Current decision

**STATIC_OWNER_RAW_PASS**：仅指本次读到的实际下载字节、依赖与预设顺序通过。同一回执内原生真实 ID 运行和 Windows 客户端均为 **NOT_RUN**。不要将其当作客户端、存档、运行性能或 Steam 发布验收。

## Completed this round

- 从公开运行原 ZIP 复核实际版本、检出提交、profile、两轮状态和公开运行整树，再对每个公开启用项重算实际原始树，对只订阅项单独锁完整树；互相引用的 Steam Required Items 用闭合集合处理，不擅自启用软依赖。
- 私有包要求来自同一合集拥有者、保持 Private，且每个有效文件原始 SHA 与源内容 SHA 双锁，支持显式 UTF-8 BOM / CRLF 换行折叠。只豁免明确允许、且未被任何有效文件引用的非运行文档。所有实际 Local 条目在原序位置换为 Workshop ID。
- 快照为临时授权读取，默认 24 小时有效。旧快照、额外依赖、成员缺失、文件漂移、重解析路径或重复位置等均停止并给出脱敏理由。
- 参数未给 `--out` 时无写入；给出时仅在能核实所有者与权限的 POSIX 私域创建一个新的私人审阅子目录；Windows 不推断 DACL，拒绝导出，拒绝覆盖现有结果、游戏目录、原始缓存和 Git 工作区。输出的两个文件和拥有者输入均不得提交或上传到公开工件。

## Evidence

在仓库根目录运行：

```sh
python -m unittest discover -s scripts/tests -p test_verify_native_workshop_preset.py -v
```

25 项合成测试覆盖顺序、软依赖、循环、漂移、归一化、不可信文档、链接、输出边界和 stdout 脱敏。实际 Windows 3.11.9 的 A/B 两套原始下载已用本工具初版静态逻辑进行只读回归；A 18 启用/20订阅，B 22 启用/24订阅，均可逐字节重建各自的私域预设。公开同源专服证据：[A](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48066720564/job/147478546506) 与 [B](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48066720564/job/147478546795)。该两套用于工具回归，不是两个面向用户的合集。实际拥有者回执留在私域，不作为 CI 输入。后加的原始 ZIP 门禁已用 A、B、B0 三份真实公开产物复算；对应 Windows 合成门禁仅在更新该工具时触发。

## Blockers

真实私人 Steam 身份的运行时及用户客户端不在本工具范围内。Steam 下载齐全也不代表客户端已经把这些包导入游戏的 WorkshopMods；原生预设缺项会被游戏静默跳过。自动排序可在应用时重新排列，不是订阅顺序。

## Next actions

1. [按使用说明](README.md)为新候选保存公开 PIN 和真实私域拥有者回执，先无写入运行，失败就查对应明确状态。
2. 只有通过并由发布负责人选定方案时，才在用户私人目录导出 XML。最终是否缩减、写入或回退 Steam 由另一个独立流程决定。
3. 用户在允许的时机正常进入游戏让已订阅包导入；通过“加载模组列表”核对条目数和实测顺序后自行应用。尚在玩的游戏、其存档及其配置不属于本工具。

## Changed files

- [核验实现](../../../scripts/verify_native_workshop_preset.py)
- [合成测试](../../../scripts/tests/test_verify_native_workshop_preset.py) / [Windows 3.11 合成回归](../../../.github/workflows/native-workshop-preset-smoke.yml)
- [调用方法与输入说明](README.md)
