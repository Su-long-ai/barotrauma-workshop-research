# Global compatibility static audit v1

Generated: 2026-12-07T17:27:44.498272+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 4 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 18 Workshop + 3 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 20 Workshop + 2 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS

## Promotion state

- **CORE**: READY; reasons=none
- **FULL**: BLOCKED; reasons=ROUND_START_NOT_PASSING,CONTENT_BLOCKER
- **COMBAT**: BLOCKED; reasons=ROUND_START_NOT_PASSING,CONTENT_BLOCKER
- **FLEET**: BLOCKED; reasons=ROUND_START_NOT_PASSING
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=56, changed_files=304, candidate_ids=14, statuses={"MAIN": 28, "OPTIONAL": 10, "HOLD": 9}
- agent/world-exploration-ecosystem-20261208: ahead=49, changed_files=65, candidate_ids=65, statuses={"MAIN": 28, "OPTIONAL": 39, "EXPERIMENTAL": 26, "HOLD": 39}
- fleet/super-submarines-2026-12-08: ahead=17, changed_files=52, candidate_ids=77, statuses={"HOLD": 264, "MAIN": 29, "OPTIONAL": 73}
- hostile-ecology-2026-12-08: ahead=44, changed_files=29, candidate_ids=27, statuses={"HOLD": 11, "MAIN": 7, "OPTIONAL": 15}
- integration/cloud-continuation-2026-12-08: ahead=35, changed_files=123, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=14, changed_files=23, candidate_ids=0, statuses={}
- performance/freeze-diagnostics-2026-12-08: ahead=137, changed_files=106, candidate_ids=11, statuses={"MAIN": 10, "HOLD": 7, "EXPERIMENTAL": 6, "OPTIONAL": 5}

## Open adversarial gates

- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 137, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "NO_ROUND_START_RUNTIME", "combination": "FULL"}
- {"kind": "NO_ROUND_START_RUNTIME", "combination": "COMBAT"}
- {"kind": "NO_ROUND_START_RUNTIME", "combination": "FLEET"}
- {"kind": "CONTENT_AUDIT_BLOCKER", "finding": "TRANSLATION_BINDING_UNREVALIDATED_DRIFT", "mods": ["3822006749"], "affected_combinations": ["COMBAT", "FULL"]}
