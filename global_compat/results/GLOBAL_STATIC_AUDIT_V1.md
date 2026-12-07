# Global compatibility static audit v1

Generated: 2026-12-07T18:14:57.491811+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 4 local packages; sources=NEUTRAL
- **FULL**: PASS; 22 Workshop + 6 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 19 Workshop + 5 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 24 Workshop + 4 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS, HOSTILE_PIRATES=PASS, ADAPTIVE_EUROPA=PASS, NEW_WRECKS=PASS, MODSETTINGS_CN=PASS, DDA_BLOCKED=PASS

## Promotion state

- **CORE**: READY; reasons=none
- **FULL**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE
- **COMBAT**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE
- **FLEET**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,KNOWN_ROUTE_BLOCKER,FLEET_VESSEL_ROUND_PROBES_MISSING_OR_STALE
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=148, changed_files=559, candidate_ids=24, statuses={"MAIN": 51, "OPTIONAL": 29, "HOLD": 23}
- agent/world-exploration-ecosystem-20261208: ahead=127, changed_files=165, candidate_ids=73, statuses={"EXPERIMENTAL": 42, "HOLD": 49, "MAIN": 55, "OPTIONAL": 42}
- fleet/super-submarines-2026-12-08: ahead=54, changed_files=74, candidate_ids=368, statuses={"HOLD": 1898, "OPTIONAL": 405, "MAIN": 223}
- hostile-ecology-2026-12-08: ahead=51, changed_files=40, candidate_ids=27, statuses={"HOLD": 11, "MAIN": 7, "OPTIONAL": 15}
- integration/cloud-continuation-2026-12-08: ahead=54, changed_files=142, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- integration/tidebreaker-cn-1.0.59: ahead=57, changed_files=146, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=21, changed_files=46, candidate_ids=0, statuses={}
- performance/freeze-diagnostics-2026-12-08: ahead=180, changed_files=135, candidate_ids=14, statuses={"MAIN": 10, "HOLD": 13, "EXPERIMENTAL": 6, "OPTIONAL": 4}

## Open adversarial gates

- {"kind": "FLEET_VISIBLE_ENGLISH_TEXT", "combination": "FLEET", "workshop_id": "3850064789", "submarine": "君王不朽号", "detail": "Adversarial .sub audit found 4 high-confidence player-visible TextDisplay.text literals despite route final_v4 PASS_CN_EVIDENCE: Welcome to / Command terminal / Remote weapon station / Turret control."}
- {"kind": "ROUTE_BRANCH_NOT_PUBLISHED", "route": "qol", "patterns": ["qol/*", "agent/qol-*"]}
- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 180, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FULL", "expected_profile_sha256": "8025933b3064fbfc69e7a36f1986f0c45ca8f472eb0f5390e8b63907d3192906", "evidence_profile_sha256": null}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "FULL", "expected_profile_sha256": "8025933b3064fbfc69e7a36f1986f0c45ca8f472eb0f5390e8b63907d3192906", "evidence_profile_sha256": "76b3d5d4726624af3df3637e21f6ce49f65eec6b6b9428e046403ce716a15ed4"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "COMBAT", "expected_profile_sha256": "389be3be8324dd6aa08b4dd64f804d6bc1ccb80403410b9326ae83e64924dcb9", "evidence_profile_sha256": null}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "8f9917efc113e7cc34b59ca42372c9d99fb66b411a30c6748f0ecd4df3327b0e", "evidence_profile_sha256": "51bb80513270be881b02801010cbe1869235132b38b408f4e80cffb97855a32a"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "8f9917efc113e7cc34b59ca42372c9d99fb66b411a30c6748f0ecd4df3327b0e", "evidence_profile_sha256": "31c55522fdddad79fdf76863c4926fd1e06c5b9508eff1aaafef272086e94117"}
