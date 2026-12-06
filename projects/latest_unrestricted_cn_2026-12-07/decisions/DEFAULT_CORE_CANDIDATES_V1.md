# Default core candidates V1 — Barotrauma 1.15.34.1 / Chinese-first

Date: 2026-12-07

This is the first manually-cleaned default stack candidate. It is intentionally smaller than the 233-item shortlist. Strong mods that are not here are **not rejected**; they are kept in optional profiles when they change theme, difficulty, medical/combat model, ship choice, client visuals, or performance tradeoffs.

## A. Foundation / conservative performance

| ID | Mod | State | Notes |
|---|---|---|---|
| 2559634234 | LuaCsForBarotrauma | ENABLE | Current Companion-era plugin foundation for selected C#/Lua mods. |
| 3621263586 | Shadow Culling | ENABLE | Current low-text rendering optimization; migrated to the built-in plugin era. |
| 3623124595 | Enhanced Loading | ENABLE_TEST | Current loading/campaign-transition optimization; keep unless smoke test shows interaction issues. |
| 3848036735 | Rebound Guard | ENABLE_TEST | Preferred conservative performance candidate: author advertises behavior-equivalent optimization without reducing tick rate/precision or cutting vanilla features. |

Not default:
- 3617551399 EntityDisableDistance → server-performance profile; pauses distant entity updates and can alter difficulty/compatibility.
- 2954718814 remove particles → visual-performance profile; trades visuals for FPS.
- 3299673932 Fast Forward → single-player utility only.
- 3618710101 PerformanceEnhancement / 3629459376 ProjectEP → performance alternatives for benchmarking, not stacked blindly.
- old Performance Fix → troubleshooting/history only.

## B. Chinese/QOL

| ID | Mod | State | Notes |
|---|---|---|---|
| 2811300302 | BetterFabricatorUI | ENABLE | Mature QOL; current and Chinese-friendly. |
| 3702794488 | Improved Quick Interactions | ENABLE_TEST | Current replacement for old Quick Interactions, supports EA/EK/TSM and modded workstations; LuaCs required. |
| 2965506707 | 中文优化-[Optimized for Simplified Chinese] | ENABLE_TEST | Chinese-base text cleanup used by current Chinese collections; verify it does not override newer DLC strings incorrectly. |
| 3783463427 | 显示物品属性 | ENABLE_TEST | Chinese-first candidate instead of forcing English More Informative Descriptions; verify exact overlap/feature parity locally. |

Optional, not default:
- 3231293294 BetterHealthUI (Rework) + 3638836658 CN Patch → CLIENT_UI_PROFILE. Current root supports 1.15/NTCS, but recent stable-version reports still show errors/edge cases. Chinese patch load order is root then patch.
- 3574799606 More Orders → CREW_QOL_PROFILE. Useful but C# multiplayer reliability is not strong enough for universal default.
- 3839021763 PossessAI多人模式自由切人 → CREW_CONTROL_PROFILE.
- 3828455887 Abyss FM → AUDIO_TOOL_PROFILE.
- 3647060108 More Informative Descriptions → replace/compare against Chinese-first item-property viewer before using.

## C. World / missions / exploration

| ID | Mod | State | Notes |
|---|---|---|---|
| 2852411866 | T.S.M MISSIONS - 问君此去几时还 | ENABLE_TEST | Large world/mission content, native Simplified Chinese; runtime-test with the exact final event stack. |
| 2518816103 | Barotraumatic | ENABLE_TEST | Major current creature/event/mission expansion. Bind a current Chinese patch; do not install the old separate Creature Pack because it is integrated. |
| 3218219821 | Artifacts and Ruins Enhanced | ENABLE_TEST | Strong exploration/ruin expansion; root credits Simplified Chinese. |
| 2772926011 | Movable and Sellable Wrecks | ENABLE_TEST | High-value wreck gameplay utility; current. |
| 2544952900 | ADV Beacon Stations | WORLD_ROUTE_A_TEST | 54 additive beacon stations, updated in 2026. |
| 2389600483 | Beacons Extended | WORLD_ROUTE_B_TEST | 56 additive beacon stations, older base but still highly used; compare runtime/content quality before choosing one default. |

Beacon decision:
- Do **not** enable both by default until duplicate-name/quality/runtime comparison is complete.
- ADV is newer-maintained in this scan; Beacons Extended has slightly more stations and very large adoption but more current comments about edge cases with realistic sonar/pumps.

## D. Default weapon route

### Route A — Enhanced Armaments
| ID | Mod | State |
|---|---|---|
| 2764968387 | Enhanced Armaments | ENABLE_TEST |

Chinese binding:
- **Do not use 2856700611** as baseline. It has not been updated since 2024 and current comments report broken ammo/weapons after EA changes.
- Current 2026 candidates include 3733675431 and 3736991687; both remain under exact text-coverage verification.
- Do **not** use the broad 2861028841 translation aggregate as a selective EA patch in the default pack because it declares many unrelated gameplay mods as Steam Required Items and would contaminate a clean collection subscription.

Optional EA expansions:
- Fuel for the Fire and its compatibility patches stay outside the initial default until core EA is smoke-tested.

Alternative weapon profiles retained in the same collection:
- EK Definitive: 3454053631
- EK Remastered modular route: 2995424153 / 3000949045 / 3008781099 / Dockyard current branch
- Combat Overhaul Legacy: 3028141718

These are alternatives, not “worse mods”.

## E. Overhaul / medical / AI / sonar profiles

- **Baroverhaul 3279470465** + Simplified Chinese 3272104490 → OVERHAUL_PROFILE_TEST. Its author explicitly states compatibility with Barotraumatic and Neurotrauma, but it changes enough talents/items/events/factions that it should prove itself against the base default stack before becoming mandatory.
- **Neurotrauma CS 3744761298** → MEDICAL_PROFILE. Old Lua Neurotrauma is excluded as superseded.
- **Advanced AI 3822006749** → AI_PROFILE_HOLD_CN. Technically excellent/current and explicitly integrates with EA + NTCS, but current Chinese coverage is not yet verified for its 3.5.x / 1.15.34.1 branch.
- **Real Sonar Community Update 3846673823** → SONAR_ROUTE_A_TEST, never with original Real Sonar.
- **Tactical Sonar 3755729681** + current Chinese patch → SONAR_ROUTE_B_TEST.
- **Barotrauma 3D 3847199015** + 3850639038 CN → CLIENT_3D_PROFILE.
- **Soundproof Walls 2.0 3153737715** → AUDIO_PROFILE.
- **DynamicEuropa 2532991202** → NO_DLC_PROFILE_ONLY until its current author warning says Home & Harbor compatibility is restored.

## F. Thematic / ship modules

Crossovers, anime/character packs, custom submarines, visual reskins, special jobs and standalone theme packs remain in the collection as opt-in modules. They are not deleted for being niche; they are simply not all enabled simultaneously in the neutral default because doing so would create thematic and mechanical soup.

## Current blockers before calling this a default release

1. Pick current EA Simplified Chinese package.
2. Choose ADV Beacon Stations vs Beacons Extended.
3. Finish exact overlap audit for T.S.M + Barotraumatic + Artifacts/Ruins + wreck/beacon content.
4. Produce exact load order.
5. Local smoke test on Windows once the Local Operator tunnel reconnects.
