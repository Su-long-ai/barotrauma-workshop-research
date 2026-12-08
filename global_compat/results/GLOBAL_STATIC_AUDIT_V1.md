# Global compatibility static audit v1

Generated: 2026-12-08T02:40:53.879180+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 4 local packages; sources=NEUTRAL
- **FULL**: PASS; 22 Workshop + 6 local packages; sources=BETTER_HEALTH_UI,KUBEK,TACTICAL_SONAR
- **COMBAT**: PASS; 19 Workshop + 5 local packages; sources=KUBEK,TACTICAL_SONAR
- **FLEET**: PASS; 24 Workshop + 4 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=PASS, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS, HOSTILE_PIRATES=PASS, ADAPTIVE_EUROPA=PASS, NEW_WRECKS=PASS, MODSETTINGS_CN=PASS, DDA_BLOCKED=PASS, QOL_CONDITIONBARS=PASS, QOL_CREW_HEALTH=PASS, QOL_COMBINED=PASS, MIL_MAIN_GLOBAL=PASS, TIDEBREAKER_GLOBAL=PASS, QOL_MORE_ORDERS=PASS, QOL_REMOVE_GUI=PASS, QOL_QUICK_INVENTORY=PASS, QOL_TOOMANYBARO=PASS, QOL_WRECK_LOCATOR=PASS, QOL_ALL_JOBS_LUA=PASS, QOL_MEDICAL_ICONS=PASS, QOL_REPAIR_MARKERS=PASS, QOL_LEVEL_CATCHUP=PASS, MIL_EXPANDED_GLOBAL=PASS

## Promotion state

- **CORE**: BLOCKED; reasons=CONTENT_BLOCKER
- **FULL**: BLOCKED; reasons=CONTENT_BLOCKER
- **COMBAT**: BLOCKED; reasons=CONTENT_BLOCKER
- **FLEET**: BLOCKED; reasons=CONTENT_BLOCKER,KNOWN_ROUTE_BLOCKER
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=240, changed_files=632, candidate_ids=24, statuses={"OPTIONAL": 30, "MAIN": 45, "HOLD": 23}
- agent/qol-ui-campaign-2026-12-08: ahead=37, changed_files=49, candidate_ids=39, statuses={"MAIN": 7, "OPTIONAL": 22, "HOLD": 34}
- agent/world-exploration-ecosystem-20261208: ahead=208, changed_files=228, candidate_ids=77, statuses={"EXPERIMENTAL": 70, "MAIN": 76, "OPTIONAL": 48, "HOLD": 49}
- fleet/super-submarines-2026-12-08: ahead=117, changed_files=120, candidate_ids=368, statuses={"HOLD": 1899, "OPTIONAL": 405, "MAIN": 223}
- hostile-ecology-2026-12-08: ahead=140, changed_files=81, candidate_ids=27, statuses={"HOLD": 9, "OPTIONAL": 18, "MAIN": 7}
- integration/cloud-continuation-2026-12-08: ahead=112, changed_files=266, candidate_ids=0, statuses={}
- integration/fleet-cn-runtime-2026-12-08: ahead=87, changed_files=219, candidate_ids=0, statuses={}
- integration/fleet-final-complete-2026-12-08: ahead=72, changed_files=191, candidate_ids=0, statuses={}
- integration/hostile-runtime-rounds-2026-12-08: ahead=69, changed_files=200, candidate_ids=0, statuses={}
- integration/military-hardening-selective-2026-12-08: ahead=73, changed_files=175, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- integration/tidebreaker-cn-1.0.59: ahead=57, changed_files=146, candidate_ids=0, statuses={}
- localization/closure-2026-12-08: ahead=52, changed_files=93, candidate_ids=0, statuses={"MAIN": 1}
- localization/fleet-ui-support-2026-12-08: ahead=52, changed_files=93, candidate_ids=0, statuses={"MAIN": 1}
- performance/freeze-diagnostics-2026-12-08: ahead=259, changed_files=185, candidate_ids=14, statuses={"MAIN": 13, "HOLD": 13, "EXPERIMENTAL": 6, "OPTIONAL": 4}

## Open adversarial gates

- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "3113876886", "submarine": "Typhoon class 台风级战略核潜艇", "detail": "Current .sub audit resolved ItemLabel.Text through 12,012 actual Simplified-Chinese keys and still found 520 unresolved raw ItemLabel fallbacks (e.g. Electrical, Navigation, Medical, Guns, Fabrication, Welcome aboard). Route PASS_CN_EVIDENCE is insufficient for Chinese-first MAIN."}
- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "2888671244", "submarine": "Humpback Großreinigung", "detail": "84 unresolved raw ItemLabel.Text fallbacks remain after current Simplified-Chinese key resolution; 17 explicitly IgnoreLocalization. Examples include Welcome, Railgun loader, Lights control, Total session and launch/detonation labels."}
- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "3055500324", "submarine": "DA-Maelstrom (Remade)", "detail": "11 unresolved raw ItemLabel.Text fallbacks remain after current Simplified-Chinese key resolution, including Docked, ATTACK DRONE and Diable Avoincs Maelstrom."}
- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "3850064789", "submarine": "君王不朽号", "detail": "3 unresolved raw ItemLabel.Text fallbacks remain after current Simplified-Chinese key resolution: research station / medical fabricator, AMMUNITION RACK, RAILGUN AMMO. Special [Current*] tags are excluded from this count."}
- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 259, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
- {"kind": "CONTENT_AUDIT_BLOCKER", "finding": "TRANSLATION_BINDING_UNREVALIDATED_DRIFT", "mods": ["3822006749"], "affected_combinations": ["COMBAT", "FULL"]}
- {"kind": "CONTENT_AUDIT_BLOCKER", "finding": "TRANSLATION_BINDING_UNREVALIDATED_DRIFT", "mods": ["2764968387"], "affected_combinations": ["COMBAT", "CORE", "FLEET", "FULL"]}
