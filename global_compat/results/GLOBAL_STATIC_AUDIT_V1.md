# Global compatibility static audit v1

Generated: 2026-12-07T17:33:10.188249+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 4 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 18 Workshop + 3 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 20 Workshop + 2 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS

## Promotion state

- **CORE**: READY; reasons=none
- **FULL**: BLOCKED; reasons=ROUND_START_NOT_PASSING
- **COMBAT**: BLOCKED; reasons=ROUND_START_NOT_PASSING
- **FLEET**: BLOCKED; reasons=ROUND_START_NOT_PASSING
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=68, changed_files=400, candidate_ids=14, statuses={"MAIN": 35, "OPTIONAL": 20, "HOLD": 13}
- agent/world-exploration-ecosystem-20261208: ahead=68, changed_files=88, candidate_ids=66, statuses={"EXPERIMENTAL": 37, "HOLD": 40, "MAIN": 33, "OPTIONAL": 40}
- fleet/super-submarines-2026-12-08: ahead=21, changed_files=52, candidate_ids=77, statuses={"HOLD": 264, "MAIN": 29, "OPTIONAL": 73}
- hostile-ecology-2026-12-08: ahead=51, changed_files=40, candidate_ids=27, statuses={"HOLD": 11, "MAIN": 7, "OPTIONAL": 15}
- integration/cloud-continuation-2026-12-08: ahead=39, changed_files=132, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=15, changed_files=32, candidate_ids=0, statuses={}
- performance/freeze-diagnostics-2026-12-08: ahead=144, changed_files=114, candidate_ids=12, statuses={"MAIN": 10, "HOLD": 10, "EXPERIMENTAL": 6, "OPTIONAL": 4}

## Open adversarial gates

- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 144, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "NO_ROUND_START_RUNTIME", "combination": "FULL"}
- {"kind": "NO_ROUND_START_RUNTIME", "combination": "COMBAT"}
- {"kind": "NO_ROUND_START_RUNTIME", "combination": "FLEET"}
