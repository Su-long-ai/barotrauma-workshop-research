# Global compatibility static audit v1

Generated: 2026-12-07T19:08:23.324389+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 4 local packages; sources=NEUTRAL
- **FULL**: PASS; 22 Workshop + 6 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 19 Workshop + 5 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 23 Workshop + 5 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS, HOSTILE_PIRATES=PASS, ADAPTIVE_EUROPA=PASS, NEW_WRECKS=PASS, MODSETTINGS_CN=PASS, DDA_BLOCKED=PASS, QOL_CONDITIONBARS=PASS, QOL_CREW_HEALTH=PASS, QOL_COMBINED=PASS, MIL_MAIN_GLOBAL=PASS, TIDEBREAKER_GLOBAL=PASS

## Promotion state

- **CORE**: READY; reasons=none
- **FULL**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **COMBAT**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **FLEET**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,FLEET_VESSEL_ROUND_PROBES_MISSING_OR_STALE,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=204, changed_files=603, candidate_ids=24, statuses={"MAIN": 47, "OPTIONAL": 29, "HOLD": 23}
- agent/qol-ui-campaign-2026-12-08: ahead=23, changed_files=32, candidate_ids=20, statuses={"MAIN": 5, "OPTIONAL": 13, "HOLD": 11}
- agent/world-exploration-ecosystem-20261208: ahead=194, changed_files=213, candidate_ids=77, statuses={"EXPERIMENTAL": 70, "MAIN": 74, "OPTIONAL": 45, "HOLD": 49}
- fleet/super-submarines-2026-12-08: ahead=98, changed_files=106, candidate_ids=368, statuses={"HOLD": 1899, "OPTIONAL": 405, "MAIN": 223}
- hostile-ecology-2026-12-08: ahead=114, changed_files=75, candidate_ids=27, statuses={"HOLD": 8, "MAIN": 7, "OPTIONAL": 17}
- integration/cloud-continuation-2026-12-08: ahead=80, changed_files=219, candidate_ids=0, statuses={}
- integration/fleet-cn-runtime-2026-12-08: ahead=87, changed_files=219, candidate_ids=0, statuses={}
- integration/fleet-final-complete-2026-12-08: ahead=72, changed_files=191, candidate_ids=0, statuses={}
- integration/hostile-runtime-rounds-2026-12-08: ahead=69, changed_files=200, candidate_ids=0, statuses={}
- integration/military-hardening-selective-2026-12-08: ahead=73, changed_files=175, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- integration/tidebreaker-cn-1.0.59: ahead=57, changed_files=146, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=48, changed_files=86, candidate_ids=0, statuses={"MAIN": 1}
- performance/freeze-diagnostics-2026-12-08: ahead=224, changed_files=154, candidate_ids=14, statuses={"MAIN": 12, "HOLD": 13, "EXPERIMENTAL": 6, "OPTIONAL": 4}

## Open adversarial gates

- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 224, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "NO_WINDOWS_RUNTIME", "combination": "FULL"}
- {"kind": "NO_ROUND_START_RUNTIME", "combination": "FULL"}
- {"kind": "NO_WINDOWS_RUNTIME", "combination": "COMBAT"}
- {"kind": "NO_ROUND_START_RUNTIME", "combination": "COMBAT"}
- {"kind": "NO_WINDOWS_RUNTIME", "combination": "FLEET"}
- {"kind": "NO_ROUND_START_RUNTIME", "combination": "FLEET"}
- {"kind": "NO_CONTENT_PROFILE_ORDER_AUDIT", "combination": "FULL"}
- {"kind": "NO_CONTENT_PROFILE_ORDER_AUDIT", "combination": "COMBAT"}
- {"kind": "NO_CONTENT_PROFILE_ORDER_AUDIT", "combination": "FLEET"}
