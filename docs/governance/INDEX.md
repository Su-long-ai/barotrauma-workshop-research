# 全仓库分支与工作流索引

由 Git 对象生成。实时结果看 [只读巡检](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/workflows/repo-inventory.yml)；这里是冻结的基线，不是在线状态。


## 当前治理入口

- [GLOBAL_MOD_REGISTRY.csv](GLOBAL_MOD_REGISTRY.csv)：跨路线唯一 Mod/支持包/依赖登记表。
- [SERVER_ACCEPTANCE_GATES.md](SERVER_ACCEPTANCE_GATES.md)：G0-G8 专服验收标准，G6 为进站/出站战役转换 Gate。
- `scripts/validate_global_mod_registry.py` + `.github/workflows/global-mod-registry-gate.yml`：机器阻止未满足必需 Gate 的 PROMOTE 状态。

下方分支/工作流数字是历史冻结盘点，与上述当前治理入口职责不同。

42 个分支；全仓各分支合并去重有 328 个工作流路径、349 种文件内容。只比文件树，不执行这些工作流。

| 权威分支 | SHA | 工作流数 |
|---|---|---:|
| main | [89a3364ddaa5](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/89a3364ddaa5e6d7b0e54a0f484dc332ff0eaf71) | 79 |
| integration | [32fc78c34989](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/32fc78c34989cc954d466e6d768906359362292f) | 35 |
| release | [a2d42ed5829c](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/a2d42ed5829cb18ee8a289efabf67c56cdfb560c) | 37 |

全文件目录覆盖 2948 个不同路径、3279 个路径与内容版本组合。CI 产物 catalog.csv 可按路径、用途、权威角色、分支筛选；文件内容不复制。

### 未能解析的工作流（保持原样，不属于通过）

- .github/workflows/hostile-high-difficulty-completion.yml：UNKNOWN: ScannerError:line 82；来源 hostile-ecology-2026-12-08

[逐工作流保留/候选映射](workflows.csv)覆盖三个权威分支的并集；其他研究分支的每个工作流版本、触发、权限、脚本、产物和引用见 CI 的 inventory.json。候选只供人工核验，不代表等价或允许删除。

| 分支 | 版本 | 文件 / 工作流 | 哪些权威分支已包含该提交 |
|---|---|---:|---|
| agent/military-industrial-2026-12-08 | [addbb71a3](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/addbb71a3c82150b2f48f403e19969eadfbe1fe2) | 1269 / 62 | 无（也可能已 squash / 选择性合入） |
| agent/qol-ui-campaign-2026-12-08 | [18241a61e](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/18241a61e915f0419a67a037fede86472af28029) | 632 / 20 | 无（也可能已 squash / 选择性合入） |
| agent/world-exploration-ecosystem-20261208 | [7136a0208](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/7136a0208dc21d4159eb3459a45bc21aa849b1a2) | 866 / 47 | 无（也可能已 squash / 选择性合入） |
| compat/global-adversarial-2026-12-08 | [cc35fc0db](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/cc35fc0db9988c75bdc33393d0d618082121a26d) | 741 / 15 | 无（也可能已 squash / 选择性合入） |
| compat/one-click-exact-audit-2026-12-08 | [791ee4014](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/791ee40144c185aa3043f5a1abad94daaafdc66f) | 893 / 36 | 无（也可能已 squash / 选择性合入） |
| fix/oneclick-dtvn-fleet8-2026-12-08 | [278fb5a95](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/278fb5a9526347e42015e9801d4045e157251e21) | 917 / 37 | 无（也可能已 squash / 选择性合入） |
| fix/workshop-crossroute-dependency-regex-2026-12-08 | [d6855f929](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/d6855f9290ad7643312390abec21559caa2691c6) | 819 / 35 | 无（也可能已 squash / 选择性合入） |
| fleet/super-submarines-2026-12-08 | [88f6c34c3](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/88f6c34c3bf7cfc4195dff2a88a731faf7d78487) | 838 / 34 | 无（也可能已 squash / 选择性合入） |
| governance/branch-reconciliation-2026-12-08 | [c06cba9ad](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/c06cba9ad51cc8c7e79fd7b96c5d8e56fa191c9d) | 166 / 79 | 无（也可能已 squash / 选择性合入） |
| governance/clarify-release-gate-scope-2026-12-08 | [4ccd35053](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/4ccd35053d180257dea68c517944778f74821339) | 167 / 79 | 无（也可能已 squash / 选择性合入） |
| governance/repo-clarity-2026-12-08 | [64cc327e4](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/64cc327e45ca1415928b86b92f0560174df6aaed) | 165 / 79 | 无（也可能已 squash / 选择性合入） |
| governance/repo-clarity-release-2026-12-08 | [14a94efab](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/14a94efab7730925cf85085a93ddf1b74b1fd737) | 897 / 37 | 无（也可能已 squash / 选择性合入） |
| governance/route-index-sync-2026-12-08 | [4b20d9ec9](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/4b20d9ec9a109a08a63e6d6e12fca715b9f44543) | 897 / 37 | 无（也可能已 squash / 选择性合入） |
| governance/route-state-summaries-2026-12-08 | [a32bed32d](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/a32bed32d875457fae658b2027394738725dec86) | 909 / 37 | 无（也可能已 squash / 选择性合入） |
| governance/route-state-template-2026-12-08 | [25cb217bc](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/25cb217bcdd05d3fe85c7dd43ca5d4bbfd4760e3) | 167 / 79 | 无（也可能已 squash / 选择性合入） |
| governance/sync-governance-ci-release-2026-12-08 | [cbcbe7076](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/cbcbe7076c70bf167f90c0cc84d224aaf8aa437d) | 910 / 37 | 无（也可能已 squash / 选择性合入） |
| governance/sync-governance-release-2026-12-08 | [f1681573f](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/f1681573f19eb7465131794b8b46f1f9f6ef974b) | 910 / 37 | 无（也可能已 squash / 选择性合入） |
| governance/sync-main-route-states-2026-12-08 | [9fbe88dea](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/9fbe88dead8400a43173bf03d38f6c6113c1edfa) | 166 / 79 | 无（也可能已 squash / 选择性合入） |
| governance/sync-route-index-release-2026-12-08 | [2ff619cce](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/2ff619cce21c382e061b031ac50ab4fbe9ecb5d3) | 910 / 37 | 无（也可能已 squash / 选择性合入） |
| governance/sync-route-template-release-2026-12-08 | [bb405fb60](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/bb405fb607eb5346a9123498c02b5279cbd0a4a4) | 911 / 37 | 无（也可能已 squash / 选择性合入） |
| governance/validate-route-links-2026-12-08 | [62e7723c1](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/62e7723c1a89694b9024c8ff328b7b8136a44372) | 166 / 79 | 无（也可能已 squash / 选择性合入） |
| hostile-ecology-2026-12-08 | [2c1c8b449](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/2c1c8b449a49a31ad2e35a3b08f4cc9ef9a0e6b9) | 662 / 45 | 无（也可能已 squash / 选择性合入） |
| integration/cloud-continuation-2026-12-08 | [32fc78c34](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/32fc78c34989cc954d466e6d768906359362292f) | 819 / 35 | integration |
| integration/fleet-cn-runtime-2026-12-08 | [9e39eb9e6](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/9e39eb9e6264377cd1bf9682ccc29f57d74a20c6) | 746 / 34 | 无（也可能已 squash / 选择性合入） |
| integration/fleet-final-complete-2026-12-08 | [6029d2845](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/6029d28454c41d3fb069bf3c2a8fdd62d7ce88e6) | 718 / 27 | 无（也可能已 squash / 选择性合入） |
| integration/hostile-runtime-rounds-2026-12-08 | [0ac0726f0](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/0ac0726f0fc64383a02ca0e3c340d3fe4380ce1d) | 727 / 32 | 无（也可能已 squash / 选择性合入） |
| integration/military-hardening-selective-2026-12-08 | [321dc8b59](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/321dc8b59a26f20ec387ea1a083671547b51284e) | 702 / 26 | 无（也可能已 squash / 选择性合入） |
| integration/performance-selective-2026-12-08 | [5fa8b0ac2](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/5fa8b0ac21fc16d4f0757de70d27cdbdb8875b73) | 618 / 10 | 无（也可能已 squash / 选择性合入） |
| integration/tidebreaker-cn-1.0.59 | [11adeb0b0](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/11adeb0b0d0b16c5d3ddf17c08b983f693b60c20) | 673 / 19 | 无（也可能已 squash / 选择性合入） |
| latest-unrestricted-cn-2026-12-07 | [22a6604ce](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/22a6604ce6b97f2c7fc4f041d540a08f8030d233) | 528 / 1 | integration, release |
| localization/adv-beacon-cn-runtime-2026-12-08 | [b84577724](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/b84577724c5a0136e818a3f915fdef355754c99c) | 648 / 3 | 无（也可能已 squash / 选择性合入） |
| localization/closure-2026-12-08 | [4e00fcec0](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/4e00fcec01fd5d9438beee6ba8949d6aecc3f3ac) | 648 / 2 | 无（也可能已 squash / 选择性合入） |
| localization/closure-hardening-2026-12-08 | [586fcc08c](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/586fcc08cab1f7df41af55b474e75b7056e5b173) | 619 / 2 | 无（也可能已 squash / 选择性合入） |
| localization/fleet-ui-support-2026-12-08 | [e244e50e9](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/e244e50e91b374fb389bf470c28efdeac9779c46) | 629 / 3 | 无（也可能已 squash / 选择性合入） |
| localization/nt-guide-cn-audit-2026-12-08 | [72c095a09](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/72c095a09b029f0b84bf844e0c5736e8c6086a5a) | 637 / 3 | 无（也可能已 squash / 选择性合入） |
| localization/reference-compose-2026-12-08 | [8404f5cd0](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/8404f5cd00230194bf1ca8ed46bd5397fd17f3b8) | 621 / 2 | 无（也可能已 squash / 选择性合入） |
| localization/subtext-world-2026-12-08 | [a82bb94e6](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/a82bb94e641718c559261d9a72fce6b3220bc760) | 626 / 3 | 无（也可能已 squash / 选择性合入） |
| localization/xcom-text-gap-2026-12-08 | [e5e8d888a](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/e5e8d888ac01f159844f7275377661b99e8d2e16) | 632 / 2 | 无（也可能已 squash / 选择性合入） |
| main | [89a3364dd](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/89a3364ddaa5e6d7b0e54a0f484dc332ff0eaf71) | 167 / 79 | main |
| performance/freeze-diagnostics-2026-12-08 | [953119f6f](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/953119f6f6b1564c1c8550c2dc9a798cdac4247a) | 360 / 91 | 无（也可能已 squash / 选择性合入） |
| release/one-click-2026-12-08 | [a2d42ed58](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/a2d42ed5829cb18ee8a289efabf67c56cdfb560c) | 918 / 37 | release |
| steam/collection-sync-2026-12-08 | [8c7796cbd](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/8c7796cbd989dd007c938fbe83a19ec18017b93d) | 887 / 36 | 无（也可能已 squash / 选择性合入） |
