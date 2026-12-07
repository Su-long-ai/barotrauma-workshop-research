# Global compatibility static audit v1

Generated: 2026-12-07T17:10:47.194864+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 4 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 18 Workshop + 3 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=19, changed_files=24, candidate_ids=26, statuses={"MAIN": 12, "OPTIONAL": 3, "EXPERIMENTAL": 1, "HOLD": 2}
- agent/world-exploration-ecosystem-20261208: ahead=11, changed_files=19, candidate_ids=51, statuses={"EXPERIMENTAL": 4, "HOLD": 4, "MAIN": 6, "OPTIONAL": 3}
- fleet/super-submarines-2026-12-08: ahead=6, changed_files=16, candidate_ids=2096, statuses={"HOLD": 2, "MAIN": 8, "OPTIONAL": 4, "EXPERIMENTAL": 2}
- hostile-ecology-2026-12-08: ahead=9, changed_files=6, candidate_ids=25, statuses={"HOLD": 3, "MAIN": 3, "OPTIONAL": 2, "EXPERIMENTAL": 1}
- integration/cloud-continuation-2026-12-08: ahead=12, changed_files=83, candidate_ids=2226, statuses={"EXPERIMENTAL": 15, "MAIN": 31, "HOLD": 17, "OPTIONAL": 20}
- localization/closure-2026-12-08: ahead=6, changed_files=10, candidate_ids=97, statuses={"OPTIONAL": 7, "EXPERIMENTAL": 2, "MAIN": 3, "HOLD": 2}
- performance/freeze-diagnostics-2026-12-08: ahead=115, changed_files=85, candidate_ids=44, statuses={"OPTIONAL": 7, "MAIN": 5, "EXPERIMENTAL": 1, "HOLD": 1}

## Open adversarial gates

- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "FULL", "detail": "new multi-profile composition needs fresh runtime evidence"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "COMBAT", "detail": "new multi-profile composition needs fresh runtime evidence"}
