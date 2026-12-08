# 旧验收不能丢，也不能当成新版已经通过

看 [逐模组历史验收表](HISTORICAL_MOD_ACCEPTANCE.csv) 或 [分环境与配置的证据明细](HISTORICAL_EVIDENCE_DETAIL.csv)。按 Workshop ID 核对两套旧发布 XML 与两套待验 XML 中的归属。这里的“验过”表示某个旧版本/环境下的指定动作已过，不等同于现在正式启用、在 Steam 合集内、或当前启动配置通过。

| 经典内容 | 已证实 | 仍不迁入当前默认的原因 |
|---|---|---|
| **Barotrauma 3D＋汉化** | 0.1.5 的固定原始 DLL／修补后的 DLL 与独立汉化，Windows V4 可载入存档进入游戏、第一／第三人称、移动、中文设置；0 重大错误。 | 未修原包有 CS0433；补丁只认固定 SHA，客户端、加载顺序、游戏与包更新都要核对。这是实测旧路线，不是元数据，也不在 rich/safe。 |
| **ConditionBars Fixed / Crew Health Display** | 实际包和源码已审；Linux 1.15.34.1 两个精确隔离配置都成功起专服、真实开局且无编译／包错误。ConditionBars 已有 4 键中文增量。 | 用过的服务端配置非现行两套；客户端 HUD、标签、交互和性能未验。Crew DLL 仍有可见英文。 |
| **DDA＋四个 EK 重制组件** | 使用指定 VCE 重建的 Linux full 组合实际选择关外并开局，DDA/Gunsmith 就绪、四个 EK 无重复、材料错误 0。另有 Windows **仅 DDA＋重建 VCE 启动**通过的独立记录。 | 不把四 EK Linux 的结果迁给 Windows；不把 stock VCE、不同 EK-alternate 的失败、武器实用或客户端合成一个 PASS。 |
| **Anomalous Artefacts＋汉化** | 世界 V5 OPTIONAL：战役新建、开局、保存重载，6/6 生物、12/12 物品；另有 7/7 任务注册、4/4 脚本事件初始化，并保留 0 中文缺键/占位冲突的组合记录。独立敌对路线确实命令选中遗迹、洞穴、灵能苔三种 ID 后开局。 | 三项任务测试有 mission-type fallback，没证明实际完成/奖励；肖像/Prefab 行为与新配置客户端待确认。内容风格改变，保持 OPTIONAL，不在两套候选。 |
| **QuickInventoryKeys** | 含该包的 Linux QOL recommended 实际在 Dugong 真开局；加入 Kubek 3.5.5 的独立轮仍通过。 | 是随整组开局，不是客户端按键验证。现组合 Kubek 3.5.6 与本次 rich/safe 未继承旧结果。 |
| **已验舰船、DTV-N、BetterHealthUI、New Wrecks、More Content、Rebound** | 明细另收录逐船精确选择/开局、本地生成 DTV-N、Windows BetterHealthUI 医疗中文与重启、世界存读、专服两轮生命周期等。 | 欧若拉 MK-X/奇点级虽曾旧配置开局，后来无 DLC 资源探针仍发现缺件；已验单项也不保证现行整包。 |

当前 rich **23/23**、safe **21/21** 的公开 Workshop 项能在历史实跑中找到直接或同组证据。这批旧成果够用作优先验证输入，不是全套新组合已通过，也不代表每个按键、武器、船或任务均已实测。

## 扫描范围与可复现

- 完整保留旧 [154 目录+1,581 开放候选快照](PREPLAY_SOURCE_SNAPSHOT_2026-12-08.tar.gz)，没有修改“当时能看到什么”。压缩包旧表中的“仅元数据”是当时的索引结果，不代表没有实测；本次已覆盖的以新表为准。
- 已盘点 **47 个固定分支头**中与 client acceptance / runtime / round / campaign / result / gate 有关的 381 个 Markdown/JSON 路径、463 个路径/内容版本。新表保留旧 154 项并扩展到 165 项：29 项有明确单项或限定组合的直接证据，50 项有直接或同组合证据，共 212 条详细关联。扫描盘点**不等于逐个判决所有文件和历史提交**，也未搜 Steam 全站。
- 新汇总优先读取[人工核实的原始来源与断言](HISTORICAL_ACCEPTANCE_SOURCES.json)，外加自动复核 13 个跨路线实验 JSON。只把能找回旧 Git XML、语义哈希精确匹配、确有 `Round started.`、无编译包错误的结果联入“同组合参加”；不从静态 PASS 或配置名字推论运行通过。其余记录保留在[扫描收据](HISTORICAL_SCAN_RECEIPT.json)中：有明确失败的不会入 PASS，语义哈希不符也不会用来自动赋级；这不否认它们可能有作用域内的其他证据。
- 逐模组表区分“直接历史验收”“只随旧组合加载”“本轮未确定证据”。不能把第三种叫「从未测试」；已有历史记录只说明当时的组合，候选目前仍以[精确运行流程](PREPLAY_INTAKE.md)核实，不要求本机在线、不会改私人 Steam 或游戏。

```sh
python docs/preplay/build_historical_acceptance.py --repo . --out /tmp/baro-history \
  --survey-from docs/preplay/HISTORICAL_SCAN_RECEIPT.json
```

收据固定检索输入，冗余证据保持在原分支。以后新增合格证据要交原始结果、精确 XML/补丁版本、可复验哈希和“不证明什么”，刷新两张可阅读表，不覆盖原始验收。
