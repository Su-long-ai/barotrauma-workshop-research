# Movable and Sellable Wrecks decision V1

Target date: 2026-12-08  
Game: Barotrauma 1.15.34.1  
Root: 2772926011 — Movable and Sellable Wrecks

## Decision

**Tier: OPTIONAL_SALVAGE / NOT_DEFAULT_MAIN.**

Keep New Wrecks as world content, but move M&S out of the default world profile.

This is a risk split, not a rejection:
- New Wrecks supplies the high-value world content: wrecks, traps, Thalamus changes and loot.
- M&S supplies the optional recovery/movement/sale mechanic.
- Current direct A/B proves New Wrecks works without M&S.
- Therefore the main content benefit does not need to inherit M&S's synchronization and state-mutation surface.

## Internal evidence

### Content-only A/B
`cloud_new_wrecks_content_only/CONTENT_ONLY.json`:
- Dedicated Server 1.15.34.1;
- M&S absent;
- New Wrecks loaded;
- QYZ New Wrecks CN support loaded;
- 4/4 real rounds started;
- real `Structure_Wrecked` target observed;
- real mapped ItemLabel observed;
- production CN runtime patch reported a positive hit;
- zero dependency errors;
- zero severe errors.

### M&S code surface
`cloud_msw_api/MSW_API_SURFACE_V1.json` records:
- 5 C# source files;
- 3 Lua runtime files;
- Harmony patch of `Submarine.MakeWreck`;
- hooks on `roundStart`, `roundEnd`, and `wreckNearEnd`;
- runtime mutations involving wreck physics/body state, `NonInteractable`, submarine/prefab state and campaign sale/recovery flow.

This is materially more invasive than the New Wrecks content package itself.

## Current upstream/public state

Current Workshop guidance says:
- New Wrecks: Movable Wrecks is **not required**, only strongly recommended.
- M&S multiplayer requires client-side Lua for all players to avoid wreck-position desynchronization.
- Recent M&S updates fixed the current game version, multiplayer/hooks, multi-hook launch and recovery mission handling.
- Same-day user reports still include cases where a hook connects but the wreck refuses to move, sale/mission state disagrees, docking prevents movement, or connections break.
- The author is actively investigating those reports.

Public pages:
- https://steamcommunity.com/sharedfiles/filedetails/?id=2184257427
- https://steamcommunity.com/sharedfiles/filedetails/?id=2772926011
- https://steamcommunity.com/sharedfiles/filedetails/changelog/2772926011

## Profiles

Default:
- `profiles/QYZ_WORLD_MAIN_V6.xml`
- New Wrecks + QYZ CN runtime + LuaCs
- **no M&S**

Optional salvage gameplay:
- `profiles/QYZ_WORLD_OPTIONAL_SALVAGE_V1.xml`
- New Wrecks + M&S + QYZ CN runtime + LuaCs

## Promotion back to default MAIN

M&S may return to the default profile only after a current-version interaction test demonstrates:
1. wreck attachment/recovery;
2. actual movement after attachment;
3. no client/server position desynchronization;
4. docking/release stability;
5. successful sale/reward;
6. salvage mission completion state agrees with the sale;
7. save/round transition remains healthy.

Until then, M&S is a useful opt-in mechanic, not a dependency of New Wrecks content.
