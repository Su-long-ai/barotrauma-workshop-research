# Global compatibility static audit v1

Generated: 2026-12-07T17:36:29.351658+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 2 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 4 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 18 Workshop + 3 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 20 Workshop + 2 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS

## Promotion state

- **CORE**: READY; reasons=none
- **FULL**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **COMBAT**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **FLEET**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=80, changed_files=409, candidate_ids=14, statuses={"MAIN": 37, "OPTIONAL": 19, "HOLD": 15}
- agent/world-exploration-ecosystem-20261208: ahead=73, changed_files=92, candidate_ids=66, statuses={"EXPERIMENTAL": 38, "HOLD": 41, "MAIN": 37, "OPTIONAL": 40}
- fleet/super-submarines-2026-12-08: ahead=23, changed_files=54, candidate_ids=77, statuses={"HOLD": 264, "MAIN": 29, "OPTIONAL": 73}
- hostile-ecology-2026-12-08: ahead=51, changed_files=40, candidate_ids=27, statuses={"HOLD": 11, "MAIN": 7, "OPTIONAL": 15}
- integration/cloud-continuation-2026-12-08: ahead=42, changed_files=134, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=16, changed_files=32, candidate_ids=0, statuses={}
- performance/freeze-diagnostics-2026-12-08: ahead=151, changed_files=116, candidate_ids=14, statuses={"MAIN": 10, "HOLD": 12, "EXPERIMENTAL": 6, "OPTIONAL": 4}

## Open adversarial gates

- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 151, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FULL", "expected_profile_sha256": "76b3d5d4726624af3df3637e21f6ce49f65eec6b6b9428e046403ce716a15ed4", "evidence_profile_sha256": null}
- {"kind": "NO_ROUND_START_RUNTIME", "combination": "FULL"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "COMBAT", "expected_profile_sha256": "68dece420444e005802fe52f829332d16184c4dd5e69594b04f2e099dc1519ef", "evidence_profile_sha256": null}
- {"kind": "NO_ROUND_START_RUNTIME", "combination": "COMBAT"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "31c55522fdddad79fdf76863c4926fd1e06c5b9508eff1aaafef272086e94117", "evidence_profile_sha256": null}
- {"kind": "NO_ROUND_START_RUNTIME", "combination": "FLEET"}
- {"kind": "NO_CONTENT_PROFILE_ORDER_AUDIT", "combination": "FULL"}
- {"kind": "NO_CONTENT_PROFILE_ORDER_AUDIT", "combination": "COMBAT"}
- {"kind": "NO_CONTENT_PROFILE_ORDER_AUDIT", "combination": "FLEET"}
