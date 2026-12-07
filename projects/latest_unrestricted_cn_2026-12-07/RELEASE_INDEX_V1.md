# QYZ Barotrauma latest-version Chinese collection — Release Index V1

Updated: 2026-12-07 15:18 +08:00  
Target game: **Barotrauma 1.15.34.1**  
Language: **Simplified Chinese first**

## What to play now

### 1. NEUTRAL — recommended default

Status: **FORMAL PASS**

- 15 Workshop + 2 QYZ local Chinese packages;
- new campaign creation PASS;
- playable scene/movement PASS;
- Simplified Chinese gameplay/UI/NPC evidence PASS;
- save, exit, restart, reload PASS;
- latest accepted smoke: 0 material errors.

Use this for a normal long campaign.

### 2. BETTER_HEALTH_UI — recommended UI variant

Status: **FORMAL PASS**

NEUTRAL base plus BetterHealthUI route and Chinese support. Health UI/settings rendering, accepted save load, restart/reload and final logs passed.

### 3. BAROTRAUMA_3D — optional 3D route

Status: **FORMAL PASS**

First-/third-person 3D gameplay works. The upstream assembly duplicate-type issue is handled by the repository's reproducible hash-gated patch; activation verifies/applies it automatically. Full route passed with 0 material errors.

## Near-complete, not release-blocking

### KUBEK

Status: **CLIENT REGRESSION PENDING**

- current root: 3.5.2;
- XML Chinese closure: 309/309;
- direct UI display patch: 253/253 known render occurrences;
- display-only, logic changes: 0;
- exact profile content is present;
- activation dry-run PASS.

One foreground regression remains before formal PASS. The core release does not wait for it.

### REAL_SONAR

Status: **CLIENT SMOKE PENDING**

- current root: 2.4.0 / gameversion 1.15.34.1;
- profile content present;
- Simplified Chinese text parity: 123/123;
- missing keys: 0;
- placeholder mismatches: 0;
- Simplified Chinese NPC conversation file included upstream.

Only a short client smoke remains.

## Deferred from first release

These profiles remain preserved for later work but are not required for the first usable release:

- TACTICAL_SONAR
- NTCS_ISOLATED
- EK_REMASTERED
- VWO_ISOLATED
- BAROVERHAUL_ISOLATED
- COL_ISOLATED

Do not reopen broad discovery or require 11/11 client acceptance before using the collection.

## Switching profiles

Close Barotrauma before switching.

```powershell
# Default
.\scripts\activate_active_profile_windows.ps1 -ProfileKey NEUTRAL

# Better health UI
.\scripts\activate_active_profile_windows.ps1 -ProfileKey BETTER_HEALTH_UI

# 3D
.\scripts\activate_active_profile_windows.ps1 -ProfileKey BAROTRAUMA_3D
```

`-DryRun` validates a route without changing `config_player.xml`.

Rollback/install tooling remains available:
- `scripts/install_active_profile_windows.ps1`
- `scripts/rollback_last_profile_windows.ps1`

## Acceptance evidence

Formal client PASS artifacts:
- `client_acceptance/NEUTRAL_V4_CLIENT_ACCEPTANCE_V1.md`
- `client_acceptance/BETTER_HEALTH_UI_V4_CLIENT_ACCEPTANCE_V1.md`
- `client_acceptance/BAROTRAUMA_3D_V4_CLIENT_ACCEPTANCE_V1.md`

Current optional-route checkpoints:
- `client_acceptance/KUBEK_V4_PROGRESS.md`
- `client_acceptance/REAL_SONAR_V4_PROGRESS.md`

Scope decision:
- `decisions/DELIVERY_SCOPE_REDUCTION_V1.md`

## Steam Workshop

The private first-release collection is now created and verified: [QYZ Barotrauma 中文战役合集 V1](https://steamcommunity.com/sharedfiles/filedetails/?id=3852298337), 17 items (15 NEUTRAL Workshop items + 2 QYZ translation add-ons). QYZ Barotraumatic CN (`3852297547`) and QYZ Enhanced Armaments CN (`3852298238`) are included. QYZ BetterHealthUI CN (`3852298276`) is published separately as an optional add-on and is not in the default collection. All items remain Private pending subscription smoke and any later public-release decision. See `WORKSHOP_PUBLISH_STATUS_V1.md`.

## Canonical Steam Workshop collection V1.1

Use user-created QYZ Barotrauma ?????? V1.1, Workshop ID 3852311895, Private, 17/17 child items verified. Old API-created collection 3852298337 is superseded but retained. The collection was created through Steam web with Items that work together selected; user should refresh the page to visually confirm the Subscribe All button. Details: WORKSHOP_PUBLISH_STATUS_V1.md.

- Subscribe All button: **visually confirmed by user**; collection type acceptance complete.

## Mod settings Chinese coverage addendum ? 2026-12-07

The owner-created V1.1 collection now has **18 children**. Added QYZ Mod Settings ??????? (3852323337), which covers LuaCsForBarotrauma and Shadow Culling settings. BetterFabricatorUI already includes Simplified Chinese settings text. The new item is private, subscribed and downloaded; visual verification waits for Barotrauma restart. Steamworks collection-description edit returned AccessDenied, so the previous description still needs a web-side wording update.
