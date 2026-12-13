# QYZ Quick NPC 0.2.0

Fast outpost NPC access for Barotrauma 1.15.38.1.

## Hot-reload architecture

0.2.0 migrates the mod from a single locked code DLL to a permanent Loader + unloadable Runtime:

- `bin/QYZQuickNpc_Loader.dll` — stable loader, normally changed rarely.
- `bin/QYZQuickNpc_Runtime.dll` — NPC logic/UI, can be replaced while the game is running.
- `bin/QYZQuickNpc_Runtime.next.dll` — staged replacement.
- `bin/QYZQuickNpc_Runtime.previous.dll` — automatic rollback copy.
- `hotreload.request` — background reload trigger.

Commands:
- `qnpchotreload` / `qnpcreload`: activate a staged Runtime immediately.
- `qnpchotstatus`: show active/staged Runtime state.

A failed replacement automatically rolls back to the previous known-good Runtime. Interrupted replacements are recovered on the next load.

**Migration note:** upgrading from 0.1.x (single DLL) to 0.2.0 requires one normal plugin/game reload so the permanent Loader can be loaded. After this bootstrap, Runtime-only fixes do not require restarting the game.

## Controls

- **F6**: open a scrollable NPC picker.
- **F7**: return to the position saved before the last successful visit.
- Console: `qnpc`, `qnpc list`, `qnpc <index>`, `qnpc <name>`, `qnpcback`.

## Interaction design

This mod deliberately does **not** remotely force-open shop/dialog UI.

When you choose an NPC it:
1. filters to living friendly/interactable human NPCs with the game's native custom interaction callback;
2. tries nearby points in the NPC's current hull;
3. physically teleports the local player beside the NPC;
4. requires vanilla `Character.CanInteractWith` (distance + visibility) to pass;
5. invokes the NPC's existing native custom-interaction callback.

If no candidate passes the native gate, the player is restored to the original position.

## 0.1.1 UI fix retained

The NPC picker uses a proper scrollable vertical list instead of GUIMessageBox's horizontal action-button strip.

## Scope

0.2.0 supports **singleplayer and host** first. Remote multiplayer clients are rejected instead of pretending a client-side teleport is authoritative.

No dependency on Quick Buy All.
