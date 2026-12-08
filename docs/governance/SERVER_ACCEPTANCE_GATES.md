# Dedicated-server acceptance gates

This is the repository-wide server-side acceptance contract for Barotrauma 1.15.34.1 candidates and exact composed profiles. It does **not** replace Windows graphical-client acceptance.

## Gate chain

| Gate | Name | Minimum evidence |
|---|---|---|
| G0 | Package / identity | Exact Workshop/support payload identified; required-item closure resolved; version/hash recorded. |
| G1 | Load / compile | Dedicated server loads the exact profile with no material package/XML/Lua/C#/Harmony/fatal error. |
| G2 | Real round start | A real game round reaches `Round started`; lobby/startup alone is insufficient. |
| G3 | Real content | The candidate's claimed content is actually instantiated by a normal or deliberately scoped game path: vessel, item, monster, mission, event, wreck, beacon, etc. Static prefab presence is insufficient. |
| G4 | Core behavior | For behavior-bearing mods, the claimed behavior actually occurs and state advances. Examples: AI action, mission state, event transition, weapon/system logic. |
| G5 | Campaign persistence | Create/load campaign -> run -> save -> clean exit -> second process reopens the same archived save with expected world/vessel/mod state. |
| G6 | Station transition | **Required for campaign/world/mission/hostile/vessel promotion.** Depart station -> travel round -> arrive/dock at next station -> save -> depart again -> next travel round starts. Release-candidate profiles should prefer two consecutive transitions: A->B and B->C. |
| G7 | Lifecycle / stability | Repeated StartRound/EndRound/load cycles, responsive process barriers, no new material errors, no obvious runaway memory/task/thread state. High-risk mods need longer or multiplayer-specific probes. |
| G8 | Exact final composition | Re-run the required gates in the exact candidate composition: exact Workshop/support payloads, order, dependency closure and profile hash. Near-equivalent historical profiles do not transfer READY status. |

## G6 station-transition receipt

A passing receipt must record, at minimum:

- exact profile/content hash and game version;
- origin and destination campaign locations;
- departure reached a real travel `Round started`;
- arrival/end-round completed without material error;
- destination station/campaign location is correct;
- active vessel identity remains correct when applicable;
- campaign save succeeds after arrival;
- a second process can reload the same save;
- the reloaded campaign can depart again and reach the next real `Round started`;
- mission/economy/reputation/inventory state relevant to the candidate is not silently lost;
- no infinite transition, duplicate registration, repeated settlement or round-end exception is observed.

For world, mission, hostile and vessel candidates, a missing G6 is a blocker for new default promotion. Existing B0 is not retroactively called failed; it is marked as a baseline with G6 pending until requalified.

## G6 validity constraints

A G6 receipt must exercise the campaign's real progression branch, not merely stop and reload a dedicated server.

- At the moment the travel-level transition is committed, at least one connected client must be in-game with a live character. A zero-client `end` / save / reload sequence is valid G5 evidence but **cannot** close G6.
- A protocol client is acceptable when it reaches the normal server `InGame` state and the receipt proves the campaign location actually changes.
- A headless protocol client is not required to emulate the graphical character-selection UI. If the server does not naturally assign it a character, the controlled harness may spawn a clearly named human witness inside the player submarine and bind it with the server's own `setclientcharacter` command. `clientlist` is retained as a best-effort diagnostic, but the authoritative proof is the resulting campaign save: on the pinned game version, the real `DoLevelTransition` success branch advances/saves `currentlocation` only when an `InGame` connected client owns a live Character. Therefore a controlled witness is accepted only when A→B (and then B→C) is observed in the actual saved campaign state. This controlled witness closes only the G6 server transition precondition; it is **not** evidence for natural client spawn, client UI, player input, ClientGate, AI quality, or long-play ergonomics.
- CI may use `teleportsub endoutpost` as **controlled traversal acceleration** when an end outpost exists, or `teleportsub end` when the selected destination has no end outpost. These commands may only move/dock the real main submarine at the production level endpoint; they must not synthesize campaign completion. Acceptance still requires that the travel round really started, a live client was present, the normal campaign updater changed the location, the resulting save was reopened by a second process, and the next departure really started. The receipt must record which acceleration mode was used.
- Controlled traversal does not prove long-duration travel stability or rendering/FPS; those remain G7 / ClientGate concerns.
- Merely seeing `Round ended`, `Campaign saved` or a second `Round started` without a changed campaign location is insufficient.
- The dedicated-server console commands `end` / `endround` / `endgame` are **not** valid G6 transition drivers: they call `GameServer.EndGame` with no campaign transition and therefore can only contribute to lifecycle/G5 evidence.
- Controlled automation may drive an outpost departure with the same production `ManageRound(end=false, continueCampaign=false)` client request used by the real game UI, after granting only the permissions needed for that test client. On a travel level, no synthetic end command is allowed: after reaching the real endpoint (and docking when an end outpost exists), the server's normal `MultiPlayerCampaign.UpdateGameModeSpecific` must observe the real transition condition and call `LoadNewLevel()` itself.


The reusable cloud harness is `scripts/probe_station_transition_g6.py`; its control workflow is `.github/workflows/g6_station_transition_smoke.yml`.

## Applicability

- **Vessels:** G0,G1,G2,G3,G5,G6,G7,G8. G4 is required when the vessel ships custom automation/AI/mission behavior.
- **World / exploration:** G0,G1,G2,G3,G5,G6,G7,G8; G4 when active mechanics are claimed.
- **Hostile / mission / AI:** G0-G8, including G4.
- **Military / campaign equipment:** G0,G1,G2,G3,G5,G6,G7,G8 when economy/shops/manufacturing or campaign state is affected; narrow stateless items may mark G6 NOT_REQUIRED with rationale.
- **Performance / infrastructure:** G0,G1,G2,G6,G7,G8 for campaign-facing defaults; add fixed-seed semantics, exception cleanup, multiplayer or resource probes where relevant.
- **QOL / UI / localization:** server gates only cover package/runtime safety. Visible UI, input, rendering and language quality require ClientGate; G5/G6 may be NOT_REQUIRED for truly stateless UI.
- **Subscription-only dependency:** normally G0 only.
- **Private support:** G0,G1,G2,G8 unless it has gameplay behavior.

## Evidence states

Registry gate cells use:

- `PASS_EXACT`: the exact item/profile/hash directly passed.
- `PASS_PROFILE`: the item was present in a passing exact profile, but the gate does not prove its feature semantics independently.
- `NOT_REQUIRED`: deliberately inapplicable, with rationale in Blocker/Evidence.
- `PENDING`: explicitly required but not yet run.
- `STALE`: evidence exists but payload/profile hash no longer matches.
- `BLOCKED`: attempted and blocked by a known issue.
- `NOT_PROVEN`: a broader profile ran, but the claimed feature itself was not observed.
- `UNKNOWN`: historical evidence has not yet been imported into the global registry.

`UNKNOWN` is **not** equivalent to “untested”; many historical route branches contain evidence that still needs registry import.

## Promotion rule

A row may use `PromotionState=PROMOTE` only when every gate named in `RequiredServerGates` is `PASS_EXACT`, `PASS_PROFILE` or `NOT_REQUIRED`, with the latter justified. If `ClientRequired=YES`, `ClientGate` must also pass before final default release.

Workshop/payload drift invalidates only the evidence whose identity assumptions changed. Do not restart all research automatically: classify the drift, mark affected gates STALE, and rerun the smallest sufficient subset.

Machine validation: `python scripts/validate_global_mod_registry.py`.
