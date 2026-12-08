# 性能优化与完全定格诊断 — 当前状态

更新时间：2026-12-08  
目标版本：Barotrauma 1.15.34.1

## 核心结论

此前用户遇到的游戏画面完全定格仍然是 **UNATTRIBUTED（原因未归因）**。当前证据没有证明任何一个 Mod 是该事故的原因。风险重叠、源码可疑或社区崩溃报告都不能替代因果复现。

## 当前性能候选

- Enhanced Loading：当前发布默认配置包含。
- Rebound Guard / Performance & Anti-Rubberband：当前发布默认配置包含。
- Shadow Culling：保留独立 A/B，不进入默认配置；其主要收益和风险必须在真实客户端/GPU 验证。
- ItemOptimizer：HOLD。当前包与 1.15.34.1 API 有静态不匹配，隔离测试出现预期编译错误。
- NoMoreRubberbanding、ProjectEP、PerformanceEnhancement：作为替代路线独立比较，不与当前主线盲目叠加。

## 已通过的服务端证据

runtime_gate_v1/RESULT.json 标记 passed=true，main_server_lifecycle_ready=true，full_stack_server_lifecycle_ready=true。

已记录：
- Rebound Guard、Enhanced Loading 与主候选组合干净加载；
- Enhanced Loading 单独、Rebound Guard 单独及两者组合完成两轮 StartRound → EndRound；
- FULL 旧 profile 完成两轮生命周期，Rebound Guard 安装/回退特征与对应 C06 基线一致；
- 相关记录没有 material errors。

**适用边界：** 上述 FULL 生命周期证据的 profile hash 为 f691cf1b...；全局兼容审计当前期望 FULL hash 为 80e643e4...。因此这份服务端证据不能解除当前 FULL 晋级阻塞，必须按最新精确 profile hash 重跑。

## 尚未通过或尚未完成的门禁

- 当前精确 FULL / COMBAT / FLEET 组合运行时与 round-start 证据：全局门禁仍 BLOCKED / STALE。
- Shadow Culling：真实客户端渲染正确性、p95/p99 帧时间、卸载后 worker 状态未闭环。
- Enhanced Loading：服务端两轮生命周期已过；客户端加载、生成与反复切换测试仍需完成。
- Rebound Guard：服务端加载/生命周期已过；真实多人同步、延迟加入、断线重连和 correction/input backlog 仍需测量。
- 之前完全定格：仍需在复现时捕获 hang dump、主线程/worker 栈和最后进度标记，不能推测归因。

## 晋级规则

服务端启动、round-start、客户端渲染、多人同步、性能 A/B 是独立门禁。任何 profile 内容或顺序改变后，旧运行时结果必须与当前 profile SHA256 比对；不匹配即 STALE。

## 下一步

1. 用当前精确 profile hash 重跑全局 FULL / COMBAT / FLEET 运行时门禁。
2. 进行 Shadow Culling、Enhanced Loading 的真实客户端 A/B。
3. 为 Rebound Guard 做至少 host + client 的多人同步测量。
4. 如果定格复现，先采集 dump/栈/进度证据，再做 A-B-A 归因。

## 主要证据

- runtime_gate_v1/RESULT.json
- RUNTIME_EVIDENCE_GAPS_V1.md
- SAFE_PERFORMANCE_STACK_V1.md
- STATIC_RISK_MATRIX_V1.md
- CONFLICT_GRAPH_V1.md
- SOURCE_AUDIT_V1.md
