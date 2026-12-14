# QYZ Quick NPC 0.2.9

Fast outpost NPC access for Barotrauma 1.15.38.1.

## 0.2.9 persistent picker visibility

- Re-adds the root picker GUIFrame to Barotrauma's GUI update/draw list every PostUpdate while the picker is open.
- Fixes the one-frame flash seen in 0.2.8: Barotrauma rebuilds the GUI update list every frame, so a one-time AddToGUIUpdateList call is not persistent.
- Keeps the 0.2.8 initial add for immediate first-frame visibility.

## 0.2.8 picker visibility fix

- Explicitly adds the root GUIFrame picker to Barotrauma's GUI update/draw list.
- Fixes the invisible-picker regression introduced when 0.2.0's GUIMessageBox was replaced by a custom full-screen GUIFrame.
- Keeps the 0.2.7 dedicated Win32 hotkey worker and external validation trigger unchanged.

## 0.2.7 native hotkey worker

- Dedicated background Win32 polling thread samples F6/F7 and Ctrl+Shift+N every 8 ms.
- Hotkey worker checks the real foreground window process ID instead of GameMain.WindowActive.
- Game-thread PostUpdate only consumes pending hotkey flags, keeping GUI work on the game thread.
- A hidden temp-file trigger qyz_quicknpc_open.request allows automated picker validation without keyboard input.
- The worker is stopped and joined during Dispose so it does not pin the collectible Runtime.

## 0.2.6 hotkey diagnostics and fallback

- F6/F7 are observed through both Barotrauma's keyboard snapshots and Win32 GetAsyncKeyState while the game window is active.
- Ctrl+Shift+N is an independent fallback picker hotkey for laptops whose Fn/Action Keys layer does not emit a standard F6.
- The PostUpdate hotkey loop reports a one-time "hotkey loop active" message after startup, so hook execution is directly observable.

## 0.2.4 F6 input hotfix

- F6/F7 are back on Barotrauma's native PlayerInput.KeyHit(Keys) path. The 0.2.3 direct MonoGame Keyboard.GetState path could fail to observe function keys in the plugin runtime even though the game itself received them.
- Retains the 0.2.3 target-scan optimization, full-layout picker, and Chinese interaction labels.

## 0.2.3 responsiveness + layout

- F6/F7 now use direct physical keyboard edge detection instead of the higher-level KeyHit path, so the picker reacts on the first key-down frame even when other UI is consuming input.
- Target discovery now rejects ordinary characters before the reflection lookup, reducing F6 scan cost on heavily modded rounds.
- The picker expands to 90% x 90% of the canvas.
- The NPC list consumes 80% of the inner layout height and the full available width; title/help/close rows are compact so there is no large dead area.
- Chinese interaction labels from 0.2.2 remain: 商店、医疗、潜艇升级、货运、购买潜艇、航线地图、招募船员、对话、查看.

## Hot-reload

Permanent Loader + collectible Runtime architecture remains unchanged.
0.2.3 retains the 0.2.1 unload cleanup that detaches Runtime-owned GUI callbacks before unload.

Commands:
- qnpchotreload / qnpcreload
- qnpchotstatus

Controls:
- F6: NPC picker
- F7: return to previous position

Interaction still uses physical repositioning + vanilla Character.CanInteractWith + the NPC's native callback. No remote-forced shop/dialog UI.

### One-time upgrade note

A 0.2.0 Runtime that has already opened the F6 picker can pin its old collectible context and cannot always be hot-unloaded. In that specific 0.2.0 -> newer transition, one normal game/plugin reload is required. Once 0.2.1+ is active, Runtime-only updates are designed to hot-reload cleanly.
