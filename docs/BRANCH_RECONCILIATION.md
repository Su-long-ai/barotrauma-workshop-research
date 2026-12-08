# 分支差异与历史工作流收敛清单

审计日期：2026-12-08。文件数和工作流数是当时的审计快照；后续新增治理文档和路线 STATE.md 会增加文件数，不应把它们当作实时计数。此报告是分支收敛前的只读盘点，不代表已经删除、迁移或停用任何工作流。

## 已完成的逐项盘点
[全仓索引](governance/INDEX.md)覆盖每个已取回分支；[逐工作流映射](governance/workflows.csv)对照 main、integration 和 release；[最近成功与失败](governance/HISTORY.md)区分未观察到、过期和实际运行。下面的“REVIEW”和数字是前一轮快照；现在以逐项 CSV 与原始 Git blob 为准。KEEP 表示保留，不是通过验证、必需运行或可以直接迁移。未签署等价证据的工作流一律不自动退役。[日常维护和实时产物](governance/README.md)说明怎样查找和保持更新。

## 分支快照

| 项目 | main | release/one-click-2026-12-08 |
|---|---:|---:|
| 文件数 | 165 | 903 |
| 工作流文件数 | 79 | 37 |
| 工作流同名交集 | 2 | 2 |

main 与 integration/cloud-continuation-2026-12-08 分叉：main 相对 integration 落后 535 个提交、领先 106 个提交。release 分支在审计时比 integration 多 2 个提交、没有落后提交。两个分支的文件树不是可直接整体合并的关系。

## 结论

1. main 仍保留大量早期单项审计工作流；它们可能包含唯一验证逻辑，不应因“数量多”直接删除。
2. release 分支以跨路线集成工作流为主；两边工作流命名体系差异很大。
3. 两边只有少量同名工作流，说明不能简单把一边当作另一边的完整替代。
4. 先逐项映射到当前 integration/release 工作流，再决定保留、合并、迁移或归档。

## main 独有工作流（77 个）

以下文件在 main 存在、在当前 release 分支不存在。全部暂定为 REVIEW，不自动视为废弃：

- .github/workflows/active_workshop_snapshot.yml
- .github/workflows/active_workshop_snapshot_windows.yml
- .github/workflows/all_cn_delta_validate.yml
- .github/workflows/audit_new_collection_items.yml
- .github/workflows/build_active_profile_index_v3.yml
- .github/workflows/build_active_profile_index_v4.yml
- .github/workflows/build_iqi_free_v4_profiles.yml
- .github/workflows/build_kubek_full_cn.yml
- .github/workflows/cloud_static_neutral.yml
- .github/workflows/collection_dependency_closure.yml
- .github/workflows/compare_ea_tsm_npcset.yml
- .github/workflows/compare_translation_candidates.yml
- .github/workflows/csharp_isolation_v1.yml
- .github/workflows/csharp_pollution_v1.yml
- .github/workflows/csharp_source_audit.yml
- .github/workflows/dedicated_server_probe.yml
- .github/workflows/ea_recipe_audit.yml
- .github/workflows/early_csharp_source_audit.yml
- .github/workflows/extra_cn_audit.yml
- .github/workflows/find_col_ek_cn.yml
- .github/workflows/focused_dependency_audit.yml
- .github/workflows/home_harbor_details.yml
- .github/workflows/home_harbor_server_probe.yml
- .github/workflows/kubek_cn_audit.yml
- .github/workflows/kubek_current_overlay.yml
- .github/workflows/kubek_filelists.yml
- .github/workflows/kubek_hardcoded_ui.yml
- .github/workflows/kubek_linux_path_probe.yml
- .github/workflows/kubek_lua_mechanisms.yml
- .github/workflows/kubek_patch_structures.yml
- .github/workflows/kubek_translation_code_v2.yml
- .github/workflows/kubek_translation_context.yml
- .github/workflows/kubek_ui_context.yml
- .github/workflows/kubek_windows_server_probe.yml
- .github/workflows/language_file_audit.yml
- .github/workflows/luacs_compiler_context.yml
- .github/workflows/optional_cn_coverage.yml
- .github/workflows/optional_profile_file_audit.yml
- .github/workflows/profile_collision_audit.yml
- .github/workflows/profile_validation_v3.yml
- .github/workflows/profile_validation_v4.yml
- .github/workflows/reanalyze_optional_runtime.yml
- .github/workflows/rebound_guard_audit.yml
- .github/workflows/release_gate_v1.yml
- .github/workflows/server_content_smoke.yml
- .github/workflows/server_round_probe.yml
- .github/workflows/server_runtime_optional_matrix.yml
- .github/workflows/server_runtime_v3_code.yml
- .github/workflows/server_runtime_v3_content.yml
- .github/workflows/split_kubek_missing.yml
- .github/workflows/translation_context.yml
- .github/workflows/unrestricted_avp_lookup.yml
- .github/workflows/unrestricted_category.yml
- .github/workflows/unrestricted_cn_ai_lookup.yml
- .github/workflows/unrestricted_collection_manifest.yml
- .github/workflows/unrestricted_collection_validate.yml
- .github/workflows/unrestricted_decisions.yml
- .github/workflows/unrestricted_enrich.yml
- .github/workflows/unrestricted_localization.yml
- .github/workflows/unrestricted_page_audit.yml
- .github/workflows/unrestricted_triage.yml
- .github/workflows/validate_col_cn_delta.yml
- .github/workflows/validate_kubek_cn_delta.yml
- .github/workflows/validate_kubek_local_generator.yml
- .github/workflows/validate_local_cn_deltas.yml
- .github/workflows/validate_optional_cn_deltas.yml
- .github/workflows/validate_selective_workshop_sync.yml
- .github/workflows/validate_smoke_evidence_windows.yml
- .github/workflows/validate_v3_modlist.yml
- .github/workflows/validate_windows_audit.yml
- .github/workflows/validate_windows_installer.yml
- .github/workflows/validate_windows_preflight.yml
- .github/workflows/windows_runtime_evidence_v2.yml
- .github/workflows/windows_runtime_matrix_v1.yml
- .github/workflows/windows_runtime_targeted_v1.yml
- .github/workflows/windows_runtime_v4.yml
- .github/workflows/workshop_cloud_probe.yml

## release 独有工作流（35 个）

以下文件在当前 release 分支存在、在 main 不存在。它们承载当前路线集成、发布同步和新一代组合门禁：

- .github/workflows/fleet_main_runtime.yml
- .github/workflows/fleet_submarine_entity_audit.yml
- .github/workflows/global_compat_static.yml
- .github/workflows/hostile-current-server-api-audit.yml
- .github/workflows/hostile-ecology-v1.yml
- .github/workflows/hostile-focused-source-audit.yml
- .github/workflows/hostile-hook-semantics.yml
- .github/workflows/hostile-runtime-wave1.yml
- .github/workflows/hostile-runtime-wave2.yml
- .github/workflows/integration_candidate_runtime.yml
- .github/workflows/integration_composed_windows_runtime.yml
- .github/workflows/integration_crossroute_content.yml
- .github/workflows/integration_dtvn_builder_smoke.yml
- .github/workflows/integration_fleet_vessels.yml
- .github/workflows/integration_global_gate.yml
- .github/workflows/integration_hostile_windows_runtime.yml
- .github/workflows/integration_military_localization.yml
- .github/workflows/integration_military_visible_text.yml
- .github/workflows/integration_qol_static.yml
- .github/workflows/integration_world_windows_runtime.yml
- .github/workflows/kubek_current_cn_revalidate.yml
- .github/workflows/localization_closure.yml
- .github/workflows/military_crossroute_hardening_v1.yml
- .github/workflows/military_ecosystem_hardening_v1.yml
- .github/workflows/military_industrial_dda_audit.yml
- .github/workflows/performance_source_audit_v1.yml
- .github/workflows/qol_primary_deep_audit.yml
- .github/workflows/qol_route_static.yml
- .github/workflows/qol_wave2_deep.yml
- .github/workflows/qol_wave2_static.yml
- .github/workflows/qol_wave2_xml_semantics.yml
- .github/workflows/steam-private-collection-sync.yml
- .github/workflows/tidebreaker_cn_migration_queue.yml
- .github/workflows/world_ecology_static_v1.yml
- .github/workflows/world_ecology_static_v2.yml

## 收敛判定规则

每个 main 独有工作流必须标记以下一种状态：

- KEEP：仍有独立触发场景或唯一检查逻辑，继续保留。
- MERGE：功能与当前集成工作流重复，先把唯一检查逻辑迁移并验证，再合并。
- REPLACE：已有新工作流覆盖同一门禁，且结果、触发条件、失败行为均已对照通过。
- ARCHIVE：仅历史复现或旧版本专用；先记录最后成功运行和替代入口，再归档。
- UNKNOWN：用途、依赖或历史运行结果不清楚，保持原样，禁止删除。

## 每个工作流必须核对

- 触发器：push / pull_request / schedule / workflow_dispatch；
- 触发路径和分支范围；
- 输入参数、Secrets、权限和环境；
- 下载/构建的游戏版本与 Workshop 包版本；
- 输出证据路径、artifact 名称和保留期；
- 是否修改 profile、配置、Workshop 或用户状态；
- 最近一次成功运行、最近一次失败及失败原因；
- 当前 release/integration 是否有等价门禁；
- 迁移后是否保留相同或更强的验收条件。

## 下一阶段执行顺序

1. 先盘点所有 main 独有工作流的触发器、最近运行和输出文件。
2. 按候选池/中文/配置构建/C# 编译/服务器/客户端/性能分组。
3. 与 release 分支工作流逐项建立一对一或一对多映射。
4. 对已确认替代的旧工作流先关闭触发或迁移，不立即删除历史文件。
5. 在一个完整周期内验证新工作流产物齐全后，再将旧 workflow 文件移动到 archive/workflows/。
6. 所有迁移通过 PR，保持可回滚；不 force-push、不清理未映射分支。

## 自动化边界

当前 Repository Governance 只检查 STATUS.json、Steam Private 不变量和入口文件。它不替代路线静态/运行时测试，也不自动清理工作流或分支。
