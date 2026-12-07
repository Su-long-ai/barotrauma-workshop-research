# Global compatibility static audit v1

Generated: 2026-12-07T17:08:30.826701+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 4 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 18 Workshop + 3 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=14, changed_files=22, candidate_ids=0, statuses={}
- agent/world-exploration-ecosystem-20261208: ahead=8, changed_files=11, candidate_ids=0, statuses={}
- fleet/super-submarines-2026-12-08: ahead=5, changed_files=15, candidate_ids=0, statuses={}
- hostile-ecology-2026-12-08: ahead=6, changed_files=6, candidate_ids=0, statuses={}
- integration/cloud-continuation-2026-12-08: ahead=6, changed_files=42, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=5, changed_files=10, candidate_ids=0, statuses={}
- performance/freeze-diagnostics-2026-12-08: ahead=114, changed_files=85, candidate_ids=0, statuses={}

## Open adversarial gates

- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 114, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "FULL", "detail": "new multi-profile composition needs fresh runtime evidence"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "COMBAT", "detail": "new multi-profile composition needs fresh runtime evidence"}
