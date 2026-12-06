# Collection architecture v0 — latest / Chinese-first

This is a working decision layer, not the final load order.

## Design

Use one Steam collection with explicit enable profiles:

1. **Default rich campaign** — broad content, current-version first, Chinese-usable, avoids mutually exclusive overhaul stacks.
2. **Weapon alternatives** — Enhanced Armaments route vs EK route vs Combat Overhaul Legacy route.
3. **Deep medical** — Neurotrauma CS and its current C# add-ons + current Simplified Chinese support.
4. **Advanced AI** — Kubek Advanced AI only after current Chinese usability is resolved or accepted as settings-English.
5. **Immersion / client visuals** — Barotrauma 3D, Soundproof Walls, sonar alternatives; opt-in because they are invasive/client-specific.
6. **No-DLC world alternate** — DynamicEuropa remains outside the Home & Harbor default until its author removes the explicit DLC incompatibility warning.

## Current default-core candidates

These are not yet final until page audit/runtime smoke test.

| ID | Mod | Working status | Why |
|---|---|---|---|
| 2559634234 | LuaCsForBarotrauma | FOUNDATION | Current Companion-era plugin dependency for selected C# mods |
| 3621263586 | Shadow Culling | CORE_CANDIDATE | Current client performance optimization, low visible text |
| 3623124595 | Enhanced Loading | CORE_CANDIDATE | Current loading/campaign transition optimization; verify latest page requirements |
| 2811300302 | BetterFabricatorUI | CORE_CANDIDATE | Mature QOL, current update, Chinese evidence |
| 2852411866 | T.S.M MISSIONS | CORE_CANDIDATE | Large mission/world content; native Simplified Chinese |
| 2518816103 | Barotraumatic | CORE_CANDIDATE | Large creature/event/mission expansion; current and has current CN options |
| 2544952900 | ADV Beacon Stations | CORE_CANDIDATE | Large beacon variety, additive world content; language burden appears low |
| 2772926011 | Movable and Sellable Wrecks | CORE_CANDIDATE | High-value wreck gameplay utility; current |
| 3218219821 | Artifacts and Ruins Enhanced | CORE_CANDIDATE | World/exploration expansion; CN patch candidate |
| 2764968387 | Enhanced Armaments | WEAPON_ROUTE_A | Strong current ecosystem and current Chinese patch choices |
| 3279470465 | Baroverhaul | OVERHAUL_CANDIDATE | Current, large content/talent/faction expansion; needs overlap audit before default |
| 2518816103 | Barotraumatic | OVERHAUL_COMPAT_TEST | Known to coexist with many major systems but still runtime-test with chosen stack |

## Alternatives / opt-in

| ID | Mod | Working status | Constraint |
|---|---|---|---|
| 3454053631 | EK Mods - Definitive Edition | WEAPON_ROUTE_B | Do not stack with other EK versions; poor balance interaction with EA |
| 2995424153 | EK Armory Remastered | WEAPON_ROUTE_C | Remastered route; do not mix with Definitive |
| 3000949045 | EK Gunnery Remastered | WEAPON_ROUTE_C | Has strong Simplified Chinese support; evaluate as EA alternative |
| 3008781099 | EK Utilities Remastered | WEAPON_ROUTE_C | Current and Chinese-friendly |
| 3028141718 | Combat Overhaul Legacy | WEAPON_ROUTE_D | Active despite name; current CN exists; treat as alternative combat system |
| 3744761298 | Neurotrauma CS | MEDICAL_PROFILE | Current official successor to old Neurotrauma; large gameplay change |
| 3822006749 | Advanced AI - Smarter Bots | AI_PROFILE_HOLD_CN | Current 3.5.x / 1.15.34.1 but linked Chinese patch is stale 3.2.10/1.13.5 |
| 3847199015 | Barotrauma 3D | CLIENT_VISUAL_PROFILE | Current built-in plugin; Windows/client-heavy; current CN patch exists |
| 3153737715 | Soundproof Walls 2.0 | AUDIO_PROFILE | Large audio experience change, all-client implications |
| 3846673823 | Real Sonar (Community Update) | SONAR_ROUTE_A | Companion-era community port; verify 1.15.34.1 |
| 3755729681 | Tactical Sonar [beta] | SONAR_ROUTE_B | Current beta with current CN patch |
| 2532991202 | DynamicEuropa | NO_DLC_ALTERNATE | Current page/live metadata still warns not DLC-compatible |

## Explicitly superseded / avoid as baseline

- Old Lua Neurotrauma: superseded by Neurotrauma CS.
- Old standalone EA Chinese patches from 2023/2024 when current 2026 patches exist.
- Old Kubek 3.2.10 / Barotrauma 1.13.5 Chinese patch as evidence of current Chinese coverage.
- Performance Fix as automatic baseline: keep only as profiling/troubleshooting option; current game has absorbed many of its historical gains.
- Do not subscribe every “required item” of a translation aggregation pack blindly; some translation packs intentionally list many unrelated supported mods.

## Next gates

- Finish page-level audit of the 233 shortlist.
- Resolve exact Simplified Chinese package per selected root.
- Build explicit conflict/overlap graph.
- Choose weapon route for default; retain other strong routes in the same collection as disabled alternatives.
- Produce load order and local smoke-test plan.
