# Global compatibility static audit v1

Generated: 2026-12-08T04:24:22.913999+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 4 local packages; sources=NEUTRAL
- **FULL**: PASS; 22 Workshop + 6 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 19 Workshop + 5 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 22 Workshop + 4 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS, HOSTILE_PIRATES=PASS, ADAPTIVE_EUROPA=PASS, NEW_WRECKS=PASS, MODSETTINGS_CN=PASS, DDA_BLOCKED=PASS, QOL_CONDITIONBARS=PASS, QOL_CREW_HEALTH=PASS, QOL_COMBINED=PASS, MIL_MAIN_GLOBAL=PASS, TIDEBREAKER_GLOBAL=PASS, QOL_MORE_ORDERS=PASS, QOL_MORE_ORDERS_KUBEK=PASS, QOL_MEDICAL_ICONS=PASS, HOSTILE_PIRATES_PATCHED=PASS, HOSTILE_PIRATES_PATCHED_ADAPTIVE=PASS

## Promotion state

- **CORE**: READY; reasons=none
- **FULL**: READY; reasons=none
- **COMBAT**: READY; reasons=none
- **FLEET**: BLOCKED; reasons=FLEET_VESSEL_ROUND_PROBES_MISSING_OR_STALE,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=364, changed_files=699, candidate_ids=24, statuses={"OPTIONAL": 30, "MAIN": 42, "HOLD": 23}
- agent/qol-ui-campaign-2026-12-08: ahead=118, changed_files=92, candidate_ids=82, statuses={"MAIN": 14, "OPTIONAL": 56, "HOLD": 70, "EXPERIMENTAL": 1}
- agent/world-exploration-ecosystem-20261208: ahead=338, changed_files=331, candidate_ids=77, statuses={"EXPERIMENTAL": 85, "MAIN": 90, "OPTIONAL": 65, "HOLD": 56}
- fleet/super-submarines-2026-12-08: ahead=246, changed_files=276, candidate_ids=374, statuses={"HOLD": 1910, "OPTIONAL": 411, "MAIN": 246}
- hostile-ecology-2026-12-08: ahead=232, changed_files=107, candidate_ids=27, statuses={"HOLD": 10, "OPTIONAL": 25, "MAIN": 10}
- integration/cloud-continuation-2026-12-08: ahead=135, changed_files=273, candidate_ids=0, statuses={}
- integration/fleet-cn-runtime-2026-12-08: ahead=87, changed_files=219, candidate_ids=0, statuses={}
- integration/fleet-final-complete-2026-12-08: ahead=72, changed_files=191, candidate_ids=0, statuses={}
- integration/hostile-runtime-rounds-2026-12-08: ahead=69, changed_files=200, candidate_ids=0, statuses={}
- integration/military-hardening-selective-2026-12-08: ahead=73, changed_files=175, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- integration/tidebreaker-cn-1.0.59: ahead=57, changed_files=146, candidate_ids=0, statuses={}
- localization/adv-beacon-cn-runtime-2026-12-08: ahead=62, changed_files=109, candidate_ids=0, statuses={"MAIN": 1}
- localization/closure-2026-12-08: ahead=71, changed_files=118, candidate_ids=0, statuses={"MAIN": 1}
- localization/closure-hardening-2026-12-08: ahead=53, changed_files=93, candidate_ids=0, statuses={"MAIN": 1}
- localization/fleet-ui-support-2026-12-08: ahead=58, changed_files=103, candidate_ids=0, statuses={"MAIN": 1}
- localization/nt-guide-cn-audit-2026-12-08: ahead=67, changed_files=108, candidate_ids=0, statuses={"MAIN": 1}
- localization/reference-compose-2026-12-08: ahead=56, changed_files=96, candidate_ids=0, statuses={"MAIN": 1}
- localization/subtext-world-2026-12-08: ahead=62, changed_files=101, candidate_ids=0, statuses={"MAIN": 1}
- localization/xcom-text-gap-2026-12-08: ahead=65, changed_files=107, candidate_ids=0, statuses={"MAIN": 1}
- performance/freeze-diagnostics-2026-12-08: ahead=326, changed_files=265, candidate_ids=14, statuses={"MAIN": 13, "HOLD": 13, "EXPERIMENTAL": 6, "OPTIONAL": 4}

## Open adversarial gates

- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 326, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "STALE_CONTENT_PROFILE_ORDER_AUDIT", "combination": "FLEET", "expected_profile_sha256": "16906051cc6293fbbdea18c7961ccb05535757b4646baaad95c59fdb189e5e6c", "evidence_profile_sha256": "60a2e40e74fb5d0a91058ba056682118d929b749f3b6fa1ccc3b85a13df21904"}
