# GitHub Actions 运行历史：快照与更新方法

- 冻结记录：[逐工作流最近成功、失败和运行](HISTORY_2026-12-08.csv) · [机器可读的覆盖说明](HISTORY_COVERAGE_2026-12-08.json)。
- 本次快照：2026-12-08 11:09:42 UTC（北京时间 19:09:42）。通过 GitHub Actions 的仓库级只读接口，读完当时可见的 **1,712 条运行（18 页）和 327 项注册（4 页）**；所有页的总数一致，无重复或无法映射的记录。运行证据最新记录为 [2026-12-08 10:58:29 UTC 的 main 治理检查](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48045094120)。
- 对照 [固定 Git 引用](refs.json) 的 **42 个分支、328 种工作流路径**：324 个路径有可见运行；按“路径 + GitHub Workflow ID”共有 330 行，其中 295 行有成功记录，98 行有失败记录。一行可同时有成功与失败。**77 个 main 独有工作流**中 76 个有可见运行、72 个至少有一次 success、18 个至少有一次 failure；windows_runtime_evidence_v2.yml 是未观察到运行的 main 独有项。
- 当前 Git 路径中另外三个未见运行：hostile-audit-postprocess.yml、nt_guide_cn_pair_audit.yml、performance_runtime_probe_v1.yml。另两项仍有 GitHub 历史元数据但不在本次 fetched 分支树：military_advancedarmor_repair_compat_v1.yml、qol_staging_kubek_runtime.yml。均保留现状；不把无记录当作“从未运行”或“可以退役”。

## 怎么读

1. 先在分支/工作流索引找到要核对的当前文件路径与 Git blob；再按同一路径找历史 CSV。路径相同但 GitHub ID 不同的记录不合并。
2. 取每个路径/ID 可见的最新记录和最近一次明确的 success、failure（按创建时间排序）。cancelled、timed_out、skipped 等是单独的 GitHub 结论，不计为 failure；非 success/failure 的最新记录仍显示。只看到 GitHub API 返回的最新 attempt，并非所有重跑的尝试。
3. 最近成功/失败栏的 RECENT、STALE 分别表示记录创建距采集基准不超过／超过 30 天，NOT_OBSERVED 表示在本次范围内没看到，不能解释为“从未失败”。即便 RECENT，head SHA 也**不等于**当前工作流 blob、checkout ref、实际游戏版本或 profile hash，不能用来替代配置证据。仅保留失败状态及其 run 链接；原因需点开对应任务日志核对，索引不下载日志。
4. FULL_VISIBLE 表示完整抓取这次接口宣告且返回的可见记录，不含已删除、权限不可见或已超 API 范围的历史。分页限额、翻页时总数变动、请求失败、重复或异常记录都会留下覆盖警示，不能扩大结论。

## 如何更新

维护者用当前已取回的 Git 引用生成 inventory.json，再运行：

    python scripts/repo_inventory.py --out /tmp/baro-inventory
    python scripts/workflow_run_evidence.py --repo Su-long-ai/barotrauma-workshop-research --inventory /tmp/baro-inventory/inventory.json --out /tmp/baro-inventory

已有 GitHub Actions 只读权限时，可从环境安全提供 GH_TOKEN；不要粘贴到日志、PR 或仓库。GitHub 自动查询仅需要 actions: read。输出 workflow_history.csv 和 workflow_history_coverage.json；部分覆盖时仍产出并返回 2。覆盖 JSON 也记录工作流路径集合、采集脚本与 CSV 的 SHA256；这是仓库治理证据，不适用游戏版本/配置 hash。每次输出都应注明抓取时间，不用新快照覆盖历史证据，不用历史 CSV 冒充当前运行状态。

可用 python -m unittest discover -s scripts/tests -p test_workflow_run_evidence.py 验证分页、部分失败、空结果、过期和隔离行为；本测试不联网。采集器仅走仓库级 Actions GET，不触发、重试或修改工作流，也不会接触 Steam。
