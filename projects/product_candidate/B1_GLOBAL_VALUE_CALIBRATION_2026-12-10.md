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
| Real Sonar | **Strongest clean challenger**: mature sonar gameplay overhaul, bot support, Chinese, broad compatibility | TARGETED_COMPARE | Updated 2026-12-03 and technically attractive. It does not replace a whole B1 domain, so a net add must prove that the gameplay gain justifies another client/Lua surface. |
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
