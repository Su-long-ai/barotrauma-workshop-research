# Global compatibility static audit v1

Generated: 2026-12-07T17:24:07.088126+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 4 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 18 Workshop + 3 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=48, changed_files=283, candidate_ids=32, statuses={"MAIN": 38, "OPTIONAL": 25, "EXPERIMENTAL": 2, "HOLD": 23}
- agent/world-exploration-ecosystem-20261208: ahead=43, changed_files=60, candidate_ids=174, statuses={"EXPERIMENTAL": 7, "HOLD": 8, "MAIN": 9, "OPTIONAL": 6}
- fleet/super-submarines-2026-12-08: ahead=12, changed_files=33, candidate_ids=2110, statuses={"HOLD": 4, "MAIN": 18, "OPTIONAL": 8, "EXPERIMENTAL": 3}
- hostile-ecology-2026-12-08: ahead=33, changed_files=28, candidate_ids=27, statuses={"HOLD": 3, "MAIN": 3, "OPTIONAL": 2, "EXPERIMENTAL": 1}
- integration/cloud-continuation-2026-12-08: ahead=24, changed_files=109, candidate_ids=2293, statuses={"EXPERIMENTAL": 17, "MAIN": 44, "HOLD": 19, "OPTIONAL": 23}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=2226, statuses={"EXPERIMENTAL": 16, "MAIN": 36, "HOLD": 18, "OPTIONAL": 21}
- localization/closure-2026-12-08: ahead=13, changed_files=21, candidate_ids=130, statuses={"MAIN": 7, "OPTIONAL": 10, "EXPERIMENTAL": 4, "HOLD": 2}
- performance/freeze-diagnostics-2026-12-08: ahead=131, changed_files=105, candidate_ids=303, statuses={"OPTIONAL": 11, "EXPERIMENTAL": 5, "HOLD": 3, "MAIN": 14}

## Open adversarial gates

- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "FULL", "detail": "new multi-profile composition needs fresh runtime evidence"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "COMBAT", "detail": "new multi-profile composition needs fresh runtime evidence"}
