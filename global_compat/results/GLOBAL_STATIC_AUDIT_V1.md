# Global compatibility static audit v1

Generated: 2026-12-07T17:05:47.025973+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 4 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 18 Workshop + 3 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=3, changed_files=13, candidate_ids=2, statuses={"MAIN": 5, "HOLD": 1, "OPTIONAL": 1}
- agent/world-exploration-ecosystem-20261208: ahead=6, changed_files=9, candidate_ids=22, statuses={"EXPERIMENTAL": 2, "HOLD": 2, "MAIN": 2, "OPTIONAL": 2}
- fleet/super-submarines-2026-12-08: ahead=3, changed_files=3, candidate_ids=2, statuses={"MAIN": 3, "HOLD": 1, "OPTIONAL": 1}
- hostile-ecology-2026-12-08: ahead=0, changed_files=0, candidate_ids=0, statuses={}
- integration/cloud-continuation-2026-12-08: ahead=1, changed_files=1, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=4, changed_files=4, candidate_ids=0, statuses={"EXPERIMENTAL": 1, "MAIN": 2, "OPTIONAL": 3}
- performance/freeze-diagnostics-2026-12-08: ahead=106, changed_files=78, candidate_ids=43, statuses={"OPTIONAL": 6}

## Open adversarial gates

- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "FULL", "detail": "new multi-profile composition needs fresh runtime evidence"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "COMBAT", "detail": "new multi-profile composition needs fresh runtime evidence"}
