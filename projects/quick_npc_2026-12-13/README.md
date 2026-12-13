# QYZ Quick NPC 0.1

Fast outpost NPC access for Barotrauma 1.15.38.1.

## Design

This mod deliberately does **not** remotely force-open shop/dialog UI.

When you choose an NPC it:
1. filters to living friendly/interactable human NPCs with the game's native custom interaction callback;
2. tries nearby points in the NPC's current hull;
3. physically teleports the local player beside the NPC;
4. requires vanilla `Character.CanInteractWith` (distance + visibility) to pass;
5. invokes the NPC's existing native custom-interaction callback.

If no candidate passes the native gate, the player is restored to the original position.

## Controls

- **F6**: open NPC picker.
- **F7**: return to the position saved before the last successful visit.
- Console: `qnpc`, `qnpc list`, `qnpc <index>`, `qnpc <name>`, `qnpcback`.

## Scope

0.1 intentionally supports **singleplayer and host** first. Remote multiplayer clients are rejected instead of pretending a client-side teleport is authoritative.

## Install

Copy the whole `QYZ Quick NPC` directory into Barotrauma's `LocalMods` directory and enable it in the content package list.

No dependency on Quick Buy All.
