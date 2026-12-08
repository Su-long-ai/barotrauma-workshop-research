# QOL Wave7 current-package audit V1

The 1,488 pool was used only as a discovery index. Every decision below is based on a current Workshop payload captured through the independent SteamCMD worktree; the user's running Barotrauma process and live configuration were not modified.

## Successful current captures

### 3413495302 — Press R to Reload
- 1.0.26 / game 1.15.33.2
- 8 files; 0 content definitions; 0 Overrides
- native English + Simplified Chinese settings text
- client-only Lua
- one extension hook plus one patch: `Character.ControlLocalPlayer` After
- configurable reload key, default R
- only scans the local player's current inventory/subcontainers when the reload key is pressed
- bounded retry queue: 0.3 s interval, max 3 attempts, 5 s validity

Decision: **OPTIONAL_TEST_NEAR_MAIN_RELOAD**. This is the preferred reload-only successor to held Hotkey Reload-Swap.

### 3114087512 — Immersive Repairs
- 3.4.5 / game 1.15.33.2
- 95 files
- English 91 / Simplified Chinese 85 keys in the captured payload
- broad Override wrappers covering afflictions, start items, talent trees/mechanic talents, upgrades, containers/loaders, power/signal items, engine, oxygen generator, pump, reactor, tools, discharge coil and turrets

Decision: **OPTIONAL_MAJOR_PROFILE_NOT_DEFAULT_QOL**. High-quality ecosystem mod, but not a low-interference addition.

### 3584105566 — Multiplayer crew manager REVIVED Beta
- 1.0.0 / game 1.15.33.2
- 20 files; 0 content definitions/Overrides
- server/native C# logic
- README explicitly describes campaign character sidecar data, player-character control changes, respawn/ownership semantics and uninstall/save considerations

Decision: **HOLD_DEFAULT_MP_SAVE_SEMANTICS**. Consider only for a dedicated multiplayer campaign profile.

### 3426396486 — Display Ruin Map
- 1.0.0 / game 1.7.7.0
- 2 files
- one full Override of vanilla `handheldstatusmonitor`
- current V4 installed package scan found no other package referencing that exact item target

Decision: **OPTIONAL_TEST_WORLD_UI_OVERRIDE**. Useful but ownership-sensitive.

### 3819670743 — AutoRecycleLoot
- 1.0.6 / game 1.15.34.1
- native Simplified Chinese
- one additive recycler container item
- server-authoritative Lua only; hooks `character.death` and `roundStart`; no polling loop

Barotraumatic recheck:
- current FractalPylon inventory: fulgurium, thorium, alienpowercell
- harmful `pylonexplosivethunder` / `pylonelectropulse` are spawned into the world with `spawnposition="This"`
- current AutoRecycle source snapshots only `character.Inventory.AllItemsMod`
- therefore the older invisible-electric-item collection path is not present in current code

Decision: **OPTIONAL_TEST_RESOURCE_AUTOMATION**. Keep a real FractalPylon mission regression and economy/balance gate.

### 2958095512 — Oxygen Reloader
- 2.0.1 / game 1.15.8.0
- client Lua/manual oxygen tank swapping
- default Q, configurable
- overlaps Item Finder's default Q and partially overlaps AI Gear Up/Kubek oxygen convenience

Decision: **OPTIONAL_TEST_LOW_PRIORITY_REBIND**.

## Incomplete current captures

The following are not classified from stale metadata; current SteamCMD payload capture was incomplete and remains open:
- 2651565409 Lootbelt
- 3291935932 Sellable Submarines
- 2485758502 Pickable Diving Suits
- 2299240718 Calic's Resource Storage Containers
