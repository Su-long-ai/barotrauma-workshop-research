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


## Instrumentation update — Probe V2

Use `shadow_client_probe_v2/` rather than relying only on the old one-second averages.

The V2 package:
- records the full enabled/disabled/re-enabled arm's Draw frame-time distribution (p50/p95/p99/max);
- directly times `ShadowCulling.Plugin.PerformEntityCulling`;
- records per-arm cull call counts and culling p50/p95/p99/max;
- records the current Draw and Draw:ShadowCulling counters plus visible candidate counts;
- performs no periodic sort/write in the render loop and discards the first frame after each transition.

The V2 Release compile gate passes against exact Barotrauma 1.15.34.1 + current LuaCs client interface:
`shadow_client_probe_v2/COMPILE_GATE_V2.json`.

Runtime status remains NOT RUN. Do not install the probe or toggle culling while the user is using a live campaign without an explicit test window.


## Preferred V2 toggle path

For controlled client measurements, prefer the V2 probe's in-memory gate override over the manual `shadowcullingtoggle` command:

- V2 temporarily overrides `Plugin.IsCullingAllowed` with a Harmony prefix;
- on disable it invokes `Plugin.TryClearAll()` to clear stale culling state;
- on re-enable it removes only the probe override;
- it does **not** call the persistent `CullingEnabled` BooleanSetting setter;
- on Dispose the override is removed.

This avoids writing Shadow Culling's `ModConfig.xml` during A/B. The user's original setting must already be enabled; the probe fails closed rather than forcing a pre-disabled setting on.

Final V2 compile evidence: `shadow_client_probe_v2/COMPILE_GATE_V2.json`.
