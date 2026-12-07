# Global compatibility static audit v1

Generated: 2026-12-07T18:35:23.691726+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 4 local packages; sources=NEUTRAL
- **FULL**: PASS; 22 Workshop + 6 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 19 Workshop + 5 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 24 Workshop + 4 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS, HOSTILE_PIRATES=PASS, ADAPTIVE_EUROPA=PASS, NEW_WRECKS=PASS, MODSETTINGS_CN=PASS, DDA_BLOCKED=PASS, QOL_CONDITIONBARS=PASS, QOL_CREW_HEALTH=PASS, QOL_COMBINED=PASS, MIL_MAIN_GLOBAL=PASS, TIDEBREAKER_GLOBAL=PASS

## Promotion state

- **CORE**: READY; reasons=none
- **FULL**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE
- **COMBAT**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE
- **FLEET**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,KNOWN_ROUTE_BLOCKER,FLEET_VESSEL_ROUND_PROBES_MISSING_OR_STALE
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=149, changed_files=559, candidate_ids=24, statuses={"MAIN": 51, "OPTIONAL": 29, "HOLD": 23}
- agent/qol-ui-campaign-2026-12-08: ahead=9, changed_files=12, candidate_ids=7, statuses={"MAIN": 2, "OPTIONAL": 3, "HOLD": 2}
- agent/world-exploration-ecosystem-20261208: ahead=131, changed_files=172, candidate_ids=73, statuses={"EXPERIMENTAL": 42, "HOLD": 49, "MAIN": 59, "OPTIONAL": 42}
- fleet/super-submarines-2026-12-08: ahead=62, changed_files=89, candidate_ids=368, statuses={"HOLD": 1899, "OPTIONAL": 405, "MAIN": 223}
- hostile-ecology-2026-12-08: ahead=63, changed_files=43, candidate_ids=27, statuses={"HOLD": 11, "MAIN": 7, "OPTIONAL": 15}
- integration/cloud-continuation-2026-12-08: ahead=54, changed_files=142, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- integration/tidebreaker-cn-1.0.59: ahead=57, changed_files=146, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=23, changed_files=47, candidate_ids=0, statuses={}
- performance/freeze-diagnostics-2026-12-08: ahead=182, changed_files=135, candidate_ids=14, statuses={"MAIN": 10, "HOLD": 13, "EXPERIMENTAL": 6, "OPTIONAL": 4}

## Open adversarial gates

- {"kind": "FLEET_VISIBLE_ENGLISH_TEXT", "combination": "FLEET", "workshop_id": "3850064789", "submarine": "君王不朽号", "detail": "Adversarial .sub audit found 4 high-confidence player-visible TextDisplay.text literals despite route final_v4 PASS_CN_EVIDENCE: Welcome to / Command terminal / Remote weapon station / Turret control."}
- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 182, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FULL", "expected_profile_sha256": "8025933b3064fbfc69e7a36f1986f0c45ca8f472eb0f5390e8b63907d3192906", "evidence_profile_sha256": "21d459c374ec81067c6e7463fe11a1c163f033488f1b7b6b61bd4314be5cf40b"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "COMBAT", "expected_profile_sha256": "389be3be8324dd6aa08b4dd64f804d6bc1ccb80403410b9326ae83e64924dcb9", "evidence_profile_sha256": "af1e02a2f0ae8651d816e0e28fe0c85b947113a835b4d6d88ef61319205a905c"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "8f9917efc113e7cc34b59ca42372c9d99fb66b411a30c6748f0ecd4df3327b0e", "evidence_profile_sha256": "0cb98c61658f805ac6c7c679132f1f993afe8230ef16653bc4884a8369d7c6f3"}
