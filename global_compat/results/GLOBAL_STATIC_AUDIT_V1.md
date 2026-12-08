# Global compatibility static audit v1

Generated: 2026-12-08T02:48:31.940813+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 4 local packages; sources=NEUTRAL
- **FULL**: PASS; 22 Workshop + 6 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 19 Workshop + 5 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 24 Workshop + 4 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS, HOSTILE_PIRATES=PASS, ADAPTIVE_EUROPA=PASS, NEW_WRECKS=PASS, MODSETTINGS_CN=PASS, DDA_BLOCKED=PASS, QOL_CONDITIONBARS=PASS, QOL_CREW_HEALTH=PASS, QOL_COMBINED=PASS, MIL_MAIN_GLOBAL=PASS, TIDEBREAKER_GLOBAL=PASS, QOL_MORE_ORDERS=PASS, QOL_REMOVE_GUI=PASS, QOL_QUICK_INVENTORY=PASS, QOL_TOOMANYBARO=PASS, QOL_WRECK_LOCATOR=PASS, QOL_ALL_JOBS_LUA=PASS, QOL_MEDICAL_ICONS=PASS, QOL_REPAIR_MARKERS=PASS, QOL_LEVEL_CATCHUP=PASS, MIL_EXPANDED_GLOBAL=PASS

## Promotion state

- **CORE**: BLOCKED; reasons=CONTENT_BLOCKER
- **FULL**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,CONTENT_BLOCKER,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **COMBAT**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,CONTENT_BLOCKER,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **FLEET**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,CONTENT_BLOCKER,KNOWN_ROUTE_BLOCKER,FLEET_VESSEL_ROUND_PROBES_MISSING_OR_STALE,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=258, changed_files=648, candidate_ids=24, statuses={"OPTIONAL": 30, "MAIN": 44, "HOLD": 23}
- agent/qol-ui-campaign-2026-12-08: ahead=37, changed_files=49, candidate_ids=39, statuses={"MAIN": 7, "OPTIONAL": 22, "HOLD": 34}
- agent/world-exploration-ecosystem-20261208: ahead=232, changed_files=246, candidate_ids=77, statuses={"EXPERIMENTAL": 79, "MAIN": 77, "OPTIONAL": 52, "HOLD": 49}
- fleet/super-submarines-2026-12-08: ahead=142, changed_files=177, candidate_ids=372, statuses={"HOLD": 1910, "OPTIONAL": 405, "MAIN": 230}
- hostile-ecology-2026-12-08: ahead=147, changed_files=81, candidate_ids=27, statuses={"HOLD": 9, "OPTIONAL": 18, "MAIN": 7}
- integration/cloud-continuation-2026-12-08: ahead=112, changed_files=266, candidate_ids=0, statuses={}
- integration/fleet-cn-runtime-2026-12-08: ahead=87, changed_files=219, candidate_ids=0, statuses={}
- integration/fleet-final-complete-2026-12-08: ahead=72, changed_files=191, candidate_ids=0, statuses={}
- integration/hostile-runtime-rounds-2026-12-08: ahead=69, changed_files=200, candidate_ids=0, statuses={}
- integration/military-hardening-selective-2026-12-08: ahead=73, changed_files=175, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- integration/tidebreaker-cn-1.0.59: ahead=57, changed_files=146, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=54, changed_files=93, candidate_ids=0, statuses={"MAIN": 1}
- localization/closure-hardening-2026-12-08: ahead=53, changed_files=93, candidate_ids=0, statuses={"MAIN": 1}
- localization/fleet-ui-support-2026-12-08: ahead=55, changed_files=103, candidate_ids=0, statuses={"MAIN": 1}
- performance/freeze-diagnostics-2026-12-08: ahead=266, changed_files=193, candidate_ids=14, statuses={"MAIN": 13, "HOLD": 13, "EXPERIMENTAL": 6, "OPTIONAL": 4}

## Open adversarial gates

- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "3113876886", "submarine": "Typhoon class 台风级战略核潜艇", "detail": "Current .sub audit resolved ItemLabel.Text through 12,012 actual Simplified-Chinese keys and still found 520 unresolved raw ItemLabel fallbacks (e.g. Electrical, Navigation, Medical, Guns, Fabrication, Welcome aboard). Route PASS_CN_EVIDENCE is insufficient for Chinese-first MAIN."}
- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "2888671244", "submarine": "Humpback Großreinigung", "detail": "84 unresolved raw ItemLabel.Text fallbacks remain after current Simplified-Chinese key resolution; 17 explicitly IgnoreLocalization. Examples include Welcome, Railgun loader, Lights control, Total session and launch/detonation labels."}
- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "3055500324", "submarine": "DA-Maelstrom (Remade)", "detail": "11 unresolved raw ItemLabel.Text fallbacks remain after current Simplified-Chinese key resolution, including Docked, ATTACK DRONE and Diable Avoincs Maelstrom."}
- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "3850064789", "submarine": "君王不朽号", "detail": "3 unresolved raw ItemLabel.Text fallbacks remain after current Simplified-Chinese key resolution: research station / medical fabricator, AMMUNITION RACK, RAILGUN AMMO. Special [Current*] tags are excluded from this count."}
- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 266, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FULL", "expected_profile_sha256": "f55291386a8fb1f6990393ddc8be82b3187de7694e9350e128ea776960070fa4", "evidence_profile_sha256": "f691cf1b2aa02878dd8bf4f4709f21ad51a1cfe53bb88ef12dbd4aeae2e268b9"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "FULL", "expected_profile_sha256": "f55291386a8fb1f6990393ddc8be82b3187de7694e9350e128ea776960070fa4", "evidence_profile_sha256": "f691cf1b2aa02878dd8bf4f4709f21ad51a1cfe53bb88ef12dbd4aeae2e268b9"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "COMBAT", "expected_profile_sha256": "483c7a5978dcfc1416472462f9c30eba68d797c29a2cb043ff57287f070661e7", "evidence_profile_sha256": "c6de2fdfd7c095b09e5a5b59ea070c56ce2547ec2a2bec4fac056538fc5c28dd"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "COMBAT", "expected_profile_sha256": "483c7a5978dcfc1416472462f9c30eba68d797c29a2cb043ff57287f070661e7", "evidence_profile_sha256": "c6de2fdfd7c095b09e5a5b59ea070c56ce2547ec2a2bec4fac056538fc5c28dd"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "d909505493d57c56d6c1a128e967660f6e350a8e6a3fb6fba8e4aa65d2f95280", "evidence_profile_sha256": "6bcab423e4c9c8da01d90819a8cc96a080f791f284f0a46296ba30e18f0511f0"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "d909505493d57c56d6c1a128e967660f6e350a8e6a3fb6fba8e4aa65d2f95280", "evidence_profile_sha256": "6bcab423e4c9c8da01d90819a8cc96a080f791f284f0a46296ba30e18f0511f0"}
- {"kind": "STALE_CONTENT_PROFILE_ORDER_AUDIT", "combination": "FULL", "expected_profile_sha256": "f55291386a8fb1f6990393ddc8be82b3187de7694e9350e128ea776960070fa4", "evidence_profile_sha256": "f691cf1b2aa02878dd8bf4f4709f21ad51a1cfe53bb88ef12dbd4aeae2e268b9"}
- {"kind": "STALE_CONTENT_PROFILE_ORDER_AUDIT", "combination": "COMBAT", "expected_profile_sha256": "483c7a5978dcfc1416472462f9c30eba68d797c29a2cb043ff57287f070661e7", "evidence_profile_sha256": "c6de2fdfd7c095b09e5a5b59ea070c56ce2547ec2a2bec4fac056538fc5c28dd"}
- {"kind": "STALE_CONTENT_PROFILE_ORDER_AUDIT", "combination": "FLEET", "expected_profile_sha256": "d909505493d57c56d6c1a128e967660f6e350a8e6a3fb6fba8e4aa65d2f95280", "evidence_profile_sha256": "6bcab423e4c9c8da01d90819a8cc96a080f791f284f0a46296ba30e18f0511f0"}
- {"kind": "CONTENT_AUDIT_BLOCKER", "finding": "TRANSLATION_BINDING_UNREVALIDATED_DRIFT", "mods": ["3822006749"], "affected_combinations": ["COMBAT", "FULL"]}
- {"kind": "CONTENT_AUDIT_BLOCKER", "finding": "TRANSLATION_BINDING_UNREVALIDATED_DRIFT", "mods": ["2764968387"], "affected_combinations": ["COMBAT", "CORE", "FLEET", "FULL"]}
