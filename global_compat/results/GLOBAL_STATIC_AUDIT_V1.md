# Global compatibility static audit v1

Generated: 2026-12-08T03:58:15.761464+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 4 local packages; sources=NEUTRAL
- **FULL**: PASS; 22 Workshop + 6 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 19 Workshop + 5 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 23 Workshop + 5 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS, HOSTILE_PIRATES=PASS, ADAPTIVE_EUROPA=PASS, NEW_WRECKS=PASS, MODSETTINGS_CN=PASS, DDA_BLOCKED=PASS, QOL_CONDITIONBARS=PASS, QOL_CREW_HEALTH=PASS, QOL_COMBINED=PASS, MIL_MAIN_GLOBAL=PASS, TIDEBREAKER_GLOBAL=PASS, QOL_MORE_ORDERS=PASS, QOL_MORE_ORDERS_KUBEK=PASS, QOL_MEDICAL_ICONS=PASS, HOSTILE_PIRATES_PATCHED=PASS, HOSTILE_PIRATES_PATCHED_ADAPTIVE=PASS

## Promotion state

- **CORE**: READY; reasons=none
- **FULL**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE
- **COMBAT**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE
- **FLEET**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,FLEET_VESSEL_ROUND_PROBES_MISSING_OR_STALE
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=309, changed_files=671, candidate_ids=24, statuses={"OPTIONAL": 30, "MAIN": 43, "HOLD": 23}
- agent/qol-ui-campaign-2026-12-08: ahead=68, changed_files=78, candidate_ids=70, statuses={"MAIN": 13, "OPTIONAL": 44, "HOLD": 60, "EXPERIMENTAL": 1}
- agent/world-exploration-ecosystem-20261208: ahead=288, changed_files=284, candidate_ids=77, statuses={"EXPERIMENTAL": 83, "MAIN": 84, "OPTIONAL": 54, "HOLD": 56}
- fleet/super-submarines-2026-12-08: ahead=204, changed_files=262, candidate_ids=374, statuses={"HOLD": 1910, "OPTIONAL": 411, "MAIN": 246}
- hostile-ecology-2026-12-08: ahead=180, changed_files=92, candidate_ids=27, statuses={"HOLD": 9, "OPTIONAL": 18, "MAIN": 7}
- integration/cloud-continuation-2026-12-08: ahead=116, changed_files=268, candidate_ids=0, statuses={}
- integration/fleet-cn-runtime-2026-12-08: ahead=87, changed_files=219, candidate_ids=0, statuses={}
- integration/fleet-final-complete-2026-12-08: ahead=72, changed_files=191, candidate_ids=0, statuses={}
- integration/hostile-runtime-rounds-2026-12-08: ahead=69, changed_files=200, candidate_ids=0, statuses={}
- integration/military-hardening-selective-2026-12-08: ahead=73, changed_files=175, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- integration/tidebreaker-cn-1.0.59: ahead=57, changed_files=146, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=59, changed_files=97, candidate_ids=0, statuses={"MAIN": 1}
- localization/closure-hardening-2026-12-08: ahead=53, changed_files=93, candidate_ids=0, statuses={"MAIN": 1}
- localization/fleet-ui-support-2026-12-08: ahead=58, changed_files=103, candidate_ids=0, statuses={"MAIN": 1}
- localization/reference-compose-2026-12-08: ahead=56, changed_files=96, candidate_ids=0, statuses={"MAIN": 1}
- localization/subtext-world-2026-12-08: ahead=62, changed_files=101, candidate_ids=0, statuses={"MAIN": 1}
- performance/freeze-diagnostics-2026-12-08: ahead=298, changed_files=221, candidate_ids=14, statuses={"MAIN": 13, "HOLD": 13, "EXPERIMENTAL": 6, "OPTIONAL": 4}

## Open adversarial gates

- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 298, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FULL", "expected_profile_sha256": "f691cf1b2aa02878dd8bf4f4709f21ad51a1cfe53bb88ef12dbd4aeae2e268b9", "evidence_profile_sha256": "c96dea6f4cf380e9488405848eb36fb45c6449d21b7130ae256bf1a3a269dd54"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "FULL", "expected_profile_sha256": "f691cf1b2aa02878dd8bf4f4709f21ad51a1cfe53bb88ef12dbd4aeae2e268b9", "evidence_profile_sha256": "c96dea6f4cf380e9488405848eb36fb45c6449d21b7130ae256bf1a3a269dd54"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "COMBAT", "expected_profile_sha256": "c6de2fdfd7c095b09e5a5b59ea070c56ce2547ec2a2bec4fac056538fc5c28dd", "evidence_profile_sha256": "19efa3cb79c24e6c4b2c94fd7b6ed277207b2f46ea415ebdc85c1223dda8617b"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "COMBAT", "expected_profile_sha256": "c6de2fdfd7c095b09e5a5b59ea070c56ce2547ec2a2bec4fac056538fc5c28dd", "evidence_profile_sha256": "19efa3cb79c24e6c4b2c94fd7b6ed277207b2f46ea415ebdc85c1223dda8617b"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "60a2e40e74fb5d0a91058ba056682118d929b749f3b6fa1ccc3b85a13df21904", "evidence_profile_sha256": "f08c1c0b8a01e6fdbe6784533fcc93466b1790f7d36c2831e17dbcae2f77d3ef"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "60a2e40e74fb5d0a91058ba056682118d929b749f3b6fa1ccc3b85a13df21904", "evidence_profile_sha256": "f08c1c0b8a01e6fdbe6784533fcc93466b1790f7d36c2831e17dbcae2f77d3ef"}
