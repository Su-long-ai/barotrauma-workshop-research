# QYZ Quick NPC 0.2.1

Fast outpost NPC access for Barotrauma 1.15.38.1.

## 0.2.1 hot-reload unload fix

The Runtime now explicitly tracks every GUIButton created by the F6 picker. On Runtime disposal it first sets all Runtime-owned `OnClicked` delegates to null, closes the picker, clears transient player references, then deregisters hooks and console commands.

This prevents Barotrauma's default-context GUI objects from keeping the collectible `QYZQuickNpc_Runtime` AssemblyLoadContext alive after an F6 picker has been opened/clicked.

## Hot-reload architecture

- `bin/QYZQuickNpc_Loader.dll` — permanent loader (0.2.0).
- `bin/QYZQuickNpc_Runtime.dll` — hot-reloadable runtime (0.2.1).
- `bin/QYZQuickNpc_Runtime.next.dll` — staged replacement.
- `bin/QYZQuickNpc_Runtime.previous.dll` — rollback copy.
- `hotreload.request` — background trigger.

Commands:
- `qnpchotreload` / `qnpcreload`
- `qnpchotstatus`

A failed replacement rolls back automatically. Interrupted replacements recover on the next load.

### Migration

0.1.x -> 0.2.x requires loading the permanent Loader once. A Runtime that was already loaded before the 0.2.1 GUI-unpin fix may itself be unable to unload if it has previously created picker buttons. After 0.2.1 is loaded once, Runtime-only updates are designed to unload cleanly.

## Controls

- **F6**: open a scrollable NPC picker.
- **F7**: return to the position saved before the last successful visit.
- Console: `qnpc`, `qnpc list`, `qnpc <index>`, `qnpc <name>`, `qnpcback`.

## Interaction design

The mod does not remote-force shop/dialog UI. It moves the local player to a safe nearby point, requires vanilla `Character.CanInteractWith` to pass, then invokes the NPC's native interaction callback.

0.2.x supports singleplayer and host first. Remote multiplayer clients are rejected.

No dependency on Quick Buy All.
