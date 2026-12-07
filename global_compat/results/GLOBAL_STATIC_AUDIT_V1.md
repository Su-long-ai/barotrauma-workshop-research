# Global compatibility static audit v1

Generated: 2026-12-07T17:46:59.872319+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 4 local packages; sources=NEUTRAL
- **FULL**: PASS; 22 Workshop + 6 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 19 Workshop + 5 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 20 Workshop + 4 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS, HOSTILE_PIRATES=PASS, ADAPTIVE_EUROPA=PASS, NEW_WRECKS=PASS, MODSETTINGS_CN=PASS, DDA_BLOCKED=PASS

## Promotion state

- **CORE**: READY; reasons=none
- **FULL**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **COMBAT**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **FLEET**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,KNOWN_ROUTE_BLOCKER,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=109, changed_files=507, candidate_ids=24, statuses={"MAIN": 51, "OPTIONAL": 28, "HOLD": 22}
- agent/world-exploration-ecosystem-20261208: ahead=98, changed_files=118, candidate_ids=71, statuses={"EXPERIMENTAL": 40, "HOLD": 49, "MAIN": 43, "OPTIONAL": 42}
- fleet/super-submarines-2026-12-08: ahead=37, changed_files=64, candidate_ids=234, statuses={"HOLD": 901, "MAIN": 97, "OPTIONAL": 195}
- hostile-ecology-2026-12-08: ahead=51, changed_files=40, candidate_ids=27, statuses={"HOLD": 11, "MAIN": 7, "OPTIONAL": 15}
- integration/cloud-continuation-2026-12-08: ahead=51, changed_files=141, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=19, changed_files=42, candidate_ids=0, statuses={}
- performance/freeze-diagnostics-2026-12-08: ahead=161, changed_files=119, candidate_ids=14, statuses={"MAIN": 10, "HOLD": 12, "EXPERIMENTAL": 6, "OPTIONAL": 4}

## Open adversarial gates

- {"kind": "FLEET_LOCALIZATION_REVIEW", "combination": "FLEET", "workshop_id": "2888671244", "detail": "Localization closure: SUB_TEXT_REVIEW; 53 visible English .sub strings, current 1.15.x-line metadata"}
- {"kind": "FLEET_LOCALIZATION_REVIEW", "combination": "FLEET", "workshop_id": "3839366454", "detail": "Fleet final_v3: REVIEW_VISIBLE_TEXT"}
- {"kind": "FLEET_LOCALIZATION_REVIEW", "combination": "FLEET", "workshop_id": "3055500324", "detail": "Localization closure: SUB_TEXT_REVIEW; 11 visible English .sub strings"}
- {"kind": "ROUTE_BRANCH_NOT_PUBLISHED", "route": "qol", "patterns": ["qol/*", "agent/qol-*"]}
- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 161, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FULL", "expected_profile_sha256": "8025933b3064fbfc69e7a36f1986f0c45ca8f472eb0f5390e8b63907d3192906", "evidence_profile_sha256": null}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "FULL", "expected_profile_sha256": "8025933b3064fbfc69e7a36f1986f0c45ca8f472eb0f5390e8b63907d3192906", "evidence_profile_sha256": "76b3d5d4726624af3df3637e21f6ce49f65eec6b6b9428e046403ce716a15ed4"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "COMBAT", "expected_profile_sha256": "389be3be8324dd6aa08b4dd64f804d6bc1ccb80403410b9326ae83e64924dcb9", "evidence_profile_sha256": null}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "COMBAT", "expected_profile_sha256": "389be3be8324dd6aa08b4dd64f804d6bc1ccb80403410b9326ae83e64924dcb9", "evidence_profile_sha256": "68dece420444e005802fe52f829332d16184c4dd5e69594b04f2e099dc1519ef"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "c6c92646c55cf0df10d91a12e3f07cc575b5c015ef7516201d5a57d8f0c39d2f", "evidence_profile_sha256": "51bb80513270be881b02801010cbe1869235132b38b408f4e80cffb97855a32a"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "c6c92646c55cf0df10d91a12e3f07cc575b5c015ef7516201d5a57d8f0c39d2f", "evidence_profile_sha256": "31c55522fdddad79fdf76863c4926fd1e06c5b9508eff1aaafef272086e94117"}
- {"kind": "NO_CONTENT_PROFILE_ORDER_AUDIT", "combination": "FULL"}
- {"kind": "NO_CONTENT_PROFILE_ORDER_AUDIT", "combination": "COMBAT"}
- {"kind": "NO_CONTENT_PROFILE_ORDER_AUDIT", "combination": "FLEET"}
