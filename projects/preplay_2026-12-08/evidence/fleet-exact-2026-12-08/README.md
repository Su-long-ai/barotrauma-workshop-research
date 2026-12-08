# 舰队游玩前验证：精确配置存档

这不是新的发布或合集变更。保留两份未改动的 CI 原始结果 JSON、短日志、分类表和来源校验和，GitHub Actions 附件过期后仍可核对。

## 证据

- [Linux 逐舰真实运行](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48059434627)，被测提交 [420df9f0](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/420df9f047655c38d906b36979cb690d2b48fbd8)。测试 Barotrauma 1.15.34.1 Dedicated Server，不是 Windows 客户端、船操控、帧率或游玩验收。
- [RICH 原始结果](RICH_FLEET_EXACT_RESULT.json) / [SAFE 原始结果](SAFE_FLEET_EXACT_RESULT.json)：是两个附件内 FLEET_EXACT_RESULT.json 的原始 UTF-8 字节。
- [分类 CSV](CLASSIFICATION.csv) · [短原始日志摘录](SHORT_LOGS.txt) · [档案来源和原始 ZIP SHA-256](PROVENANCE.json) · [仓库内文件 SHA-256](SHA256SUMS)。完整 ZIP 不入库，原 SHA-256 与 GitHub 发给本次核对的摘要一致。
- [当前 Barotraumatic 单包取证](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48060074001)：Events/randommissionevents.xml 中发现 Watcherold 15 次、Charybdisdol 1 次事件引用；已扫描的包中未找到可识别定义，另有 28 条文件声明待分类，不排除其他包提供。结合旧 Windows 及新 Linux 的实际缺 prefab，问题留在世界层；仅一次干净的种子不能免除。

## 精确配置与处置

两组都是五艘逐一真实选中、进入 round 并观察至少 20 秒，各次实际启用 LuaCs/C#、编译及实例化、执行 Lua。该结论与每艘资产/警告是否验收通过分开。

| 配置 | Workshop / 本地 / Vanilla | XML 文件 SHA-256 | 原 CI 附件 |
|---|---|---|---|
| RICH | 23 / 7 / 1 | b1b97d830a0829c4483247b933efe2c99bceab6f7db348ccb7ccaee5bc033f87 | [16167713146](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48059434627/artifacts/16167713146) |
| SAFE | 21 / 5 / 1 | e8ffdd6947bb9748ce3afdb875252a5d6d4df1081bbb7cb376e2980c85c2c255 | [16166138695](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48059434627/artifacts/16166138695) |

| 船 | RICH | SAFE |
|---|---|---|
| D-15 | PASS | PASS |
| Bastion | 这个种子 PASS；同配方此前有世界层 Watcherold 缺件 | 无 T.S.M；108 条 prefab 缺失，已重复出现 |
| 潜龙 | 1 条对接/船壳警告，REVIEW | 同左 |
| 海夜曲 | 6 条对接/船壳警告，REVIEW | 同左 |
| 海鲨 | 1 条对接/船壳警告，REVIEW | 本轮 PASS |

两套都不视作整队验收通过。D-15 是两个精确组合多次测试最稳定的舰；换组合、Workshop 内容或本地支持包后，不继承本轮 PASS。
