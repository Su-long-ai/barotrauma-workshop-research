# Shadow Culling Minimal Client A/B Profile V1

Purpose: isolate Shadow Culling while leaving the package, load order, world, submarine and all unrelated performance mods unchanged.

## Arms

### SC-A — enabled

- Shadow Culling package loaded.
- `cullingenabled = true`.
- `cullinginterval = 0.05` seconds.
- debug drawing/logging off for performance measurements.

### SC-B — disabled in-place

Run local client command:

`shadowcullingtoggle`

Confirm culling is disabled. The command calls `TryClearAll()` when turning culling off, so stale culling decisions are cleared.

Do not unsubscribe/remove the package for this arm; package removal changes plugin load/unload state and adds a second variable.

### SC-A2 — re-enabled

Run:

`shadowcullingtoggle`

again and repeat the same scene.

## Scene requirements

Use a scene large enough to exercise the parallel path:
- more than the parallel tolerance of eligible hulls or visible entities where practical;
- identical camera/LOS state;
- identical submarine and content profile;
- fixed or reproducible camera path;
- no debug drawing.

Measure:
- total frame time;
- p95/p99 frame time;
- `Draw:ShadowCulling` timing;
- counts reported by the mod when debug logging is temporarily enabled outside the benchmark window;
- visual correctness.

## Freeze isolation

For a reproducible complete client freeze:
- compare A → B → A2;
- if disabling culling removes the freeze, capture client/main + PLINQ worker stacks before assigning causality;
- if B still freezes, Shadow Culling is not isolated as the necessary trigger and the investigation continues.

There is no supported “parallel only off” setting in current 3.2.3 source; do not claim such a test was performed.
