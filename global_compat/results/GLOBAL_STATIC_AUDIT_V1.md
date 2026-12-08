# Global compatibility static audit v1

Generated: 2026-12-08T10:39:04.541311+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 4 local packages; sources=NEUTRAL
- **FULL**: PASS; 22 Workshop + 6 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 19 Workshop + 5 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 22 Workshop + 5 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS, HOSTILE_PIRATES=PASS, ADAPTIVE_EUROPA=PASS, NEW_WRECKS=PASS, MODSETTINGS_CN=PASS, DDA_BLOCKED=PASS, QOL_CONDITIONBARS=PASS, QOL_CREW_HEALTH=PASS, QOL_COMBINED=PASS, MIL_MAIN_GLOBAL=PASS, TIDEBREAKER_GLOBAL=PASS, QOL_MORE_ORDERS=PASS, QOL_MORE_ORDERS_KUBEK=PASS, QOL_MEDICAL_ICONS=PASS, HOSTILE_PIRATES_PATCHED=PASS, HOSTILE_PIRATES_PATCHED_ADAPTIVE=PASS

## Promotion state

- **CORE**: READY; reasons=none
- **FULL**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE
- **COMBAT**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE
- **FLEET**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=440, changed_files=741, candidate_ids=24, statuses={"OPTIONAL": 32, "MAIN": 39, "HOLD": 23}
- agent/qol-ui-campaign-2026-12-08: ahead=163, changed_files=104, candidate_ids=82, statuses={"OPTIONAL": 58, "MAIN": 14, "HOLD": 70, "EXPERIMENTAL": 1}
- agent/world-exploration-ecosystem-20261208: ahead=389, changed_files=339, candidate_ids=76, statuses={"EXPERIMENTAL": 86, "MAIN": 92, "OPTIONAL": 65, "HOLD": 56}
- compat/one-click-exact-audit-2026-12-08: ahead=168, changed_files=367, candidate_ids=128, statuses={"MAIN": 79, "OPTIONAL": 80, "EXPERIMENTAL": 26, "HOLD": 64}
- fix/workshop-crossroute-dependency-regex-2026-12-08: ahead=166, changed_files=292, candidate_ids=128, statuses={"MAIN": 77, "OPTIONAL": 78, "EXPERIMENTAL": 26, "HOLD": 64}
- fleet/super-submarines-2026-12-08: ahead=290, changed_files=310, candidate_ids=376, statuses={"MAIN": 249, "HOLD": 1910, "OPTIONAL": 414}
- governance/repo-clarity-2026-12-08: ahead=123, changed_files=90, candidate_ids=0, statuses={"MAIN": 9, "EXPERIMENTAL": 3, "OPTIONAL": 2}
- governance/repo-clarity-release-2026-12-08: ahead=179, changed_files=373, candidate_ids=128, statuses={"MAIN": 88, "EXPERIMENTAL": 29, "OPTIONAL": 81, "HOLD": 64}
- governance/route-index-sync-2026-12-08: ahead=171, changed_files=373, candidate_ids=128, statuses={"MAIN": 88, "EXPERIMENTAL": 29, "OPTIONAL": 81, "HOLD": 64}
- hostile-ecology-2026-12-08: ahead=311, changed_files=134, candidate_ids=27, statuses={"HOLD": 10, "OPTIONAL": 25, "MAIN": 11}
- integration/cloud-continuation-2026-12-08: ahead=166, changed_files=292, candidate_ids=0, statuses={}
- integration/fleet-cn-runtime-2026-12-08: ahead=87, changed_files=219, candidate_ids=0, statuses={}
- integration/fleet-final-complete-2026-12-08: ahead=72, changed_files=191, candidate_ids=0, statuses={}
- integration/hostile-runtime-rounds-2026-12-08: ahead=69, changed_files=200, candidate_ids=0, statuses={}
- integration/military-hardening-selective-2026-12-08: ahead=73, changed_files=175, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- integration/tidebreaker-cn-1.0.59: ahead=57, changed_files=146, candidate_ids=0, statuses={}
- localization/adv-beacon-cn-runtime-2026-12-08: ahead=72, changed_files=123, candidate_ids=0, statuses={"MAIN": 1}
- localization/closure-2026-12-08: ahead=76, changed_files=123, candidate_ids=0, statuses={"MAIN": 1}
- localization/closure-hardening-2026-12-08: ahead=53, changed_files=93, candidate_ids=0, statuses={"MAIN": 1}
- localization/fleet-ui-support-2026-12-08: ahead=58, changed_files=103, candidate_ids=0, statuses={"MAIN": 1}
- localization/nt-guide-cn-audit-2026-12-08: ahead=72, changed_files=112, candidate_ids=0, statuses={"MAIN": 1}
- localization/reference-compose-2026-12-08: ahead=56, changed_files=96, candidate_ids=0, statuses={"MAIN": 1}
- localization/subtext-world-2026-12-08: ahead=62, changed_files=101, candidate_ids=0, statuses={"MAIN": 1}
- localization/xcom-text-gap-2026-12-08: ahead=65, changed_files=107, candidate_ids=0, statuses={"MAIN": 1}
- performance/freeze-diagnostics-2026-12-08: ahead=367, changed_files=283, candidate_ids=14, statuses={"MAIN": 15, "HOLD": 13, "EXPERIMENTAL": 6, "OPTIONAL": 5}
- release/one-click-2026-12-08: ahead=170, changed_files=379, candidate_ids=128, statuses={"MAIN": 88, "EXPERIMENTAL": 29, "OPTIONAL": 82, "HOLD": 64}
- steam/collection-sync-2026-12-08: ahead=170, changed_files=361, candidate_ids=128, statuses={"MAIN": 79, "OPTIONAL": 79, "EXPERIMENTAL": 26, "HOLD": 64}

## Open adversarial gates

- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "governance/repo-clarity-2026-12-08", "ahead": 123, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 367, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FULL", "expected_profile_sha256": "80e643e4d2b3fa699e4030cf71a7d172b5b1734e64be7e6eb0a6387f184d36cb", "evidence_profile_sha256": "f691cf1b2aa02878dd8bf4f4709f21ad51a1cfe53bb88ef12dbd4aeae2e268b9"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "FULL", "expected_profile_sha256": "80e643e4d2b3fa699e4030cf71a7d172b5b1734e64be7e6eb0a6387f184d36cb", "evidence_profile_sha256": "f691cf1b2aa02878dd8bf4f4709f21ad51a1cfe53bb88ef12dbd4aeae2e268b9"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "COMBAT", "expected_profile_sha256": "d4715f0f7fabed4f34554011fd9974a866980081c7202ce4427d2caa7f1e1f8f", "evidence_profile_sha256": "c6de2fdfd7c095b09e5a5b59ea070c56ce2547ec2a2bec4fac056538fc5c28dd"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "COMBAT", "expected_profile_sha256": "d4715f0f7fabed4f34554011fd9974a866980081c7202ce4427d2caa7f1e1f8f", "evidence_profile_sha256": "c6de2fdfd7c095b09e5a5b59ea070c56ce2547ec2a2bec4fac056538fc5c28dd"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "9ee9e5cc429ef3272296f99ea38fcb6a580d93050c90a19b7fd347adb77f4981", "evidence_profile_sha256": "651d7c114a36fe598b8975833d1d2ac9e6bcac86e43964722bfce0b0606dc399"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "9ee9e5cc429ef3272296f99ea38fcb6a580d93050c90a19b7fd347adb77f4981", "evidence_profile_sha256": "651d7c114a36fe598b8975833d1d2ac9e6bcac86e43964722bfce0b0606dc399"}
