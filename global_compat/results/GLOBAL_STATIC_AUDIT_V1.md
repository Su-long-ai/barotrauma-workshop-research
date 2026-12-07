# Global compatibility static audit v1

Generated: 2026-12-07T17:15:19.421733+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 4 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 18 Workshop + 3 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=27, changed_files=31, candidate_ids=14, statuses={"MAIN": 3, "OPTIONAL": 8, "HOLD": 5}
- agent/world-exploration-ecosystem-20261208: ahead=30, changed_files=38, candidate_ids=46, statuses={"MAIN": 23, "OPTIONAL": 29, "EXPERIMENTAL": 21, "HOLD": 16}
- fleet/super-submarines-2026-12-08: ahead=9, changed_files=28, candidate_ids=0, statuses={"MAIN": 2}
- hostile-ecology-2026-12-08: ahead=18, changed_files=11, candidate_ids=0, statuses={"HOLD": 3}
- integration/cloud-continuation-2026-12-08: ahead=15, changed_files=90, candidate_ids=48, statuses={"EXPERIMENTAL": 22, "MAIN": 25, "HOLD": 17, "OPTIONAL": 27}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=48, statuses={"EXPERIMENTAL": 22, "MAIN": 25, "HOLD": 17, "OPTIONAL": 27}
- localization/closure-2026-12-08: ahead=9, changed_files=11, candidate_ids=0, statuses={}
- performance/freeze-diagnostics-2026-12-08: ahead=123, changed_files=90, candidate_ids=0, statuses={"MAIN": 5, "OPTIONAL": 1, "HOLD": 1, "EXPERIMENTAL": 1}

## Open adversarial gates

- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 123, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "FULL", "detail": "new multi-profile composition needs fresh runtime evidence"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "COMBAT", "detail": "new multi-profile composition needs fresh runtime evidence"}
