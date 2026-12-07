# Global compatibility static audit v1

Generated: 2026-12-07T17:12:43.458303+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 4 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 18 Workshop + 3 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=21, changed_files=25, candidate_ids=16, statuses={"HOLD": 5, "MAIN": 4, "OPTIONAL": 3, "EXPERIMENTAL": 1}
- agent/world-exploration-ecosystem-20261208: ahead=21, changed_files=27, candidate_ids=47, statuses={"EXPERIMENTAL": 7, "HOLD": 8, "MAIN": 9, "OPTIONAL": 8}
- fleet/super-submarines-2026-12-08: ahead=7, changed_files=17, candidate_ids=2067, statuses={"MAIN": 2, "EXPERIMENTAL": 1, "HOLD": 1}
- hostile-ecology-2026-12-08: ahead=12, changed_files=7, candidate_ids=26, statuses={"HOLD": 2, "MAIN": 2, "EXPERIMENTAL": 1, "OPTIONAL": 1}
- integration/cloud-continuation-2026-12-08: ahead=14, changed_files=90, candidate_ids=2128, statuses={"EXPERIMENTAL": 11, "MAIN": 19, "HOLD": 13, "OPTIONAL": 10}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=2128, statuses={"EXPERIMENTAL": 11, "MAIN": 19, "HOLD": 13, "OPTIONAL": 10}
- localization/closure-2026-12-08: ahead=7, changed_files=10, candidate_ids=0, statuses={}
- performance/freeze-diagnostics-2026-12-08: ahead=121, changed_files=85, candidate_ids=0, statuses={"MAIN": 3, "EXPERIMENTAL": 1, "HOLD": 1, "OPTIONAL": 1}

## Open adversarial gates

- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 121, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "FULL", "detail": "new multi-profile composition needs fresh runtime evidence"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "COMBAT", "detail": "new multi-profile composition needs fresh runtime evidence"}
