# Global compatibility static audit v1

Generated: 2026-12-07T17:16:39.453379+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 4 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 18 Workshop + 3 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=30, changed_files=33, candidate_ids=26, statuses={"MAIN": 13, "OPTIONAL": 3, "EXPERIMENTAL": 1, "HOLD": 2}
- agent/world-exploration-ecosystem-20261208: ahead=30, changed_files=38, candidate_ids=61, statuses={"EXPERIMENTAL": 6, "HOLD": 7, "MAIN": 8, "OPTIONAL": 5}
- fleet/super-submarines-2026-12-08: ahead=9, changed_files=28, candidate_ids=2104, statuses={"HOLD": 2, "MAIN": 13, "OPTIONAL": 6, "EXPERIMENTAL": 3}
- hostile-ecology-2026-12-08: ahead=23, changed_files=14, candidate_ids=27, statuses={"HOLD": 3, "MAIN": 3, "OPTIONAL": 2, "EXPERIMENTAL": 1}
- integration/cloud-continuation-2026-12-08: ahead=16, changed_files=103, candidate_ids=2229, statuses={"EXPERIMENTAL": 17, "MAIN": 44, "HOLD": 19, "OPTIONAL": 23}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=2226, statuses={"EXPERIMENTAL": 16, "MAIN": 36, "HOLD": 18, "OPTIONAL": 21}
- localization/closure-2026-12-08: ahead=9, changed_files=11, candidate_ids=118, statuses={"OPTIONAL": 10, "EXPERIMENTAL": 3, "MAIN": 4, "HOLD": 2}
- performance/freeze-diagnostics-2026-12-08: ahead=124, changed_files=91, candidate_ids=85, statuses={"OPTIONAL": 9, "MAIN": 9, "HOLD": 2, "EXPERIMENTAL": 2}

## Open adversarial gates

- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "FULL", "detail": "new multi-profile composition needs fresh runtime evidence"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "COMBAT", "detail": "new multi-profile composition needs fresh runtime evidence"}
