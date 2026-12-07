# Cloud validation ledger V1

## Completed successfully

| Run | Workflow | Result | Main evidence |
| --- | --- | --- | --- |
| 47874594044 | World ecology static audit v2 | SUCCESS | 22/22 packages downloaded; true Override roots + semantic top-level collisions |
| 47875635837 | World ecology candidate wave 2 | SUCCESS | 26/26 second-wave packages |
| 47876026333 | World collision semantics probe | SUCCESS | exact New Wrecks/M&S, New Wrecks/Derelicts, DE/Frith and More-* collision definitions |
| 47876336199 | World shortlist cross-stack audit | SUCCESS | baseline + EA + additive wreck/beacon shortlist; only NW↔M&S docking overlap |
| 47877458330 | World bridge comparison | SUCCESS | EA-DE, DE-SFB, Baroverhaul-DE and DE mission-offer alternatives compared from actual package trees |
| 47877574827 | World ecology candidate wave 3 | SUCCESS | 19/19 third-wave packages |
| 47878924226 | Europa Ember cross-stack audit | SUCCESS | 450-file Ember manifest + initial top-level cross-stack scan |
| 47879489801 | Europa Ember deep semantic probe | SUCCESS | intentionally broad reference-sensitive scan; exposed need for reference-safe V2 |

## Runtime infrastructure attempts

| Run | Result | Interpretation |
| --- | --- | --- |
| 47876797969 | FAILURE | SteamCMD dedicated-server install failed at `Missing configuration` before any mod load; not a mod compatibility failure |
| 47877189294 | CANCELLED | bounded replacement had a long-running server install step; cancelled to avoid indefinite runner consumption |
| 47879197278 | IN PROGRESS at ledger write | third version: Ubuntu 24.04, app-info refresh, per-attempt hard timeout, max 3 attempts |

## Queued at ledger write

- 47880075554 — Europa Ember reference-safe outermost-definition overlap V2.
- World profile lint — dependency closure / mutual-exclusion check for repository profiles.

## Interpretation rules

- A stale `gameversion` attribute is evidence, not an automatic rejection. Current Workshop maintenance and actual file/runtime behavior can supersede stale metadata.
- Static identifier cleanliness is necessary but not sufficient for MAIN. Lua/C# lifecycle, campaign generation and performance can still fail.
- Infrastructure failures before the game executable loads are never classified as mod failures.
- Runtime validation of New Wrecks + M&S without an actual LuaCs-enabled game/server is only a content-package startup check, not proof of Lua gameplay behavior.
- DynamicEuropa and More Content for Europa retain current DLC gates even if static XML is clean.
