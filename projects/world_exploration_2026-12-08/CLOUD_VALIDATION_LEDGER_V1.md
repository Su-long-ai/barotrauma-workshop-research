# Cloud validation ledger V2

Target: Barotrauma 1.15.34.1.

## Completed semantic / package validation

| Run | Workflow | Result | Main evidence |
| --- | --- | --- | --- |
| 47874594044 | World ecology static audit v2 | SUCCESS | 22/22 primary packages; true Override roots + semantic top-level collisions |
| 47875635837 | Candidate wave 2 | SUCCESS | 26/26 second-wave packages |
| 47876026333 | Collision semantics | SUCCESS | exact New Wrecks/M&S, New Wrecks/Derelicts, DE/Frith and More-* definitions |
| 47876336199 | Shortlist cross-stack | SUCCESS | only New Wrecks↔M&S intended docking overlap in shortlist |
| 47877458330 | DE bridge comparison | SUCCESS | EA-DE / DE-SFB / Baroverhaul-DE / mission-offer alternatives |
| 47877574827 | Candidate wave 3 | SUCCESS | 19/19 third-wave packages |
| 47878924226 | Europa Ember cross-stack | SUCCESS | 450-file Ember package and cross-stack scan |
| 47879489801 | Ember broad semantic probe | SUCCESS | exposed nested-reference overcount; diagnostic only |
| 47880075554 | Ember outermost-definition V2 | SUCCESS | real Ember collision surface: 9 unique identifiers |
| 47882752262 | World profile lint | SUCCESS | dependency closure / exclusions after MAIN V3 + lab profiles |
| 47880979707 | Ruin fallback audit | SUCCESS | 6/6 fallback packages; no safe modern ARE substitute |
| 47883318562 | DE × T.S.M support audit | SUCCESS | T.S.M-compatible/generic abandoned-site variants compared |

## Runtime architecture diagnostics

| Run | Classification | Meaning |
| --- | --- | --- |
| 47876797969 | INFRA_FAILURE | Linux SteamCMD server install hit Missing configuration before any mod load |
| 47877189294 | INFRA_CANCELLED | Linux server-install retry remained stuck; no mod judgement |
| 47879197278 | INFRA_CANCELLED | bounded Linux retry still failed to provide a useful current runtime |
| 47882140919 | INVALID_RUNTIME | preloaded Docker image was Barotrauma server 1.7.7.0, not target 1.15.34.1 |
| 47882993608 | INVALID_RUNTIME_FOR_MOD_JUDGEMENT | proved current Windows server 1.15.34.1 availability, but then used obsolete pre-Companion LuaCs binary overwrite |
| 47883996299 | INFRA_FAILURE | SteamCMD cold-cache server install failed before current plugin runtime |
| 47884323211 | SUPERSEDED | first hybrid run used slow Windows SteamCMD Workshop path and was cancelled |
| 47884668833 | **VALID STARTUP EVIDENCE** | current server + current Workshop LuaCs plugin + MAIN V3 + New Wrecks/M&S all loaded and started |

## Authoritative current runtime result — 47884668833

Server:
- Barotrauma Dedicated Server **1.15.34.1**
- release/dlc revision `1db88e75e2`

LuaCs Workshop plugin:
- id 2559634234
- modversion **1.0.122**
- gameversion **1.15.34.1**
- `PluginInfo` architecture
- server log: `LuaCsForBarotraumaPluginServer ... loaded`
- LuaCs running state entered; CSharp enabled; Lua sandbox enabled

MAIN V3:
- `Server started`
- severe startup/content errors: **0**
- T.S.M assembly/plugins/Lua executed

MAIN V3 + New Wrecks + Movable and Sellable Wrecks:
- `Server started`
- severe startup/content errors: **0**
- M&S assembly compiled
- `movablewrecks.lua` executed
- `sellablewrecks.lua` executed
- `unlockedwrecks.lua` executed

Tier consequence:
- New Wrecks dependency closure promoted from MAIN_CANDIDATE to **MAIN_TRIAL**.

## Remaining campaign-functional gate

Runtime startup is not the same as complete campaign validation. Still exercise:
- wreck generation;
- ordinary and Thalamus wreck behavior;
- move/recovery/sale;
- level transition;
- save/reload.

See `RUNTIME_VALIDATION_V2.md` and `CURRENT_RUNTIME_ARCHITECTURE_V2.md`.
