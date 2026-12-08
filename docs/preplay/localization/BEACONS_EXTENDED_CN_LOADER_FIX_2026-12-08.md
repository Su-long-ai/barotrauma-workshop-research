# Beacons Extended CN runtime loader fix — 2026-12-08

Target support: `QYZ Beacons Extended CN Runtime 1.0`.

## Failed run diagnosis

Actions run **48113424609** executed **12/12 real rounds** with:
- Beacons Extended loaded = true;
- LuaCsForBarotrauma loaded = true;
- severe errors = 0;
- support Lua marker = false;
- patch sweeps = 0.

The uploaded raw log artifact `beacons-extended-cn-runtime-v1` (artifact **16193460349**, SHA-256 `0ca7c695eca72eb58ce6e09ae880ea5e6f4e1cb55f6bfa6600ab572dbe1cb16c`) contains the decisive line:

`[QYZ Beacons Extended CN Runtime 1.0] Invalid content type "Lua". Content type not found or registered by a plugin.`

Immediately afterwards:
- `Loading content package LuaCsForBarotrauma`
- `[LuaCsForBarotraumaPluginServer] LuaCsForBarotrauma loaded`
- `[SV] LuaCs running state entered`

So the root cause is not Beacons, LuaCs runtime, or the translation map. The support package used a `<Lua .../>` content entry before LuaCs had registered that content type.

## Narrow fix

The support `filelist.xml` was changed from:

`<Lua file="%ModDir%/Lua/Autorun/beacons_extended_cn_runtime.lua" />`

to the already-proven ADV/runtime packaging form:

`<Other file="%ModDir%/Lua/Autorun/beacons_extended_cn_runtime.lua" />`

Commit: `be5832ccfd82cd83a748bf03fca1bbb300ec46ee`.

No translation target, Lua behavior, Beacons root asset, or live configuration was changed.

## Gate status

- root content package / 12-round server stability: reusable PASS from 48113424609;
- support autorun execution: rerun required after the filelist fix;
- actual target patch count/residual: rerun required;
- graphical visibility: LOCAL_GATE;
- final composition: G8 pending.
