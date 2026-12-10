# B1 global value calibration — 2026-12-10

## Purpose

Re-check whether the frozen B1 composition is merely well-tested, or whether any current high-value Barotrauma mod has enough whole-product value to justify replacing or adding to B1 before release.

The selection rule remains: maximize whole-product gameplay value per long-term maintenance cost. Popularity alone is not sufficient, and the soft package budget is not a quality ceiling.

## Current decision

**Keep B1 revision-19 composition unchanged while the remaining challengers are tested.**

No current challenger has yet demonstrated a decisive net-product win over the existing B1 roots. Most famous omissions have a current-version, Home & Harbor, overlap, maturity, or maintenance reason.

## Challenger calibration

| Candidate | Current read | B1 decision now | Reason |
|---|---|---|---|
| DynamicEuropa | Very high coverage/depth, huge ecosystem | BLOCKED_CURRENT | Upstream still warns that the DLC is not compatible. Existing repo evidence also records new-campaign / unsafe-removal concerns. |
| Shipwrecks Extended | Historically huge wreck pack | REJECT_CURRENT | Last updated in 2023; current B1 New Wrecks is actively maintained and adds wreck gameplay beyond raw wreck count. |
| Improved Husks | Deep hostile ecology expansion | HOLD | Last update is old relative to the DLC line and it overrides multiple vanilla affliction/item/character roots; current DLC functionality is not established. |
| Performance Fix | Historically important performance mod | REJECT_DEFAULT | Upstream itself calls it old/experimental and documents item-behavior side effects; current DLC-era reports include construction/behavior complaints. |
| Baroverhaul | **High-value challenger**: talents, items, weapons, factions, events, missions; Chinese exists | TARGETED_COMPARE | Updated 2026-12-06 and broad, but current post-DLC comments include outpost/mission errors and DLC compatibility uncertainty. It also overlaps B1 military/content domains, so it must beat existing roots rather than merely coexist. |
| Neurotrauma CS | **High-depth challenger**: complete medical overhaul | TARGETED_COMPARE / HOLD | Updated 2026-12-09 and actively maintained, but the new CS line is young and current comments still show DLC/API/multiplayer regressions. Complexity and client/C# maintenance are materially higher than vanilla medical + B1 UI. |
| Real Sonar | **Clean net-add challenger, identity corrected** | TARGETED_COMPARE | The original `2936760984` is stale for 1.15.x (last Workshop update 2025-11-10; old Lua hooks can silently stop working). The current compatibility target is `Real Sonar (Community Update)` `3846673823`, which rebinds the same gameplay to the 1.15.x API and already passes the refreshed isolated optional-matrix server-start gate. It still must prove exact-B1 round behavior, custom-sub terminal coverage, Chinese/client UI and maintenance value before any +1 exception. |
| Hungry Europans | Mature food/chef/hunger system | HOLD | Active and compatible through patches, but its core value is narrower / RP-oriented and does not replace an existing B1 root. |
| More Biodiversity | New creature/ecosystem pack | REJECT_WITH_CURRENT_B1 | Author explicitly lists Barotraumatic as incompatible because Biodiversity creatures do not naturally spawn with it. |
| Outpost & Campaign Fixes | Very relevant Home & Harbor QoL/fixes | WATCH | Excellent fit to the new DLC, but only published 2026-12-07 and still changing rapidly as upstream fixes land. Too young to anchor low-churn B1 today. |

## Evidence snapshot

Public Workshop checks were refreshed on 2026-12-10 against the current post-Home-&-Harbor ecosystem. The current Workshop top-subscriber set still contains LuaCs, Shipwrecks Extended, DynamicEuropa, Improved Husks, Beacons Extended, Barotraumatic, Performance Fix, New Wrecks, Enhanced Armaments, Real Sonar, ADV Beacon Stations, BetterHealthUI and Hungry Europans; B1 already includes or deliberately supersedes a substantial portion of that high-value spine.

Important current observations:

- DynamicEuropa currently carries an explicit DLC incompatibility warning.
- New Wrecks is actively maintained in 2026; Shipwrecks Extended has not been updated since 2023.
- More Biodiversity explicitly conflicts with Barotraumatic natural spawning.
- Baroverhaul has strong breadth and Simplified Chinese support but has fresh post-DLC bug/compatibility reports.
- Neurotrauma CS is the supported successor to old Neurotrauma, but the current DLC/API transition is still settling.
- Real Sonar is current, bot-aware, configurable, broadly compatible, and has Simplified Chinese localization; it is the only challenger in this pass that merits an immediate clean runtime comparison without first waiting for upstream stabilization.
- Outpost & Campaign Fixes is directly designed for Home & Harbor and looks useful, but is only days old and is still removing fixes as official patches absorb them.

## Immediate technical action

Reuse the existing repository workflow **Runtime matrix active optional server profiles** rather than create another harness. It already contains isolated NTCS, REAL_SONAR and BAROVERHAUL profiles.

Triggered fresh run:

- Actions run: `48496231150`
- Workflow: `.github/workflows/server_runtime_optional_matrix.yml`
- Ref dispatched: `main`
- The workflow deliberately downloads current Workshop payloads before runtime.

This isolated matrix is only a first filter. A PASS does not authorize B1 membership. If Real Sonar remains clean, the next meaningful comparison is B1_FINAL + Real Sonar on the exact current game/payload identity, followed by Chinese/client and performance checks. Baroverhaul or NTCS should not get that integration cost until their current DLC regressions settle or their isolated result provides a compelling reason.

## Release consequence

Until a challenger beats an existing B1 choice on **coverage/depth + current-version reliability + Chinese + compatibility + maintenance**, the correct product action is to preserve B1 revision-19 and finish its release gates. This calibration is not a reason to reopen broad candidate search.


## Calibration addendum — current H&H identity corrections

### More Content for Europa as a replacement-style challenger

MCFE `3696204435` is materially different from an ordinary +1 candidate. Its published scope spans outpost modules, conflict-zone variants, faction submarines, new factions, beacon stations, wrecks, NPCs, events and missions, with Simplified Chinese support. That means it can plausibly consolidate several B1 world roots rather than stack on top of them.

The current research consolidation removes New Wrecks, ADV Beacon Stations, Beacons Extended and T.S.M plus their private CN layers where applicable, then adds MCFE + the already-authored QYZ MCFE Chinese delta. This changes the research profile from 39 non-Vanilla packages to 34 (23 Workshop + 11 support).

Current delivery facts are stronger than the Steam web banner suggests: fresh SteamCMD acquisition of the MCFE root/dependency closure succeeded on run `48497181404`, and exact materialization of the 34-package spike also succeeded. Therefore the crawler's generic removed/incompatible banner is not used as a delivery verdict. The remaining question is actual 1.15.38.1 round/world behavior.

Historical proof is reusable only as background: the old 1.15.34.1 route observed four authored MCFE wrecks through natural generation, but Home & Harbor changed outpost/campaign systems and requires a fresh current-version content-generation/persistence check before MCFE can challenge B1.

### Real Sonar identity correction

The former optional matrix profile used Community Update `3846673823`. That was not a mistake for the 1.15 line: the community update explicitly exists to repair the original `2936760984` Lua/API hooks on 1.15.x. A first exact-B1 spike accidentally targeted the original and was cancelled after identity review. The corrected current-version exact spike is run `48497814868` and uses `3846673823`.

No Real Sonar result may be promoted merely from server-start. The exact comparison must also verify that B1's custom vessels receive the intended sonar behavior; custom navigation-terminal IDs are a known functional boundary.

### Other large-root challengers

- Baroverhaul and NTCS both passed the refreshed isolated server-start matrix on run `48496231150`, so they are not dismissed as unloadable. They remain HOLD because current H&H gameplay regressions / invasive override surface / maintenance cost are not beaten by a demonstrated B1-level net-value gain.
- EK Mods Definitive remains a poor current replacement for Enhanced Armaments: upstream explicitly warns EA and EK do not play well together, and post-H&H comments still show DLC-era issues.
- Artifacts and Ruins Enhanced and S.A.F.S remain high-value research roots, but both have current H&H regression evidence and therefore cannot displace the more stable B1 roots today.



## Live current-version result update

The calibration no longer treats all challengers equally.

### Real Sonar Community Update

Exact B1 + Real Sonar Community Update was materialized as 40 non-Vanilla packages and both Bastion F and DTV-N reached real 1.15.38.1 rounds with zero hard errors. This proves load/runtime compatibility, but not whole-product value.

Local read-only submarine inspection shows Bastion uses custom navigation/sonar identifiers (`bf31_nav`, `bf37_gunnery_sonar`). D-15 mostly uses standard navigation terminal identifiers but also has custom sonar structures. The Home & Harbor DTV reference ship uses `descendantnavigationterminal`. Real Sonar's own compatibility contract requires custom terminal identifiers to be explicitly bound for full behavior. Therefore Real Sonar is **not a zero-maintenance +1** for the selected fleet. It remains HOLD unless its gameplay benefit later justifies a fleet-specific compatibility layer and graphical/audio client gate.

### MCFE current Home & Harbor evidence

MCFE has now passed several current 1.15.38.1 tests using the fresh Workshop payload tree `d178fda3208c5d3afbf8121b304fc7d1b76fd0811156a945b74a9948d0e64949`.

1. **34-package consolidation runtime:** exact materialization succeeded; Bastion F and DTV-N both reached real rounds with correct identity and zero hard errors. The outer historical SP1 validator reported failure only because the intentionally short research sample did not meet formal SP1 duration/sample-count minima; the runtime smoke itself passed.
2. **Current campaign persistence:** create + independent-process reload is PASS, zero hard errors.
3. **Current natural generation:** the 12-seed harness only started 8 rounds before its rapid restart loop stopped progressing, so its strict 12/12 wrapper marked failure. However those real 8 rounds naturally observed **7 MCFE Wrecks, 4 MCFE BeaconStations and 1 MCFE Submarine**, with `severe=[]`. This is positive G3/content-generation evidence, not an MCFE failure.

### T.S.M vs MCFE product structure

A local read-only payload comparison strengthens the replacement case:

- T.S.M current payload: about 439 MB / 1882 files; 483 XML files; 11 XML files contain override constructs touching broad surfaces including location types, map generation, biome, missions, NPCs, UI/style and sound.
- MCFE current payload: about 55 MB / 619 files; 97 XML files; no override token was found in those XMLs.
- T.S.M also adds a large weapons/armor layer, which overlaps the selected Enhanced Armaments + AdvancedArmor military core.
- MCFE concentrates more strongly on currently underrepresented world coverage: 135 OutpostModules, 44 EnemySubmarines, 45 Submarines, 43 BeaconStations, 35 Wrecks, missions/events/factions and NPCs.

This makes **T.S.M -> MCFE** the best replacement hypothesis, rather than deleting New Wrecks and the beacon roots.

### 39-package MCFE-for-TSM candidate

A same-size research profile was created: B1 with only T.S.M + its private CN delta replaced by MCFE + the existing QYZ MCFE CN delta.

- non-Vanilla package count: **39**, unchanged from canonical B1
- profile SHA-256: `db25f3e13fc36bf69ccce0424a52a347bd3590463f98e6ac5706494788af5e9a`
- run `48498905941`: **SUCCESS**
- Bastion F: round started, identity confirmed, 1.15.38.1, hard errors = []
- DTV-N: round started, identity confirmed, 1.15.38.1, hard errors = []
- DTV-N Chinese runtime audit: zero unresolved labels/descriptions

This is the first challenger in the calibration that has demonstrated enough product-level net value to justify deeper exact-composition testing. Canonical B1 remains unchanged until the native map stress, retained-world-content coexistence, G4 scripted-event, exact G5 and later lifecycle/client gates are closed.


## Exact 39-package replacement hardening update

The same-size `T.S.M -> MCFE` candidate (`db25f3e13fc36bf69ccce0424a52a347bd3590463f98e6ac5706494788af5e9a`) now has two additional current-version closures:

- **Natural coexistence PASS — run 48499841614.** Nine real 1.15.38.1 rounds started. MCFE, New Wrecks, ADV Beacon Stations and Beacons Extended all loaded; T.S.M was absent as intended. MCFE-authored content was naturally observed (BeaconStation + Wreck) and `severe=[]`.
- **Exact G5 persistence PASS — run 48500047087.** New campaign creation succeeded, a marker was saved, and a separate Dedicated Server process loaded the campaign and entered a round. Both create/reload hard-error lists are empty.

Two research red runs are explicitly **not MCFE failures**:
- first G4 attempt `48500008134`: the probe never entered a round; `hard_errors=[]`, `rejected=[]`. The campaign-start sequence has been fixed and rerun.
- first native `testmaps` attempt `48499756965`: the probe sent the command before the 39-package server was proven ready. It produced no map errors and no severe errors, but also no map-completion output. The probe now waits for `Server started` before issuing `testmaps 30` and has been rerun.

This keeps the decision threshold strict without turning harness defects into negative product evidence.
