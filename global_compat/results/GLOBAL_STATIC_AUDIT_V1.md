# Global compatibility static audit v1

Generated: 2026-12-07T18:38:08.207713+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 4 local packages; sources=NEUTRAL
- **FULL**: PASS; 22 Workshop + 6 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 19 Workshop + 5 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 24 Workshop + 4 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS, HOSTILE_PIRATES=PASS, ADAPTIVE_EUROPA=PASS, NEW_WRECKS=PASS, MODSETTINGS_CN=PASS, DDA_BLOCKED=PASS, QOL_CONDITIONBARS=PASS, QOL_CREW_HEALTH=PASS, QOL_COMBINED=PASS, MIL_MAIN_GLOBAL=PASS, TIDEBREAKER_GLOBAL=PASS

## Promotion state

- **CORE**: READY; reasons=none
- **FULL**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **COMBAT**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **FLEET**: BLOCKED; reasons=WINDOWS_RUNTIME_NOT_PASSING_OR_STALE,ROUND_START_NOT_PASSING_OR_STALE,KNOWN_ROUTE_BLOCKER,FLEET_VESSEL_ROUND_PROBES_MISSING_OR_STALE,CONTENT_ORDER_AUDIT_MISSING_OR_STALE
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=149, changed_files=559, candidate_ids=24, statuses={"MAIN": 51, "OPTIONAL": 29, "HOLD": 23}
- agent/qol-ui-campaign-2026-12-08: ahead=9, changed_files=12, candidate_ids=7, statuses={"MAIN": 2, "OPTIONAL": 3, "HOLD": 2}
- agent/world-exploration-ecosystem-20261208: ahead=131, changed_files=172, candidate_ids=73, statuses={"EXPERIMENTAL": 42, "HOLD": 49, "MAIN": 59, "OPTIONAL": 42}
- fleet/super-submarines-2026-12-08: ahead=66, changed_files=92, candidate_ids=368, statuses={"HOLD": 1899, "OPTIONAL": 405, "MAIN": 223}
- hostile-ecology-2026-12-08: ahead=71, changed_files=46, candidate_ids=27, statuses={"HOLD": 11, "MAIN": 7, "OPTIONAL": 15}
- integration/cloud-continuation-2026-12-08: ahead=54, changed_files=142, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- integration/tidebreaker-cn-1.0.59: ahead=57, changed_files=146, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=27, changed_files=53, candidate_ids=0, statuses={"MAIN": 1}
- performance/freeze-diagnostics-2026-12-08: ahead=185, changed_files=136, candidate_ids=14, statuses={"MAIN": 11, "HOLD": 13, "EXPERIMENTAL": 6, "OPTIONAL": 4}

## Open adversarial gates

- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "3113876886", "submarine": "Typhoon class 台风级战略核潜艇", "detail": "Current .sub audit resolved ItemLabel.Text through 12,012 actual Simplified-Chinese keys and still found 520 unresolved raw ItemLabel fallbacks (e.g. Electrical, Navigation, Medical, Guns, Fabrication, Welcome aboard). Route PASS_CN_EVIDENCE is insufficient for Chinese-first MAIN."}
- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "2888671244", "submarine": "Humpback Großreinigung", "detail": "84 unresolved raw ItemLabel.Text fallbacks remain after current Simplified-Chinese key resolution; 17 explicitly IgnoreLocalization. Examples include Welcome, Railgun loader, Lights control, Total session and launch/detonation labels."}
- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "3055500324", "submarine": "DA-Maelstrom (Remade)", "detail": "11 unresolved raw ItemLabel.Text fallbacks remain after current Simplified-Chinese key resolution, including Docked, ATTACK DRONE and Diable Avoincs Maelstrom."}
- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "3850064789", "submarine": "君王不朽号", "detail": "3 unresolved raw ItemLabel.Text fallbacks remain after current Simplified-Chinese key resolution: research station / medical fabricator, AMMUNITION RACK, RAILGUN AMMO. Special [Current*] tags are excluded from this count."}
- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 185, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FULL", "expected_profile_sha256": "f691cf1b2aa02878dd8bf4f4709f21ad51a1cfe53bb88ef12dbd4aeae2e268b9", "evidence_profile_sha256": "21d459c374ec81067c6e7463fe11a1c163f033488f1b7b6b61bd4314be5cf40b"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "FULL", "expected_profile_sha256": "f691cf1b2aa02878dd8bf4f4709f21ad51a1cfe53bb88ef12dbd4aeae2e268b9", "evidence_profile_sha256": "8025933b3064fbfc69e7a36f1986f0c45ca8f472eb0f5390e8b63907d3192906"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "COMBAT", "expected_profile_sha256": "c6de2fdfd7c095b09e5a5b59ea070c56ce2547ec2a2bec4fac056538fc5c28dd", "evidence_profile_sha256": "af1e02a2f0ae8651d816e0e28fe0c85b947113a835b4d6d88ef61319205a905c"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "COMBAT", "expected_profile_sha256": "c6de2fdfd7c095b09e5a5b59ea070c56ce2547ec2a2bec4fac056538fc5c28dd", "evidence_profile_sha256": "389be3be8324dd6aa08b4dd64f804d6bc1ccb80403410b9326ae83e64924dcb9"}
- {"kind": "STALE_WINDOWS_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "6bcab423e4c9c8da01d90819a8cc96a080f791f284f0a46296ba30e18f0511f0", "evidence_profile_sha256": "0cb98c61658f805ac6c7c679132f1f993afe8230ef16653bc4884a8369d7c6f3"}
- {"kind": "STALE_ROUND_START_RUNTIME", "combination": "FLEET", "expected_profile_sha256": "6bcab423e4c9c8da01d90819a8cc96a080f791f284f0a46296ba30e18f0511f0", "evidence_profile_sha256": "8f9917efc113e7cc34b59ca42372c9d99fb66b411a30c6748f0ecd4df3327b0e"}
- {"kind": "STALE_CONTENT_PROFILE_ORDER_AUDIT", "combination": "FULL", "expected_profile_sha256": "f691cf1b2aa02878dd8bf4f4709f21ad51a1cfe53bb88ef12dbd4aeae2e268b9", "evidence_profile_sha256": "8025933b3064fbfc69e7a36f1986f0c45ca8f472eb0f5390e8b63907d3192906"}
- {"kind": "STALE_CONTENT_PROFILE_ORDER_AUDIT", "combination": "COMBAT", "expected_profile_sha256": "c6de2fdfd7c095b09e5a5b59ea070c56ce2547ec2a2bec4fac056538fc5c28dd", "evidence_profile_sha256": "389be3be8324dd6aa08b4dd64f804d6bc1ccb80403410b9326ae83e64924dcb9"}
- {"kind": "STALE_CONTENT_PROFILE_ORDER_AUDIT", "combination": "FLEET", "expected_profile_sha256": "6bcab423e4c9c8da01d90819a8cc96a080f791f284f0a46296ba30e18f0511f0", "evidence_profile_sha256": "8f9917efc113e7cc34b59ca42372c9d99fb66b411a30c6748f0ecd4df3327b0e"}
