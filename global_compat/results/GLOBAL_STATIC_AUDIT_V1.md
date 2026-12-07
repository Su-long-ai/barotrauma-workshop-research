# Global compatibility static audit v1

Generated: 2026-12-07T17:21:33.966313+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 4 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 18 Workshop + 3 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 20 Workshop + 2 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=39, changed_files=175, candidate_ids=14, statuses={"MAIN": 15, "OPTIONAL": 8, "HOLD": 5}
- agent/world-exploration-ecosystem-20261208: ahead=42, changed_files=54, candidate_ids=46, statuses={"MAIN": 26, "OPTIONAL": 33, "EXPERIMENTAL": 23, "HOLD": 18}
- fleet/super-submarines-2026-12-08: ahead=12, changed_files=33, candidate_ids=31, statuses={"HOLD": 47, "MAIN": 14, "OPTIONAL": 15}
- hostile-ecology-2026-12-08: ahead=31, changed_files=19, candidate_ids=27, statuses={"HOLD": 9, "MAIN": 5, "OPTIONAL": 16}
- integration/cloud-continuation-2026-12-08: ahead=19, changed_files=104, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=11, changed_files=20, candidate_ids=0, statuses={}
- performance/freeze-diagnostics-2026-12-08: ahead=129, changed_files=95, candidate_ids=11, statuses={"MAIN": 9, "HOLD": 5, "EXPERIMENTAL": 5, "OPTIONAL": 4}

## Open adversarial gates

- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 129, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "FULL", "detail": "new multi-profile composition needs fresh runtime evidence"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "COMBAT", "detail": "new multi-profile composition needs fresh runtime evidence"}
