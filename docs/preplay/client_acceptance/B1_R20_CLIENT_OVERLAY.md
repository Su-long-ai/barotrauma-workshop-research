# B1 revision-20 Windows graphical client kit

This kit stages the exact revision-20 client payload for **human graphical acceptance**. It does not claim CLIENT_PASS by itself.

## Safety

- `Status` is read-only.
- `Prepare` requires Barotrauma/DedicatedServer stopped, backs up `config_player.xml`, resolves exact payloads and copies only the 13 Local supports into a transaction staging directory. It does **not** change the active mod list.
- `Activate` rechecks exact payload hashes, then rewrites only the regular-package list to the exact 39-package B1 order.
- `Rollback` restores the backed-up config and removes the transaction staging directory.
- No action subscribes/unsubscribes Workshop items, edits the Steam collection, edits Workshop payloads, changes visibility, or launches the game.

The 26 public Workshop roots must match `release/b1-final/PUBLIC_WORKSHOP_LOCK_R20.json`. Local supports must match the exact runtime tree hashes in `B1_R20_CLIENT_OVERLAY.json`.

Barotrauma's `WorkshopMods/Installed` copies may rewrite filelist metadata/line endings, so they are used only as runtime filelist locations for public Workshop packages. Local support staging sources must be byte-exact raw Steam cache, exact LocalMods source, or exact canonical repository source.

## Usage

```powershell
# Read-only: show exact payload readiness and current config status
.\scripts\b1_r20_client_overlay_windows.ps1 -Action Status

# With the game stopped: backup + stage, but do not activate
.\scripts\b1_r20_client_overlay_windows.ps1 -Action Prepare

# With the game stopped: switch config_player.xml to exact r20 order
.\scripts\b1_r20_client_overlay_windows.ps1 -Action Activate

# After visual testing, with the game stopped: restore prior config
.\scripts\b1_r20_client_overlay_windows.ps1 -Action Rollback
```

After Activate, the owner still has to complete the visual checklist in `docs/preplay/client_acceptance/B1_R20_CLIENT_OVERLAY.json`. Machine success is not a graphical acceptance result.
