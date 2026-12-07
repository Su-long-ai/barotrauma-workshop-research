# Global compatibility static audit v1

Generated: 2026-12-07T17:12:47.525899+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 4 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 18 Workshop + 3 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=21, changed_files=25, candidate_ids=26, statuses={"MAIN": 13, "OPTIONAL": 3, "EXPERIMENTAL": 1, "HOLD": 2}
- agent/world-exploration-ecosystem-20261208: ahead=21, changed_files=27, candidate_ids=61, statuses={"EXPERIMENTAL": 5, "HOLD": 5, "MAIN": 8, "OPTIONAL": 6}
- fleet/super-submarines-2026-12-08: ahead=7, changed_files=17, candidate_ids=2097, statuses={"HOLD": 2, "MAIN": 9, "OPTIONAL": 4, "EXPERIMENTAL": 2}
- hostile-ecology-2026-12-08: ahead=12, changed_files=7, candidate_ids=26, statuses={"HOLD": 3, "MAIN": 3, "OPTIONAL": 2, "EXPERIMENTAL": 1}
- integration/cloud-continuation-2026-12-08: ahead=14, changed_files=90, candidate_ids=2226, statuses={"EXPERIMENTAL": 16, "MAIN": 36, "HOLD": 18, "OPTIONAL": 21}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=2226, statuses={"EXPERIMENTAL": 16, "MAIN": 36, "HOLD": 18, "OPTIONAL": 21}
- localization/closure-2026-12-08: ahead=7, changed_files=10, candidate_ids=98, statuses={"OPTIONAL": 9, "EXPERIMENTAL": 2, "MAIN": 3, "HOLD": 2}
- performance/freeze-diagnostics-2026-12-08: ahead=121, changed_files=85, candidate_ids=44, statuses={"OPTIONAL": 7, "MAIN": 5, "EXPERIMENTAL": 1, "HOLD": 1}

## Open adversarial gates

- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "FULL", "detail": "new multi-profile composition needs fresh runtime evidence"}
- {"kind": "NO_COMPOSED_RUNTIME_YET", "combination": "COMBAT", "detail": "new multi-profile composition needs fresh runtime evidence"}
