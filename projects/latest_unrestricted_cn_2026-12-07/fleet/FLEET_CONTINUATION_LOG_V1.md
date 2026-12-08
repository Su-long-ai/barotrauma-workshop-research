# Fleet continuation log V1

## 2026-12-08 11:55 +08:00 — active 8-ship fleet accepted; successor substitution phase

Canonical active state:
- `ACTIVE_FLEET_INDEX_V1.json` = `ACCEPTED / EXTENDED_8SHIP_DTVN`.
- Active profile: `profiles/QYZ_FLEET_RUNTIME_ACCEPTED_PLUS_DTVN_V1.xml`.
- Exact role shape: 2 ATTACK / 2 BATTLESHIP / 2 CARRIER / 2 SUPPORT.
- Full V4 + DTV-N exact 8-vessel runtime: PASS for all 8; every vessel reached exact selection + real round start with zero hard runtime errors/rejections.
- DTV-N generated Chinese package: zero visible literal-English after generation; carrier closure 4/4 real Player craft.
- DTV-N child craft runtime: Bomber Drone, N-01 Shuttle, Recon Drone, DPV - 1 all individually exact-selected and round-started PASS.

Carrier hardening already closed:
- 海夜曲级洋誓歌号: 6/6 linked craft resolve to real Player .sub files.
- S7 SWARMER: 0/4 linked craft resolve in current RCP root -> HOLD_DANGLING_LINKED_CRAFT.
- Humpback Großreinigung: 0/3 linked craft resolve -> HOLD_DANGLING_LINKED_CRAFT.
- Raw LinkedSubmarine counts are not sufficient carrier evidence; current finalizer requires verified craft closure.

Current high-value successors:
- BATTLESHIP `红晨T级超重型潜艇` (3844743799): exact 1.15.34.1; generated CN package removes the four visible-English labels; isolated EA+TSM runtime PASS. Next gate is full V4 + DTV-N equal-size substitution for weaker current battleship.
- ATTACK `狮子座~Leo` (3724580862): exact 1.15.34.1; zero literal-English without translation; isolated EA+TSM runtime PASS.
- ATTACK `金牛座~Taurus` (3724580862): exact 1.15.34.1; one visible phrase translated by deterministic local recipe; zero literal-English after generation; isolated EA+TSM runtime PASS.
- Leo/Taurus next gate is full V4 + DTV-N equal-size substitution for weaker current attack slot.

Promotion rule:
- Do not replace an accepted ship from isolated evidence alone.
- Candidate must pass the exact active full-V4 composition with DTV-N, with the roster kept at eight vessels and 2/2/2/2 roles.
- Promotion requires exact vessel selection, real round start, zero hard runtime errors/rejections, Chinese gate closure, and no new dependency/profile conflict.
- If a candidate passes but creates a meaningful performance or integration regression, retain it as an optional profile rather than discarding it.

The fleet line is now in successor/hardening mode, not discovery mode. Do not restart the 2601-vessel sweep unless a new evidence defect invalidates the current ranking facts.

## 2026-12-08 12:05 +08:00 — successor matrix running; Windows fleet materialization gap fixed in code

New hardening work:
- Added `.github/workflows/fleet_successor_full_v4_substitution.yml`.
- Three equal-size full-V4 + DTV-N substitution jobs are running in parallel:
  - RED_MORNING_T: generated `QYZ Red Morning T CN Local`, compatibility-coexistence test currently replaces D-15.
  - LEO: generated `QYZ Leo Isolated Local`, replaces 潜龙.
  - TAURUS: generated `QYZ Taurus CN Local`, replaces 潜龙.
- All three jobs passed roster construction, Workshop dependency closure, generated-local build/text gates, and full-profile materialization; they are currently in the eight-vessel exact-selected round-start stage.
- Added `scripts/fleet_choose_successor_combo.py` and gated combined-runtime workflow. Individual PASS cannot promote.
- Final battleship combo target deliberately preserves D-15 and replaces CRUX with Red Morning T, because D-15 has unique mobility/logistics (MobilityIndex 1774.664; support/storage materially higher), while Red Morning T provides the heavy-gun / lower-load extreme.
- If both attack successors pass, Taurus is preferred over Leo on current quantitative evidence; Leo remains no-translation fallback.
- Added `successor_combo_v1/GAIN_ANALYSIS_V1.md` with explicit deltas and promotion discipline.
- Added strict promotion script/workflow; active index is modified only after combined exact 8/8 full-V4 runtime PASS.

Windows deployment gap found:
- The existing generic V4 Windows install/activate scripts do not consume `fleet/ACTIVE_FLEET_INDEX_V1.json` and do not reconstruct generated fleet Local packages.
- Added `scripts/apply_active_fleet_windows.ps1` to read the canonical fleet active index, materialize generated Local packages from the user's subscribed/current Workshop source, preserve profile order, back up config/local packages, and refuse to write while Barotrauma is running.
- Generalized `scripts/fleet_materialize_local_package.py` from DTV-N-only to DTV-N + Red Morning T + Leo + Taurus.
- Expanded `fleet/GENERATED_LOCAL_PACKAGES_V1.json` with source IDs, builders, recipes and deterministic install folders.
- Added cloud static gate `.github/workflows/fleet_windows_apply_static.yml` for PowerShell parsing and registry/builder/recipe consistency; run is queued behind the three active substitution jobs.

Do not call the fleet deployment complete solely because the server-side active index is ACCEPTED. The Windows application path must also pass its static gate and later a dry-run/real local application smoke when the client is safely closed.

## 2026-12-08 12:10 +08:00 — Windows materialization gate reached full static PASS

Evidence:
- GitHub Actions run `47984215234` completed SUCCESS.
- `Parse PowerShell script`: PASS.
- `Validate generated-local materializer registry`: PASS.
- `Validate active fleet profile materialization closure`: PASS.
- Earlier failures were useful gate findings, not runtime fleet failures:
  1. PowerShell string interpolation `$Name:` was invalid; fixed with delimited variable interpolation.
  2. DTV-N code registry had an install folder that the JSON registry did not yet record; the single-source metadata was aligned.

Additional hardening after that PASS:
- `fleet_materialize_local_package.py` now resolves builders/recipes/validators relative to its repository root, not the caller's current working directory.
- Every generated Local package now runs a fresh install-time visible-English audit; DTV-N additionally reruns carrier linked-craft closure and requires exactly 4 resolved / 0 unresolved craft.
- The canonical active fleet index now points to the generated-local registry and Windows fleet apply script and states that source Workshop roots are materialization inputs, not automatically active packages.
- Latest static run remains queued to revalidate these extra hardening changes after the three full-V4 successor jobs release runner capacity.

## 2026-12-08 12:14 +08:00 — all individual full-V4 successor substitutions passed 8/8

GitHub Actions matrix run `47982773315`:
- `TAURUS`: SUCCESS. Full V4 + DTV-N eight-vessel roster stayed 2/2/2/2; all eight exact-selected real-round probes passed with zero hard errors/rejections. Generated `QYZ Taurus CN Local` had literal-English count 0 after the deterministic one-phrase translation.
- `LEO`: SUCCESS. Full V4 + DTV-N 8/8 passed; generated `QYZ Leo Isolated Local` had literal-English count 0 without translation.
- `RED_MORNING_T`: SUCCESS. Full V4 + DTV-N 8/8 passed in the coexistence test that removed D-15 and kept CRUX; generated `QYZ Red Morning T CN Local` had literal-English count 0.

Selection after individual gates:
- ATTACK default successor = Taurus; Leo retained as no-translation fallback.
- BATTLESHIP successor = Red Morning T, but final combined target replaces CRUX rather than D-15 so the accepted fleet retains D-15's exceptional mobility/logistics.
- Final combined target is therefore Bastion + Taurus / Red Morning T + D-15 / DTV-N + 海夜曲 / 奇点 + 海鲨.
- Combined exact-eight full-V4 runtime run `47984896970` has been dispatched. No active-index promotion is allowed until that run writes `successor_combo_v1/RESULT.json` with 8/8 PASS and promotion_allowed=true.

Windows deployment:
- Latest static gate run `47984790888` also completed SUCCESS after generated-local state/install-validation metadata hardening.
- Current active index is still `EXTENDED_8SHIP_DTVN`; successor work has not modified the accepted active roster yet.

## 2026-12-08 12:24 +08:00 — Windows apply chain proven to real source-readiness gate

Windows evidence now has both cloud-static and actual local PowerShell execution:
- Clean rewrite commit `2412d4f0864d611e686ea5033ed95ef0d6f3dcff` removed a corrupted cache-root regex patch and restored the apply script as one coherent file.
- Local Operator task `20261208-122139-0797fb41` executed the clean `apply_active_fleet_windows.ps1 -DryRun` under Windows PowerShell 5.1. The script parsed and ran successfully through active-index/profile/materialization-source resolution; it made no game-file changes.
- The apply script discovered and reused three real Workshop roots: AppData Installed, the Steam library Workshop root, and the existing `D:\baro_mod_sources\steamcmd\steamapps\workshop\content\602960` cache referenced by the user's current config.
- It resolved all 17 currently available regular profile packages and reported only the fleet-specific Workshop/materialization sources as missing.
- Local Operator task `20261208-122305-89a7e190` executed the new source-fetcher in non-executing mode: 15 unique required Workshop IDs resolved, exactly 8 were missing; zero downloads and zero config writes occurred.
- `WINDOWS_DRYRUN_STATUS_V1.json` records this current readiness and explicitly marks config_written=false, local_packages_written=false, game_process_modified=false.
- Cloud static run `47986192880` completed SUCCESS after adding non-writing generated-local validation mode.
- `apply_active_fleet_windows.ps1 -DryRun -ValidateGenerated` is now available: once sources exist, it builds generated fleet Local packages only under a temporary directory and reruns fresh text/carrier gates without touching game `LocalMods` or `config_player.xml`.
- `fetch_active_fleet_sources_windows.ps1` reads `ACTIVE_DEPLOYMENT_REQUIREMENTS_V1.json`; default mode only reports missing IDs, while explicit `-Execute` downloads missing sources into the existing SteamCMD cache and still does not modify game config.

Do not fetch the current eight missing fleet IDs yet: the combined successor runtime is still running and the final active source set is expected to replace CRUX/潜龙 with Red Morning/Taurus sources. Fetch only after active-index promotion or combined failure fixes the final roster.

## 2026-12-08 14:10 +08:00 — successor fleet formally promoted; Windows source/materialization dry-run PASS

Formal active promotion:
- Combined successor full-V4 + DTV-N runtime run `47984896970` completed SUCCESS.
- Exact active combination passed all 8 vessels: Bastion F + Taurus / D-15 + Red Morning T / DTV-N + 海夜曲 / 奇点 + 海鲨.
- Every vessel reached exact selection and real `Round started`; zero hard errors and zero start rejections.
- Strict promotion was manually dispatched after earlier push-triggered promotion jobs had correctly no-op'd because the result files were not yet present at their checked-out commits.
- Promotion workflow run `47997595483` completed SUCCESS and pushed commit `62687dbe78c2859f30068a609121eb44c0a09018`.
- Canonical `ACTIVE_FLEET_INDEX_V1.json` now reads `ACCEPTED / SUCCESSOR_8SHIP_V1`, with 2 ATTACK / 2 BATTLESHIP / 2 CARRIER / 2 SUPPORT.
- Accepted successor roster/profile and previous EXTENDED_8SHIP_DTVN rollback profile/evidence are both retained.

Windows deployment chain:
- Cloud static gate passed after profile promotion and subsequent script changes; latest case-insensitive dependency parser static run `47999998284` completed SUCCESS.
- Local Windows source-fetch initially exposed a legacy SteamCMD cache defect: unrelated Workshop item `2750789266` had a missing game file, which caused SteamCMD to abort Bastion F download. No game files were changed.
- Preserved the old cache and created an isolated fleet SteamCMD root at `D:\\baro_mod_sources\\steamcmd_fleet`; Bastion F and the seven other missing direct Workshop sources downloaded successfully there.
- Active deployment requirements: 23 direct IDs; after recursive dependency inspection, closure contains 23 IDs, 2 dependency edges, 0 missing IDs.
- Local PowerShell 5.1 `apply_active_fleet_windows.ps1 -DryRun -ValidateGenerated` passed. All 25 regular packages resolved.
- Taurus and Red Morning T generated packages each freshly rebuilt with zero visible-English literals. DTV-N freshly rebuilt with zero visible-English literals and 4/4 linked Player craft resolved, 0 unresolved.
- A Windows Git `core.autocrlf=true` line-ending conversion initially caused a false profile SHA mismatch. The apply script now hashes the canonical LF representation; the local dry-run passed this integrity check.
- `WINDOWS_DRYRUN_STATUS_V1.json` records source readiness, package rebuild evidence, and exact task IDs.
- No live `config_player.xml`, game `LocalMods`, ModLists, save, or running game process was modified. The accepted profile is ready to apply, but remains unapplied.

Next fleet successor research:
- Do not reopen the full 2,601-vessel sweep.
- Re-evaluate the current 60-row successor frontier against the newly promoted active roster, because its role floors predate the Taurus/Red Morning/DTV-N promotion.
- Highest-value battleship follow-up is current-version Shellgrinder (Workshop 3839366454; static score 4698.23; HIGH performance; visible-English localization HOLD). Audit its actual .sub, mobility/logistics, firepower, crew and generated-CN patch before deciding whether it improves on Red Morning T or merely belongs in OPTIONAL.
- Recompute support and carrier successor floors against the new active fleet. Preserve capability diversity; do not select by score alone.

## 2026-12-08 14:21 +08:00 — successor frontier V2 rebased and non-vessel false positives removed

- Added reproducible `scripts/fleet_refinalize_successor_frontier.py` and cloud workflow `Fleet refinalize successor frontier against active roster`.
- New V2 uses the formally accepted eight-vessel roster as the MAIN floor, while preserving historical `FLEET_STATIC_RANKING_V3.csv`.
- Current role floors: ATTACK 1679.36; BATTLESHIP 2960.82; CARRIER 1905.71; SUPPORT 1548.98.
- V2 keeps 60 successors (15 per role), excludes 19 non-vessel/non-fleet semantic false positives, and separates primary from secondary blockers. This corrects the prior frontier's mis-prioritization of EK+English candidates.
- Attack route is effectively closed for now: RedComet is only +19.23 above the Taurus floor but has known control/ballast bugs; Leo is a useful LOW-load OPTIONAL but scores 84.64 below Taurus.
- Battleship next high-value audit: Shellgrinder (3839366454) remains +1737.41 above the D-15 role floor, exact 1.15.34.1, but HIGH load, 2,625 items / 1,208 structures / 551 logic, 77 turrets (49 large), 4–8 crew, low mobility 23.807. Red Morning T already provides 64 large turrets at MODERATE load, while D-15 retains unique mobility/logistics; Shellgrinder is therefore a crew-efficient OPTIONAL candidate unless source-level audit finds a compensating capability.
- Support cross-route candidate: OASIS `[PESD] Beelzebub` (3707098164) scores +338.19 but is EK-dependent, HIGH load (6,041 proxy; 3,580 items / 1,601 structures), and has substantial English UI. It is a separate EK profile experiment, not a direct MAIN replacement. Its primary gate is EK isolated runtime, secondary gate is localization.
- Carrier frontier still has no clear lower-risk current-version upgrade over DTV-N + 海夜曲: top raw-score alternatives are older-version or EXTREME-load; MUX7 remains dangling-craft HOLD.
- Continue with a focused Shellgrinder source audit and compare actual vessel files/text/linked craft before spending on localization/runtime. Keep OASIS as a separate optional follow-up only if Shellgrinder does not yield worthwhile MAIN/OPTIONAL expansion.

## 2026-12-08 14:40 +08:00 — OASIS mega-root audited; excluded from MAIN fleet

- Workshop 3707098164 is exact-version 1.15.34.1 and contains 42 declared .sub files, 29 Player candidates, and 1,209 visible text literals.
- It has 27 linked-submarine references: 26 resolve inside the Workshop root; one `Security Tram` reference from `[PESD] Hyperius Asperius V3` remains unresolved.
- Three filelist dependencies are optional and have no Workshop IDs: NeuroMinus/Neurolite II, OasisSubModule, Abnormalities.
- The highest OASIS battleship candidate, Belphegor II-EX, scores 1925.56 versus the new active battleship floor 2960.82 and has EXTREME load 8036; it is not an upgrade.
- Beelzebub scores 1887.17 versus support floor 1548.98, but has HIGH load 6041, mobility 4.088, 63 visible literals, and two linked craft. Its apparent score gain does not justify adding the full EK mega-root to MAIN.
- FETTCORP Saints Slumber scores 1748.73 with MODERATE load but mobility 0.0; it is a stationary base candidate, not a mobile support submarine.
- Kapteyn Scrapworks has mobility 26.789 and only 7 visible literals, but scores 1624.53 versus battleship floor 2960.82 and has HIGH load.
- Scope decision: keep OASIS as `OPTIONAL_EK_WORLD_BASE_PROFILE` for the world/mission route, not a MAIN fleet upgrade. Do not translate all 1,209 literals for a single hull. Detailed decision: `fleet/oasis_audit_v1/OASIS_FLEET_SCOPE_DECISION_V1.md`.

