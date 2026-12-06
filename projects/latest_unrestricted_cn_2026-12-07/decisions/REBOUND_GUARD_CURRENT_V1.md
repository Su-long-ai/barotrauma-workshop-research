# Rebound Guard current-LuaCs decision V1

Target:
- Barotrauma 1.15.34.1
- Rebound Guard / Barotrauma Performance & Anti-Rubberband 0.4.16
- current LuaCsForBarotrauma

## File-level finding

The runtime warning:

`Lua event fast paths not installed: unaudited LuaCs code HarmonyEventPatchesService.Connection_SendSignal_Post ...`

is an intentional fail-safe, not a crash.

`LuaEventFastPath.Install` fingerprints every LuaCs method whose semantics the optimization relies on. If any method is missing, has an unknown fingerprint, or has a foreign patch, the entire Lua-event fast-path bundle returns without patching. The original LuaCs behavior remains active.

The guarded bundle includes:
- zero-allocation uncontended reader-lock path;
- signal event no-subscriber skip;
- status-effect event skip;
- update/gap/affliction event skips.

The package itself documents that this path was a major measured source of its server-side gain on an earlier current-family LuaCs build. Therefore its historical benchmark should **not** be projected unchanged onto the present LuaCs build while the fingerprint gate rejects the path.

Other Rebound Guard optimizations are installed independently and remain available when their own shape/fingerprint checks pass. The package repeatedly uses original-behavior fallback on unknown code or foreign patches.

## Decision

- Keep Workshop ID 3848036735 in the collection.
- Keep it as **DEFAULT_TEST**, not unconditional DEFAULT.
- Treat the current warning as safe degradation, not a compatibility blocker.
- Do not claim the old Lua-event benchmark on the current LuaCs build.
- On the target Windows client, compare Neutral with and without Rebound Guard using its own status/metrics plus FPS/tick/GC evidence.
- Promote only if the still-active optimizations produce a material net gain without client-side regressions.
- If benefit is negligible, remove it from the neutral enable profile but retain it as an optional performance route.

No local fork is created merely to update a private fingerprint: changing the fingerprint gate without an independent semantic audit would defeat the mod's safety design.
