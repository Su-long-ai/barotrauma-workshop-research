# 仓库巡检：从问题直达证据

| 我想知道 | 在哪里看 |
|---|---|
| 当前包装了什么、能否晋级、未验证项 | [全局状态](../../STATUS.md) → [七条研究路线与其它交付入口](../ROUTE_INDEX.md)。静态、安装器、实机验收分开。 |
| 哪些分支还留有独有内容 | [冻结分支清单](INDEX.md)；在当前 CI 产物 `inventory.json` 的 `branches[].relation` 看与 main / integration / release 各自的提交差和同路径文件差。 |
| 某个工作流可否替代旧工作流 | [权威分支逐文件对照](workflows.csv) 看 blob、触发、权限和候选关系；再查[真实运行记录](HISTORY.md)。同名、同类、甚至同一 blob 均不证明在不同 ref 上运行等价。 |
| 某个历史文件在哪里，是否还有其他版本 | [最近一次巡检](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/workflows/repo-inventory.yml) → 对应 run 的 artifact → `catalog.csv`，筛 `path` 或 `kind`；`git_blob` 区分同名不同内容。打开 `inventory.json` 取该分支 SHA，由 SHA 与路径打开原件。 |
| 快照以后新增、改名、消失了什么 | 同一 artifact 内 `drift.json`：分支新增/消失、分支 head 变化、工作流路径增加/消失、新/已知 YAML 解析问题。消失不等于删除证据。 |

## 每次变更怎么保持整齐

1. 路线负责人先读[贡献规则](../../AGENTS.md)，在对应的唯一 STATE 写结论、证据、未验证项和下一步；新路线补[索引](../ROUTE_INDEX.md)，不再造总状态。改发布物时由 release owner 更新精确 ZIP、配置与证据；影响晋级或总状态时由 integration owner 更新根状态并复验。
2. **只读事件巡检**在本工作流进入默认分支后，对面向 main 的 PR、main 推送、分支创建/删除执行；周一 02:31 UTC（北京时间 10:31）兜底重读所有远端分支，亦可手动运行。普通研究分支上未进 PR 的单次推送不是真正的实时触发。无 Dot 订阅、无需本机在线；不会上传 Steam、写仓库、删分支或运行任一历史游戏测试。巡检不代替项目原来的门禁。同一个周一触发还单独运行[已发工坊内容锁](../preplay/collection/README.md)：匿名下载并哈希已发公共包，不运行游戏和模组；普通仓库推送不做这次下载。换发布但未重审锁时指明过期，不继承旧 PASS。
3. CI 的结果绑定 run ID 和 attempt，artifact 保留 30 天。证据不全、读不到元数据或新 YAML 未能解析，会保留已有结果并让该次检查失败；不把缺失当 PASS。Actions 本身若超配额/停用，则没有新结果：用下方本地命令，并以实际采集时间为准。
4. 需要更新快照时另开治理 PR，在 `refs.json` 和 `roles.json` 固定准确来源，重生成 INDEX、CSV 和 gate-state，说明新增/移除及已知解析问题，保留旧快照的提交。**不可通过重制基线绕过新故障**。已知旧工作流保留复现；有短期/高危副作用的工作流不作为巡检的一部分。退休须另附 trigger/ref、主要输入/脚本、副作用、成功和失败行为、替代测试等价证据及回滚。不能凭名字或近期没运行就清理。
5. 原始闭包/游戏数据继续在本来的分支目录；本表和 CSV/JSON 记录位置、哈希与门禁，不是第三份项目状态。定期产物不回写 main，避免 CI 自激活和无意义提交。

## 可复现

要求 Python 3.12、Git 和 PyYAML 6.0.3；在仓库根目录、完整克隆中执行。盘点从 Git 读取对象，不 checkout 或执行分支中的内容。

```sh
git fetch --prune --no-tags origin '+refs/heads/*:refs/remotes/origin/*'
python -m pip install PyYAML==6.0.3
python scripts/validate_repo_status.py
python scripts/repo_inventory.py --compare-refs docs/governance/refs.json --out /tmp/baro-now
python scripts/workflow_run_evidence.py --repo Su-long-ai/barotrauma-workshop-research --inventory /tmp/baro-now/inventory.json --out /tmp/baro-now
python -m unittest discover -s scripts/tests -v
```

复算冻结版本（旧对象仍可取得时）：`python scripts/repo_inventory.py --refs docs/governance/refs.json --out /tmp/baro-pinned`，比较 INDEX.md、workflows.csv 和 gate-state.json。**实时巡检对比的是已提交的最小基线，不依赖远端永久保留旧分支对象。** 不同时间的运行历史不能逐字匹配；冻结 CSV 的采集范围和 SHA256 见[运行历史说明](HISTORY.md)。

## 已识别的例外（不在本 PR 暗中修复）

旧分支 hostile-ecology-2026-12-08 留有一份[不可解析的工作流](https://github.com/Su-long-ai/barotrauma-workshop-research/blob/2c1c8b449a49a31ad2e35a3b08f4cc9ef9a0e6b9/.github/workflows/hostile-high-difficulty-completion.yml#L80-L82)：嵌入的 Lua 从第 80 行开始不再缩进在 YAML 多行脚本内，解析器在第 82 行拒绝。不是 main、integration 或 release 工作流；应由该路线在专门分支校验整段缩进与实际运行，然后更新证据。本次只记录，不触发该游戏测试。
