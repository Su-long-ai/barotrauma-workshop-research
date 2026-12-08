# Global compatibility static audit v1

Generated: 2026-12-08T04:09:11.375208+00:00

Overall static gate: **PASS**

## Combination matrix

- **CORE**: PASS; 15 Workshop + 4 local packages; sources=NEUTRAL
- **FULL**: PASS; 20 Workshop + 6 local packages; sources=BETTER_HEALTH_UI,KUBEK
- **COMBAT**: PASS; 17 Workshop + 5 local packages; sources=KUBEK
- **FLEET**: PASS; 24 Workshop + 4 local packages; sources=NEUTRAL
- **EXPERIMENTAL**: REAL_SONAR=FAIL, NTCS=PASS, EK_REMASTERED=PASS, VWO=PASS, BAROVERHAUL=PASS, COL=PASS, BAROTRAUMA_3D=PASS, HOSTILE_PIRATES=PASS, ADAPTIVE_EUROPA=PASS, NEW_WRECKS=PASS, MODSETTINGS_CN=PASS, DDA_BLOCKED=PASS, QOL_CONDITIONBARS=PASS, QOL_CREW_HEALTH=PASS, QOL_COMBINED=PASS, MIL_MAIN_GLOBAL=PASS, TIDEBREAKER_GLOBAL=PASS, QOL_MORE_ORDERS=PASS, QOL_REMOVE_GUI=PASS, QOL_QUICK_INVENTORY=PASS, QOL_TOOMANYBARO=PASS, QOL_WRECK_LOCATOR=PASS, QOL_ALL_JOBS_LUA=PASS, QOL_MEDICAL_ICONS=PASS, QOL_REPAIR_MARKERS=PASS, QOL_LEVEL_CATCHUP=PASS, MIL_EXPANDED_GLOBAL=PASS, WORLD_MAIN_V6=PASS, QOL_AI_GEAR_UP=PASS, QOL_PRESS_R_RELOAD=PASS, QOL_AUTO_RECYCLE_LOOT=PASS, QOL_SCANNABLE_PLANTS=PASS, HOSTILE_AVP_ALIENS=PASS, HOSTILE_EUROPAWAR=PASS, HOSTILE_HIGH_DIFFICULTY_HUNTING=PASS

## Promotion state

- **CORE**: READY; reasons=none
- **FULL**: READY; reasons=none
- **COMBAT**: READY; reasons=none
- **FLEET**: BLOCKED; reasons=KNOWN_ROUTE_BLOCKER
- **EXPERIMENTAL**: ISOLATED_EXPERIMENTAL

## Route branch intake

- agent/military-industrial-2026-12-08: ahead=338, changed_files=690, candidate_ids=24, statuses={"OPTIONAL": 30, "MAIN": 43, "HOLD": 23}
- agent/qol-ui-campaign-2026-12-08: ahead=90, changed_files=85, candidate_ids=78, statuses={"MAIN": 13, "OPTIONAL": 51, "HOLD": 66, "EXPERIMENTAL": 1}
- agent/world-exploration-ecosystem-20261208: ahead=301, changed_files=297, candidate_ids=77, statuses={"EXPERIMENTAL": 85, "MAIN": 84, "OPTIONAL": 56, "HOLD": 56}
- fleet/super-submarines-2026-12-08: ahead=222, changed_files=269, candidate_ids=374, statuses={"HOLD": 1910, "OPTIONAL": 411, "MAIN": 246}
- hostile-ecology-2026-12-08: ahead=200, changed_files=100, candidate_ids=27, statuses={"HOLD": 10, "OPTIONAL": 24, "MAIN": 10}
- integration/cloud-continuation-2026-12-08: ahead=120, changed_files=268, candidate_ids=0, statuses={}
- integration/fleet-cn-runtime-2026-12-08: ahead=87, changed_files=219, candidate_ids=0, statuses={}
- integration/fleet-final-complete-2026-12-08: ahead=72, changed_files=191, candidate_ids=0, statuses={}
- integration/hostile-runtime-rounds-2026-12-08: ahead=69, changed_files=200, candidate_ids=0, statuses={}
- integration/military-hardening-selective-2026-12-08: ahead=73, changed_files=175, candidate_ids=0, statuses={}
- integration/performance-selective-2026-12-08: ahead=20, changed_files=90, candidate_ids=0, statuses={}
- integration/tidebreaker-cn-1.0.59: ahead=57, changed_files=146, candidate_ids=0, statuses={}
- localization/adv-beacon-cn-runtime-2026-12-08: ahead=60, changed_files=102, candidate_ids=0, statuses={"MAIN": 1}
- localization/closure-2026-12-08: ahead=62, changed_files=102, candidate_ids=0, statuses={"MAIN": 1}
- localization/closure-hardening-2026-12-08: ahead=53, changed_files=93, candidate_ids=0, statuses={"MAIN": 1}
- localization/fleet-ui-support-2026-12-08: ahead=58, changed_files=103, candidate_ids=0, statuses={"MAIN": 1}
- localization/reference-compose-2026-12-08: ahead=56, changed_files=96, candidate_ids=0, statuses={"MAIN": 1}
- localization/subtext-world-2026-12-08: ahead=62, changed_files=101, candidate_ids=0, statuses={"MAIN": 1}
- performance/freeze-diagnostics-2026-12-08: ahead=305, changed_files=225, candidate_ids=14, statuses={"MAIN": 13, "HOLD": 13, "EXPERIMENTAL": 6, "OPTIONAL": 4}

## Open adversarial gates

- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "3113876886", "submarine": "Typhoon class 台风级战略核潜艇", "detail": "Current .sub audit resolved ItemLabel.Text through 12,012 actual Simplified-Chinese keys and still found 520 unresolved raw ItemLabel fallbacks (e.g. Electrical, Navigation, Medical, Guns, Fabrication, Welcome aboard). Route PASS_CN_EVIDENCE is insufficient for Chinese-first MAIN."}
- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "2888671244", "submarine": "Humpback Großreinigung", "detail": "84 unresolved raw ItemLabel.Text fallbacks remain after current Simplified-Chinese key resolution; 17 explicitly IgnoreLocalization. Examples include Welcome, Railgun loader, Lights control, Total session and launch/detonation labels."}
- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "3055500324", "submarine": "DA-Maelstrom (Remade)", "detail": "11 unresolved raw ItemLabel.Text fallbacks remain after current Simplified-Chinese key resolution, including Docked, ATTACK DRONE and Diable Avoincs Maelstrom."}
- {"kind": "FLEET_VISIBLE_ENGLISH_FALLBACK", "combination": "FLEET", "workshop_id": "3850064789", "submarine": "君王不朽号", "detail": "3 unresolved raw ItemLabel.Text fallbacks remain after current Simplified-Chinese key resolution: research station / medical fabricator, AMMUNITION RACK, RAILGUN AMMO. Special [Current*] tags are excluded from this count."}
- {"kind": "ROUTE_BRANCH_DIVERGED", "branch": "performance/freeze-diagnostics-2026-12-08", "ahead": 305, "behind": 370, "detail": "do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"}
