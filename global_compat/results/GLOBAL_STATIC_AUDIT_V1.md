# Global compatibility static audit v1

Generated: 2026-12-07T17:09:00.855406+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 4 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 18 Workshop + 3 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=15, changed_files=22, candidate_ids=19, statuses={"MAIN": 8, "OPTIONAL": 3, "EXPERIMENTAL": 1, "HOLD": 2}
- agent/world-exploration-ecosystem-20261208: ahead=8, changed_files=11, candidate_ids=22, statuses={"EXPERIMENTAL": 2, "HOLD": 2, "MAIN": 2, "OPTIONAL": 2}
- fleet/super-submarines-2026-12-08: ahead=6, changed_files=16, candidate_ids=2096, statuses={"HOLD": 2, "MAIN": 8, "OPTIONAL": 4, "EXPERIMENTAL": 2}
- hostile-ecology-2026-12-08: ahead=6, changed_files=6, candidate_ids=18, statuses={"HOLD": 3, "MAIN": 3, "OPTIONAL": 2, "EXPERIMENTAL": 1}
- integration/cloud-continuation-2026-12-08: ahead=8, changed_files=48, candidate_ids=2197, statuses={"EXPERIMENTAL": 9, "MAIN": 17, "HOLD": 11, "OPTIONAL": 13}
- localization/closure-2026-12-08: ahead=5, changed_files=10, candidate_ids=89, statuses={"EXPERIMENTAL": 2, "MAIN": 3, "OPTIONAL": 5, "HOLD": 2}
- performance/freeze-diagnostics-2026-12-08: ahead=114, changed_files=85, candidate_ids=44, statuses={"OPTIONAL": 7, "MAIN": 5, "EXPERIMENTAL": 1, "HOLD": 1}

## Open adversarial gates

- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "FULL", "detail": "new multi-profile composition needs fresh runtime evidence"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "COMBAT", "detail": "new multi-profile composition needs fresh runtime evidence"}
